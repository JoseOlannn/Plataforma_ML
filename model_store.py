"""Isolated, integrity-verified model persistence and schema-guided payload coercion."""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

MODELS_DIR = Path("models").resolve()
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")


def _get_root(base_dir: Path | None = None) -> Path:
    return (base_dir if base_dir is not None else MODELS_DIR).resolve()


def _resolve_model_dir(model_id: str, base_dir: Path | None = None) -> Path:
    if not isinstance(model_id, str) or not UUID_RE.match(model_id):
        raise ValueError("ID de modelo inválido.")
    root = _get_root(base_dir)
    candidate = (root / model_id).resolve()
    if not candidate.is_relative_to(root) or candidate == root:
        raise ValueError("ID de modelo inválido.")
    return candidate


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _prune_old_models(root: Path, max_keep: int) -> None:
    if max_keep < 1 or not root.exists():
        return
    dirs = [
        entry
        for entry in root.iterdir()
        if entry.is_dir() and UUID_RE.match(entry.name)
    ]
    if len(dirs) <= max_keep:
        return
    dirs.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    for stale in dirs[max_keep:]:
        shutil.rmtree(stale, ignore_errors=True)


def save_model(
    pipeline: Any,
    metadata: dict[str, Any],
    base_dir: Path | None = None,
    max_keep: int = 20,
) -> str:
    """Persist a trained pipeline and SHA-256 metadata in an isolated UUID folder."""
    root = _get_root(base_dir)
    root.mkdir(parents=True, exist_ok=True)

    model_id = str(uuid.uuid4())
    model_dir = _resolve_model_dir(model_id, root)
    model_dir.mkdir(parents=True, exist_ok=False)

    pipeline_path = model_dir / "pipeline.joblib"
    joblib.dump(pipeline, pipeline_path)
    file_hash = _sha256_file(pipeline_path)

    record = dict(metadata)
    record["model_id"] = model_id
    record["sha256"] = file_hash
    record["created_at"] = datetime.now(timezone.utc).isoformat()

    metadata_path = model_dir / "metadata.json"
    metadata_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    _prune_old_models(root, max_keep=max_keep)
    return model_id


def get_model_paths(model_id: str, base_dir: Path | None = None) -> tuple[Path, dict[str, Any]]:
    """Verify integrity metadata and return the safe pipeline path + metadata."""
    model_dir = _resolve_model_dir(model_id, base_dir)
    pipeline_path = model_dir / "pipeline.joblib"
    metadata_path = model_dir / "metadata.json"

    if not pipeline_path.is_file() or not metadata_path.is_file():
        raise ValueError("El modelo solicitado no existe o ha expirado.")

    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValueError("Los metadatos del modelo están corruptos.") from exc

    expected_hash = metadata.get("sha256")
    if not isinstance(expected_hash, str) or not expected_hash:
        raise ValueError("Falta la firma de integridad del modelo.")

    actual_hash = _sha256_file(pipeline_path)
    if not hmac.compare_digest(expected_hash, actual_hash):
        raise ValueError("Verificación de integridad SHA-256 fallida para el modelo.")

    return pipeline_path, metadata


def load_model(model_id: str, base_dir: Path | None = None) -> tuple[Any, dict[str, Any]]:
    """Verify integrity and deserialize a persisted pipeline with its metadata."""
    pipeline_path, metadata = get_model_paths(model_id, base_dir)
    pipeline = joblib.load(pipeline_path)
    return pipeline, metadata


def coerce_live_payload(
    payload: dict[str, Any],
    feature_schema: list[dict[str, Any]],
) -> pd.DataFrame:
    """Convert live JSON prediction input using persisted training feature types."""
    if not isinstance(payload, dict):
        raise ValueError("La carga de predicción debe ser un objeto JSON.")

    row: dict[str, Any] = {}
    ordered_cols: list[str] = []

    for feat in feature_schema:
        name = str(feat["name"])
        ftype = feat.get("type", "categorical")
        ordered_cols.append(name)
        raw_val = payload.get(name)

        if raw_val is None or (isinstance(raw_val, str) and raw_val.strip() == ""):
            row[name] = np.nan
            continue

        if ftype == "numeric":
            try:
                num_val = float(str(raw_val).strip())
            except (TypeError, ValueError) as exc:
                raise ValueError(f"La variable '{name}' requiere un valor numérico válido.") from exc
            if not np.isfinite(num_val):
                raise ValueError(f"La variable '{name}' debe ser un número finito.")
            row[name] = num_val
        else:
            row[name] = str(raw_val).strip()

    return pd.DataFrame([row], columns=ordered_cols)
