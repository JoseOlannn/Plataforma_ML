"""Gemini AI assistant integration using the official google-genai SDK."""

from __future__ import annotations

import logging
import os
from typing import Any

from google import genai
from google.genai import types

import security

logger = logging.getLogger(__name__)

_ALLOWED_CONTEXT_KEYS = (
    "problem_type",
    "model_name",
    "target_column",
    "metrics",
    "overfit_status",
    "cv_mean",
    "cv_std",
)


def _sanitize_context(context: Any) -> dict[str, Any]:
    if not isinstance(context, dict):
        return {}
    return {
        key: context[key]
        for key in _ALLOWED_CONTEXT_KEYS
        if key in context and context[key] is not None
    }


def get_chatbot_response(message: str, context: Any = None) -> str:
    """Return an AI response for ML questions or model summaries with safe fallback."""
    if not isinstance(message, str) or not message.strip():
        return "Por favor, escribe una pregunta válida."

    clean_message = message.strip()[: security.MAX_CHAT_LENGTH]
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "Pega_aqui_tu_api_key":
        return (
            "⚠️ **Modo Simulado**: El asistente de IA en vivo no está habilitado en este entorno."
        )

    is_raw = context == "RAW"
    safe_ctx = _sanitize_context(context)

    if is_raw:
        system_instruction = (
            "Eres un Científico de Datos conciso. Responde en español en un máximo de 3 a 4 "
            "renglones claros sin bloques de código markdown."
        )
        user_content = clean_message
    elif safe_ctx.get("problem_type"):
        system_instruction = (
            "Eres un Científico de Datos Experto integrado en Plataforma ML. "
            "Analiza las métricas del modelo recién entrenado y responde en español con "
            "recomendaciones prácticas en Markdown limpio."
        )
        user_content = (
            f"Contexto del modelo:\n"
            f"- Problema: {safe_ctx.get('problem_type')}\n"
            f"- Algoritmo: {safe_ctx.get('model_name')}\n"
            f"- Columna Objetivo: {safe_ctx.get('target_column')}\n"
            f"- Generalización: {safe_ctx.get('overfit_status', 'N/A')}\n"
            f"- Métricas: {safe_ctx.get('metrics')}\n\n"
            f"Pregunta del usuario:\n{clean_message}"
        )
    else:
        system_instruction = (
            "Eres un Científico de Datos Experto integrado en Plataforma ML. "
            "El usuario aún no entrena un modelo; responde sus dudas de Machine Learning "
            "de forma clara, directa y en Markdown."
        )
        user_content = clean_message

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_content,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.3,
                max_output_tokens=600,
            ),
        )
        text = (response.text or "").strip()
        return text or "No se recibió respuesta del asistente en este momento."
    except Exception as exc:
        err_text = str(exc).lower()
        logger.warning("Fallo al consultar Gemini API (%s)", type(exc).__name__)
        if "429" in err_text or "quota" in err_text or "resource_exhausted" in err_text:
            msg = (
                "⚠️ Límite temporal de consultas de IA alcanzado (cuota gratuita). "
                "Espera unos segundos antes de volver a intentarlo."
            )
            return f"API_ERROR_QUOTA: {msg}" if is_raw else msg
        if is_raw:
            return "API_ERROR: No se pudo generar el resumen automático."
        return "❌ No se pudo conectar con el servicio de IA en este momento."
