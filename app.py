"""Main Flask web application for Plataforma_ML."""

from __future__ import annotations

import io
import logging
import os
import secrets
import sqlite3
from typing import Any

import joblib
import pandas as pd
from dotenv import load_dotenv
from flask import (
    Flask,
    Response,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)

import model_store
import security
from chatbot import get_chatbot_response
from ml_engine import process_and_train

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

DB_PATH = "history.db"
JSON_API_ENDPOINTS = {"/chat", "/predict_live"}


def get_db_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH, timeout=10)


def init_db() -> None:
    """Create or safely migrate the SQLite training history table."""
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                problem_type TEXT,
                model_name TEXT,
                target_column TEXT,
                score TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                cv_score TEXT,
                overfit_status TEXT,
                model_id TEXT
            )
            """
        )
        c.execute("PRAGMA table_info(history)")
        existing_cols = {row[1] for row in c.fetchall()}
        for col_name, col_type in (
            ("cv_score", "TEXT"),
            ("overfit_status", "TEXT"),
            ("model_id", "TEXT"),
        ):
            if col_name not in existing_cols:
                c.execute(f"ALTER TABLE history ADD COLUMN {col_name} {col_type}")
        conn.commit()


def _create_app() -> Flask:
    application = Flask(__name__)

    configured_secret = os.environ.get("FLASK_SECRET_KEY", "").strip()
    if configured_secret:
        application.secret_key = configured_secret
    else:
        application.secret_key = secrets.token_hex(32)
        logger.warning(
            "FLASK_SECRET_KEY no definida; usando clave efímera para esta ejecución."
        )

    application.config["MAX_CONTENT_LENGTH"] = security.MAX_UPLOAD_BYTES
    application.config["SESSION_COOKIE_HTTPONLY"] = True
    application.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    application.config["SESSION_COOKIE_SECURE"] = (
        os.environ.get("FLASK_COOKIE_SECURE", "0") == "1"
    )
    return application


app = _create_app()
init_db()


def _has_active_model() -> bool:
    model_id = session.get("active_model_id")
    if not isinstance(model_id, str) or not model_id:
        return False
    try:
        model_store.get_model_paths(model_id)
        return True
    except ValueError:
        return False


def _is_json_endpoint() -> bool:
    return request.path in JSON_API_ENDPOINTS or request.is_json


@app.context_processor
def inject_template_globals() -> dict[str, Any]:
    return {
        "csrf_token": security.get_csrf_token,
        "has_active_model": _has_active_model(),
    }


@app.before_request
def enforce_csrf() -> Response | tuple[Response, int] | None:
    if request.method == "POST":
        submitted = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
        if not security.validate_csrf_token(submitted):
            logger.warning("Solicitud POST bloqueada por CSRF inválido en %s", request.path)
            if _is_json_endpoint():
                return jsonify({"error": "Token CSRF inválido o ausente."}), 403
            abort(403)
    return None


@app.after_request
def add_security_headers(response: Response) -> Response:
    return security.apply_security_headers(response)


@app.errorhandler(403)
def handle_forbidden(_err: Any) -> tuple[Response | str, int]:
    if _is_json_endpoint():
        return jsonify({"error": "Solicitud rechazada por validación CSRF."}), 403
    return (
        render_template(
            "index.html",
            error_banner="Tu sesión expiró o el token de seguridad es inválido. Recarga e intenta de nuevo.",
        ),
        403,
    )


@app.errorhandler(413)
def handle_payload_too_large(_err: Any) -> tuple[Response | str, int]:
    msg = "El archivo supera el límite máximo permitido de 16 MB."
    if _is_json_endpoint():
        return jsonify({"error": msg}), 413
    flash(msg)
    return redirect(url_for("index")), 413


@app.errorhandler(500)
def handle_internal_error(err: Any) -> tuple[Response | str, int]:
    logger.exception("Error interno no controlado: %s", err)
    msg = "Ocurrió un error interno procesando la solicitud."
    if _is_json_endpoint():
        return jsonify({"error": msg}), 500
    flash(msg)
    return redirect(url_for("index")), 500


@app.route("/")
def index() -> str:
    return render_template("index.html")


@app.route("/entrenar", methods=["POST"])
def entrenar() -> str | Response:
    try:
        df, _filename = security.read_uploaded_csv(request.files.get("file"))
        params = security.parse_training_params(request.form)
    except ValueError as ve:
        flash(str(ve))
        return redirect(url_for("index"))

    try:
        results = process_and_train(
            df=df,
            problem_type=params["problem_type"],
            target_column=params["target_column"],
            model_type=params["model_type"],
            n_estimators_val=params["n_estimators"],
            max_iter_val=params["max_iter"],
            test_size=params["test_size"],
            cv_folds=params["cv_folds"],
            save_model=True,
        )
    except ValueError as ve:
        flash(str(ve))
        return redirect(url_for("index"))
    except Exception:
        logger.exception("Error interno entrenando el modelo")
        flash("Error interno al entrenar el modelo. Revisa el dataset e inténtalo de nuevo.")
        return redirect(url_for("index"))

    if results.get("model_id"):
        session["active_model_id"] = results["model_id"]

    # Resumen ejecutivo opcional con Gemini
    try:
        prompt = (
            f"El modelo {results['display_model_name']} para predecir '{results['target_column']}' "
            f"({results['problem_type']}) obtuvo las métricas {results['metrics']} y estado "
            f"'{results['overfit_info']['status']}'. Explica brevemente qué tan confiable es."
        )
        ai_text = get_chatbot_response(prompt, context="RAW")
        if ai_text.startswith("API_ERROR_QUOTA:"):
            results["ai_summary"] = ai_text.split(":", 1)[1].strip()
        elif ai_text.startswith("API_ERROR:"):
            results["ai_summary"] = "El resumen automático de IA no está disponible en este momento."
        else:
            results["ai_summary"] = (
                ai_text.replace("```markdown", "").replace("```", "").strip()
            )
    except Exception:
        logger.warning("No se pudo generar resumen AI")
        results["ai_summary"] = "El resumen automático no está disponible en este momento."

    try:
        main_metric = results["metrics"].get(
            "Accuracy", results["metrics"].get("R2 Score", "N/A")
        )
        cv_str = (
            f"{results['cv_mean']:.4f} ± {results['cv_std']:.4f}"
            if results.get("cv_mean") is not None and results.get("cv_std") is not None
            else "N/A"
        )
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute(
                """
                INSERT INTO history
                    (problem_type, model_name, target_column, score, cv_score, overfit_status, model_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    results["problem_type"],
                    results["model_name"],
                    results["target_column"],
                    str(main_metric),
                    cv_str,
                    results["overfit_info"]["status"],
                    results.get("model_id"),
                ),
            )
            conn.commit()
    except Exception:
        logger.exception("Error guardando historial en SQLite")

    context_payload = {
        "problem_type": results["problem_type"],
        "model_name": results["model_name"],
        "target_column": results["target_column"],
        "metrics": results["metrics"],
        "overfit_status": results["overfit_info"]["status"],
        "cv_mean": results.get("cv_mean"),
        "cv_std": results.get("cv_std"),
    }
    return render_template("results.html", results=results, context_payload=context_payload)


