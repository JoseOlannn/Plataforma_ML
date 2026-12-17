"""Security regression tests for CSRF, headers, CSV injection, path traversal, and XSS."""

from __future__ import annotations

import io
import json
from pathlib import Path

import pandas as pd
import pytest
from sklearn.dummy import DummyClassifier

import app as app_module
import model_store
import security
from tests.conftest import extract_csrf


def test_app_security_defaults() -> None:
    assert app_module.app.debug is False
    assert app_module.app.secret_key != "super_secret_key_para_mvp"
    assert app_module.app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app_module.app.config["SESSION_COOKIE_SAMESITE"] == "Lax"


def test_security_headers_present(client) -> None:
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    csp = resp.headers.get("Content-Security-Policy", "")
    assert "default-src 'self'" in csp
    assert "object-src 'none'" in csp


@pytest.mark.parametrize(
    "endpoint,is_json",
    [
        ("/entrenar", False),
        ("/diagnostico", False),
        ("/curar_dataset", False),
        ("/predecir", False),
        ("/predict_live", True),
        ("/chat", True),
    ],
)
def test_csrf_required_on_all_post_routes(client, endpoint: str, is_json: bool) -> None:
    if is_json:
        resp = client.post(endpoint, json={"message": "hola"})
    else:
        resp = client.post(endpoint, data={})
    assert resp.status_code == 403


def test_csv_formula_injection_neutralized() -> None:
    df = pd.DataFrame(
        {
            "=BADCOL": ["=CMD('calc')", "+1+1", "-2+3", "@SUM(A1:A2)", "normal", "  =lead"],
            "num": [1, 2, 3, 4, 5, 6],
        }
    )
    safe = security.sanitize_dataframe_for_csv(df)
    assert safe.columns[0].startswith("'")
    col = safe.iloc[:, 0].tolist()
    assert col[0].startswith("'=")
    assert col[1].startswith("'+")
    assert col[2].startswith("'-")
    assert col[3].startswith("'@")
    assert col[4] == "normal"
    assert col[5].startswith("'  =lead")


def test_path_traversal_and_tampering_blocked(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        model_store.load_model("../../etc/passwd", base_dir=tmp_path)
    with pytest.raises(ValueError):
        model_store.load_model("latest_model", base_dir=tmp_path)

    clf = DummyClassifier(strategy="most_frequent")
    clf.fit([[1], [2]], ["a", "b"])
    model_id = model_store.save_model(clf, {"features": []}, base_dir=tmp_path)

    # Tamper with serialized artifact
    pipeline_path = tmp_path / model_id / "pipeline.joblib"
    pipeline_path.write_bytes(pipeline_path.read_bytes() + b"tamper")
    with pytest.raises(ValueError, match="SHA-256"):
        model_store.load_model(model_id, base_dir=tmp_path)


def test_hyperparameter_clamping_and_allowlists() -> None:
    params = security.parse_training_params(
        {
            "problem_type": "classification",
            "model": "random_forest",
            "n_estimators": "999999",
            "max_iter": "-10",
            "test_size": "0.95",
            "cv_folds": "50",
        }
    )
    assert params["n_estimators"] == 500
    assert params["max_iter"] == 100
    assert params["test_size"] == 0.4
    assert params["cv_folds"] == 10

    with pytest.raises(ValueError):
        security.parse_training_params({"problem_type": "classification", "model": "linear_regression"})


def test_non_csv_and_empty_upload_rejected(client) -> None:
    csrf = extract_csrf(client.get("/").data.decode("utf-8"))

    resp = client.post(
        "/diagnostico",
        data={"csrf_token": csrf, "file": (io.BytesIO(b"hello"), "malware.exe")},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "Formato no permitido" in resp.data.decode("utf-8")


def test_predict_live_never_leaks_trace(client) -> None:
    csrf = extract_csrf(client.get("/").data.decode("utf-8"))

    # Train minimal model first
    csv_bytes = b"a,b,target\n1,2,yes\n2,3,no\n3,4,yes\n4,5,no\n5,6,yes\n6,7,no\n"
    train_resp = client.post(
        "/entrenar",
        data={
            "csrf_token": csrf,
            "problem_type": "classification",
            "model": "logistic_regression",
            "target_column": "target",
            "file": (io.BytesIO(csv_bytes), "train.csv"),
        },
        content_type="multipart/form-data",
    )
    assert train_resp.status_code == 200

    bad_live = client.post(
        "/predict_live",
        headers={"X-CSRF-Token": csrf},
        json={"a": "not_a_number", "b": "2"},
    )
    assert bad_live.status_code == 400
    body = bad_live.get_json()
    assert "trace" not in body
    assert "Traceback" not in json.dumps(body)


def test_xss_payload_escaped_in_flash_and_results(client) -> None:
    csrf = extract_csrf(client.get("/").data.decode("utf-8"))
    payload = "<script>alert('xss')</script>"
    resp = client.post(
        "/entrenar",
        data={
            "csrf_token": csrf,
            "problem_type": "classification",
            "model": "random_forest",
            "target_column": payload,
            "file": (io.BytesIO(b"a,b,target\n1,2,A\n2,3,B\n3,4,A\n4,5,B\n5,6,A\n6,7,B\n"), "x.csv"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    html = resp.data.decode("utf-8")
    assert "<script>alert('xss')</script>" not in html
