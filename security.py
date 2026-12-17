"""Security helpers: CSRF protection, HTTP headers, upload validation, and CSV sanitization."""

from __future__ import annotations

import hmac
import io
import secrets
from typing import Any

import pandas as pd
from flask import Response, session
from werkzeug.utils import secure_filename

MAX_UPLOAD_BYTES = 16 * 1024 * 1024
MAX_CSV_ROWS = 50_000
MAX_CSV_COLS = 200
MAX_CHAT_LENGTH = 2000

ALLOWED_PROBLEM_TYPES = {"classification", "regression"}
CLASSIFICATION_MODELS = {
    "auto",
    "random_forest",
    "gradient_boosting",
    "logistic_regression",
    "svm",
    "knn",
    "neural_network",
    "naive_bayes",
}
REGRESSION_MODELS = {
    "auto",
    "random_forest_regressor",
    "gradient_boosting_regressor",
    "linear_regression",
    "svm_regressor",
    "knn_regressor",
    "neural_network_regressor",
    "decision_tree",
}

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")

CSP_POLICY = (
    "default-src 'self'; "
    "script-src 'self' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; "
    "img-src 'self' data:; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'; "
    "form-action 'self'"
)


def get_csrf_token() -> str:
    """Return the active session CSRF token, generating one if missing."""
    token = session.get("_csrf_token")
    if not isinstance(token, str) or not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def validate_csrf_token(submitted_token: str | None) -> bool:
    """Verify submitted CSRF token against session token in constant time."""
    expected = session.get("_csrf_token")
    if not isinstance(expected, str) or not expected:
        return False
    if not isinstance(submitted_token, str) or not submitted_token:
        return False
    return hmac.compare_digest(expected, submitted_token)


def apply_security_headers(response: Response) -> Response:
    """Attach defensive HTTP security headers to every Flask response."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Content-Security-Policy", CSP_POLICY)
    return response


def safe_download_name(
    original_name: str | None,
    suffix: str = "_CURADO.csv",
    fallback: str = "dataset_CURADO.csv",
) -> str:
    """Sanitize a user-supplied filename for safe Content-Disposition headers."""
    cleaned = secure_filename(original_name or "")
    if not cleaned:
        return fallback
    stem = cleaned[:-4] if cleaned.lower().endswith(".csv") else cleaned
    stem = stem.strip("._-") or "dataset"
    return f"{stem}{suffix}"


def read_uploaded_csv(file_storage: Any) -> tuple[pd.DataFrame, str]:
    """Validate and parse an uploaded CSV FileStorage into a DataFrame safely."""
    if file_storage is None or not getattr(file_storage, "filename", ""):
        raise ValueError("Debes seleccionar un archivo CSV válido.")

    raw_name = str(file_storage.filename)
    if not raw_name.lower().endswith(".csv"):
        raise ValueError("Formato no permitido. Sube únicamente archivos con extensión .csv.")

    safe_name = secure_filename(raw_name) or "dataset.csv"
    if not safe_name.lower().endswith(".csv"):
        safe_name = f"{safe_name}.csv"

    raw_bytes = file_storage.read(MAX_UPLOAD_BYTES + 1)
    if not raw_bytes:
        raise ValueError("El archivo CSV está vacío.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError("El archivo supera el límite máximo permitido de 16 MB.")

    text: str | None = None
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            text = raw_bytes.decode(encoding)
            break
        except UnicodeDecodeError:
            continue

    if text is None or not text.strip():
        raise ValueError("No se pudo decodificar el archivo CSV.")

    try:
        df = pd.read_csv(io.StringIO(text))
    except Exception as exc:
        raise ValueError("El archivo no tiene un formato CSV válido.") from exc

    if df.empty or len(df) < 1:
        raise ValueError("El CSV no contiene filas de datos.")
    if len(df) > MAX_CSV_ROWS:
        raise ValueError(f"El dataset excede el máximo permitido de {MAX_CSV_ROWS:,} filas.")
    if len(df.columns) < 1 or len(df.columns) > MAX_CSV_COLS:
        raise ValueError(f"El dataset debe tener entre 1 y {MAX_CSV_COLS} columnas.")

    return df, safe_name


def _clamp_int(raw_val: Any, default: int, min_val: int, max_val: int) -> int:
    try:
        parsed = int(raw_val) if raw_val not in (None, "") else default
    except (TypeError, ValueError):
        return default
    return max(min_val, min(max_val, parsed))


def _clamp_float(raw_val: Any, default: float, min_val: float, max_val: float) -> float:
    try:
        parsed = float(raw_val) if raw_val not in (None, "") else default
    except (TypeError, ValueError):
        return default
    if pd.isna(parsed):
        return default
    return max(min_val, min(max_val, parsed))


def parse_training_params(form: Any) -> dict[str, Any]:
    """Validate problem type, model allowlist, and clamped hyperparameters."""
    problem_type = str(form.get("problem_type") or "").strip()
    model_type = str(form.get("model") or "").strip()
    target_raw = form.get("target_column")
    target_column = str(target_raw).strip() if target_raw not in (None, "") else None

    if problem_type not in ALLOWED_PROBLEM_TYPES:
        raise ValueError("Tipo de problema no válido. Elige Clasificación o Regresión.")

    allowed_models = (
        CLASSIFICATION_MODELS if problem_type == "classification" else REGRESSION_MODELS
    )
    if model_type not in allowed_models:
        raise ValueError("El algoritmo seleccionado no es válido para este tipo de problema.")

    return {
        "problem_type": problem_type,
        "model_type": model_type,
        "target_column": target_column,
        "n_estimators": _clamp_int(form.get("n_estimators"), default=100, min_val=10, max_val=500),
        "max_iter": _clamp_int(form.get("max_iter"), default=2000, min_val=100, max_val=3000),
        "test_size": _clamp_float(form.get("test_size"), default=0.2, min_val=0.1, max_val=0.4),
        "cv_folds": _clamp_int(form.get("cv_folds"), default=5, min_val=2, max_val=10),
    }


def _neutralize_cell(value: Any) -> Any:
    if not isinstance(value, str) or not value:
        return value
    stripped = value.lstrip()
    if value[0] in _FORMULA_PREFIXES or (stripped and stripped[0] in _FORMULA_PREFIXES):
        return f"'{value}"
    return value


def sanitize_dataframe_for_csv(df: pd.DataFrame) -> pd.DataFrame:
    """Neutralize spreadsheet formula payloads across text columns before CSV export."""
    sanitized = df.copy()
    sanitized.columns = [_neutralize_cell(str(col)) for col in sanitized.columns]
    for col in sanitized.columns:
        if pd.api.types.is_object_dtype(sanitized[col]) or pd.api.types.is_string_dtype(sanitized[col]):
            sanitized[col] = sanitized[col].map(_neutralize_cell)
    return sanitized