@app.route("/chat", methods=["POST"])
def chat() -> tuple[Response, int] | Response:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Solicitud JSON inválida."}), 400

    message = data.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"response": "Por favor, escribe un mensaje."}), 400

    context = data.get("context", {})
    bot_response = get_chatbot_response(message, context)
    return jsonify({"response": bot_response})


@app.route("/download_model")
def download_model() -> Response:
    model_id = session.get("active_model_id")
    if not isinstance(model_id, str) or not model_id:
        flash("No hay ningún modelo entrenado activo en esta sesión.")
        return redirect(url_for("index"))

    try:
        pipeline_path, _metadata = model_store.get_model_paths(model_id)
        return send_file(
            pipeline_path,
            as_attachment=True,
            download_name=f"modelo_{model_id[:8]}.joblib",
        )
    except ValueError as ve:
        flash(str(ve))
        return redirect(url_for("index"))


@app.route("/download_code")
def download_code() -> Response:
    model_id = session.get("active_model_id")
    if not isinstance(model_id, str) or not model_id:
        flash("No hay ningún modelo entrenado activo para generar código.")
        return redirect(url_for("index"))

    try:
        _path, metadata = model_store.get_model_paths(model_id)
    except ValueError as ve:
        flash(str(ve))
        return redirect(url_for("index"))

    features = metadata.get("features", [])
    sample_lines: list[str] = []
    for feat in features:
        col_name = repr(str(feat.get("name", "")))
        ex = feat.get("example", "")
        if feat.get("type") == "numeric":
            try:
                val_repr = repr(float(ex)) if ex != "" else "0.0"
            except (TypeError, ValueError):
                val_repr = "0.0"
        else:
            val_repr = repr(str(ex))
        sample_lines.append(f"    {col_name}: [{val_repr}],")

    sample_block = "\n".join(sample_lines) if sample_lines else "    # 'columna': ['valor'],"
    model_filename = f"modelo_{model_id[:8]}.joblib"
    target_repr = repr(str(metadata.get("target_column", "")))

    code_content = f"""# ==============================================================================
# Script Autogenerado por Plataforma ML
# Modelo: {metadata.get('model_name', 'N/A')} ({metadata.get('problem_type', 'N/A')})
# Columna objetivo: {target_repr}
# ==============================================================================

import joblib
import pandas as pd

MODEL_PATH = {repr(model_filename)}

try:
    modelo = joblib.load(MODEL_PATH)
except FileNotFoundError:
    raise SystemExit(f"No se encontró el archivo {{MODEL_PATH}} en el directorio actual.")

# Datos de entrada con las columnas exactas usadas en entrenamiento:
datos_nuevos = {{
{sample_block}
}}
nuevos_df = pd.DataFrame(datos_nuevos)

# Para inferencia por lotes desde CSV, descomenta la siguiente línea:
# nuevos_df = pd.read_csv("nuevos_datos.csv")

predicciones = modelo.predict(nuevos_df)
print("Predicciones:", predicciones)
"""
    output = io.BytesIO(code_content.encode("utf-8"))
    output.seek(0)
    return send_file(
        output,
        as_attachment=True,
        download_name=f"usar_modelo_{model_id[:8]}.py",
        mimetype="text/x-python",
    )


