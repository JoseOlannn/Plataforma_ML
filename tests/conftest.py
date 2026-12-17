"""Shared pytest fixtures for isolated DB, model store, and Flask test client."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import app as app_module
import model_store


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Isolate SQLite DB and model store directory per test."""
    models_dir = tmp_path / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    db_path = tmp_path / "test_history.db"

    monkeypatch.setattr(model_store, "MODELS_DIR", models_dir)
    monkeypatch.setattr(app_module, "DB_PATH", str(db_path))
    monkeypatch.setenv("GEMINI_API_KEY", "")
    app_module.init_db()
    return {"models_dir": models_dir, "db_path": db_path}


@pytest.fixture()
def client(isolated_env):
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as test_client:
        yield test_client


def extract_csrf(html_text: str) -> str:
    match = re.search(r'<meta name="csrf-token" content="([^"]+)"', html_text)
    assert match, "CSRF meta tag missing from HTML response"
    return match.group(1)
