"""End-to-end Flask route tests with valid CSRF tokens."""

from __future__ import annotations

import io

from tests.conftest import extract_csrf


SAMPLE_CLASS_CSV = (
    b"age,income,city,approved\n"
    b"22,1200,CDMX,no\n"
    b"35,4500,MTY,yes\n"
    b"41,6200,CDMX,yes\n"
    b"19,900,GDL,no\n"
    b"29,3100,MTY,yes\n"
    b"25,1800,GDL,no\n"
    b"48,8000,CDMX,yes\n"
    b"31,2600,MTY,no\n"
    b"39,5100,CDMX,yes\n"
    b"21,1100,GDL,no\n"
    b"45,7300,CDMX,yes\n"
    b"27,2000,GDL,no\n"
)


def test_full_end_to_end_training_prediction_downloads_and_history(client) -> None:
    home = client.get("/")
    assert home.status_code == 200
    csrf = extract_csrf(home.data.decode("utf-8"))

    # 1. Diagnostics
    diag = client.post(
        "/diagnostico",
        data={"csrf_token": csrf, "file": (io.BytesIO(SAMPLE_CLASS_CSV), "sample.csv")},
        content_type="multipart/form-data",
    )
    assert diag.status_code == 200
    assert "sample.csv" in diag.data.decode("utf-8")

    # 2. Clean dataset
    dirty_csv = b"a,b\n=1+1,10\n=1+1,10\nhello,\n"
    curar = client.post(
        "/curar_dataset",
        data={"csrf_token": csrf, "file": (io.BytesIO(dirty_csv), "dirty.csv")},
        content_type="multipart/form-data",
    )
    assert curar.status_code == 200
    curated_text = curar.data.decode("utf-8")
    assert "'=1+1" in curated_text

    # 3. Auto-compare train
    train = client.post(
        "/entrenar",
        data={
            "csrf_token": csrf,
            "problem_type": "classification",
            "model": "auto",
            "target_column": "approved",
            "cv_folds": "3",
            "file": (io.BytesIO(SAMPLE_CLASS_CSV), "sample.csv"),
        },
        content_type="multipart/form-data",
    )
    assert train.status_code == 200
    train_html = train.data.decode("utf-8")
    assert "Auto-Compare" in train_html
    assert "Accuracy" in train_html

    # 4. Live prediction with probabilities
    live = client.post(
        "/predict_live",
        headers={"X-CSRF-Token": csrf},
        json={"age": "40", "income": "5500", "city": "CDMX"},
    )
    assert live.status_code == 200
    live_json = live.get_json()
    assert live_json["prediction"] in {"yes", "no"}
    assert isinstance(live_json["probabilities"], list)

    # 5. Batch CSV prediction
    batch_csv = b"age,income,city\n40,5500,CDMX\n20,1000,GDL\n"
    batch = client.post(
        "/predecir",
        data={"csrf_token": csrf, "file": (io.BytesIO(batch_csv), "new.csv")},
        content_type="multipart/form-data",
    )
    assert batch.status_code == 200
    assert "Predicciones_IA" in batch.data.decode("utf-8")

    # 6. Model & script downloads
    dl_model = client.get("/download_model")
    assert dl_model.status_code == 200
    assert len(dl_model.data) > 100

    dl_code = client.get("/download_code")
    assert dl_code.status_code == 200
    code_text = dl_code.data.decode("utf-8")
    assert "joblib.load" in code_text
    assert "'age'" in code_text

    # 7. History page
    hist = client.get("/historial")
    assert hist.status_code == 200
    assert "approved" in hist.data.decode("utf-8")

    # 8. Chatbot simulated fallback (GEMINI_API_KEY cleared in fixture)
    chat_resp = client.post(
        "/chat",
        headers={"X-CSRF-Token": csrf},
        json={"message": "¿Qué es Random Forest?"},
    )
    assert chat_resp.status_code == 200
    assert "Modo Simulado" in chat_resp.get_json()["response"]