@app.route("/curar_dataset", methods=["POST"])
def curar_dataset() -> Response:
    try:
        df, safe_name = security.read_uploaded_csv(request.files.get("file"))
        df = df.drop_duplicates().copy()

        for col in df.columns:
            if df[col].isnull().sum() > 0:
                if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
                    fill_val = df[col].median()
                    df[col] = df[col].fillna(0 if pd.isna(fill_val) else fill_val)
                else:
                    modes = df[col].mode(dropna=True)
                    mode_val = modes.iloc[0] if not modes.empty else "Desconocido"
                    df[col] = df[col].fillna(mode_val)

        df = security.sanitize_dataframe_for_csv(df)
        output = io.BytesIO(df.to_csv(index=False).encode("utf-8"))
        output.seek(0)
        return send_file(
            output,
            mimetype="text/csv",
            as_attachment=True,
            download_name=security.safe_download_name(safe_name, suffix="_CURADO.csv"),
        )
    except ValueError as ve:
        flash(str(ve))
        return redirect(url_for("index"))
    except Exception:
        logger.exception("Error curando dataset")
        flash("No se pudo limpiar el archivo CSV.")
        return redirect(url_for("index"))


@app.route("/predecir", methods=["POST"])
def predecir() -> Response:
    model_id = session.get("active_model_id")
    if not isinstance(model_id, str) or not model_id:
        flash("No hay modelo activo en la sesión. Entrena uno primero.")
        return redirect(url_for("index"))

    try:
        model, metadata = model_store.load_model(model_id)
        df, safe_name = security.read_uploaded_csv(request.files.get("file"))

        target_col = metadata.get("target_column")
        expected_features = [str(f["name"]) for f in metadata.get("features", [])]

        work_df = df.copy()
        if target_col and target_col in work_df.columns and target_col not in expected_features:
            work_df = work_df.drop(columns=[target_col])

        missing = [col for col in expected_features if col not in work_df.columns]
        if missing:
            raise ValueError(
                f"Faltan columnas requeridas por el modelo: {', '.join(missing[:5])}"
            )

        X_pred = work_df[expected_features] if expected_features else work_df
        predictions = model.predict(X_pred)
        out_df = df.copy()
        out_df["Predicciones_IA"] = predictions

        if hasattr(model, "predict_proba"):
            try:
                probs = model.predict_proba(X_pred)
                out_df["Confianza_IA"] = probs.max(axis=1).round(4)
            except Exception:
                logger.debug("No se pudo adjuntar Confianza_IA en batch")

        out_df = security.sanitize_dataframe_for_csv(out_df)
        output = io.BytesIO(out_df.to_csv(index=False).encode("utf-8"))
        output.seek(0)
        return send_file(
            output,
            mimetype="text/csv",
            as_attachment=True,
            download_name=security.safe_download_name(
                safe_name, suffix="_predicciones_IA.csv", fallback="predicciones_IA.csv"
            ),
        )
    except ValueError as ve:
        flash(str(ve))
        return redirect(url_for("index"))
    except Exception:
        logger.exception("Error realizando inferencia por lotes")
        flash("Error realizando la inferencia. Verifica que las columnas coincidan con el modelo.")
        return redirect(url_for("index"))


@app.route("/predict_live", methods=["POST"])
def predict_live() -> tuple[Response, int] | Response:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Carga JSON inválida."}), 400

    model_id = session.get("active_model_id")
    if not isinstance(model_id, str) or not model_id:
        return jsonify({"error": "No hay modelo activo en sesión. Entrena uno primero."}), 400

    try:
        model, metadata = model_store.load_model(model_id)
        df_live = model_store.coerce_live_payload(data, metadata.get("features", []))
        prediction = model.predict(df_live)[0]

        probabilities: list[dict[str, Any]] = []
        if hasattr(model, "predict_proba"):
            try:
                probs = model.predict_proba(df_live)[0]
                classes = model.named_steps["model"].classes_
                probabilities = sorted(
                    [
                        {"label": str(cls), "prob": round(float(p), 4)}
                        for cls, p in zip(classes, probs)
                    ],
                    key=lambda item: item["prob"],
                    reverse=True,
                )[:5]
            except Exception:
                probabilities = []

        return jsonify({"prediction": str(prediction), "probabilities": probabilities})
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception:
        logger.exception("Error en /predict_live")
        return jsonify({"error": "No se pudo calcular la predicción con los datos enviados."}), 500


@app.route("/diagnostico", methods=["POST"])
def diagnostico() -> str | Response:
    try:
        df, safe_name = security.read_uploaded_csv(request.files.get("file"))
    except ValueError as ve:
        flash(str(ve))
        return redirect(url_for("index"))

    total_rows = int(len(df))
    total_cols = int(len(df.columns))
    memory_usage = float(df.memory_usage(deep=True).sum()) / 1024.0

    duplicates = int(df.duplicated().sum())
    missing_srs = df.isnull().sum()
    total_missing = int(missing_srs.sum())

    numeric_col_names = [
        c
        for c in df.select_dtypes(include=["number"]).columns
        if not pd.api.types.is_bool_dtype(df[c])
    ]
    numeric_cols = len(numeric_col_names)
    categorical_cols = total_cols - numeric_cols

    missing_dict = {str(k): int(v) for k, v in missing_srs[missing_srs > 0].items()}
    missing_details = [
        {
            "col": str(col),
            "count": int(cnt),
            "pct": round((int(cnt) / total_rows) * 100, 1) if total_rows > 0 else 0.0,
        }
        for col, cnt in missing_srs[missing_srs > 0].items()
    ]

    constant_cols = [str(c) for c in df.columns if df[c].nunique(dropna=True) <= 1]
    cat_cols = [c for c in df.columns if c not in numeric_col_names]
    high_cardinality_cols = [str(c) for c in cat_cols if df[c].nunique(dropna=True) > 20]
    id_like_cols = [
        str(c)
        for c in cat_cols
        if total_rows >= 20 and (df[c].nunique(dropna=True) / total_rows) > 0.95
    ]

    pct_miss = total_missing / (total_rows * total_cols) if total_rows > 0 and total_cols > 0 else 0.0
    pct_dups = duplicates / total_rows if total_rows > 0 else 0.0
    penalty_points = (pct_miss * 60.0) + (pct_dups * 35.0) + min(20.0, len(constant_cols) * 5.0)
    health_score = max(0, min(100, int(round(100.0 - penalty_points))))

    stats = {
        "total_rows": total_rows,
        "total_cols": total_cols,
        "memory_kb": round(memory_usage, 2),
        "duplicates": duplicates,
        "total_missing": total_missing,
        "missing_dict": missing_dict,
        "missing_details": missing_details,
        "numeric_cols": numeric_cols,
        "categorical_cols": categorical_cols,
        "constant_cols": constant_cols,
        "high_cardinality_cols": high_cardinality_cols,
        "id_like_cols": id_like_cols,
        "health_score": health_score,
        "filename": safe_name,
    }
    return render_template("diagnostic.html", stats=stats)


@app.route("/historial")
def historial() -> str:
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute(
            """
            SELECT id, problem_type, model_name, target_column, score, created_at,
                   COALESCE(cv_score, 'N/A'), COALESCE(overfit_status, 'N/A')
            FROM history
            ORDER BY id DESC
            LIMIT 50
            """
        )
        records = c.fetchall()
    return render_template("history.html", records=records)


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    app.run(debug=debug_mode, host=host, port=port)
