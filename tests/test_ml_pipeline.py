"""Tests for ml_engine.py and schema-guided live coercion."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import model_store
from ml_engine import process_and_train


def _make_classification_df(n: int = 60) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    x1 = rng.normal(size=n)
    x2 = rng.uniform(0, 10, size=n)
    cat = rng.choice(["A", "B", "C"], size=n)
    y = np.where(x1 + 0.1 * x2 > 0.5, "pos", "neg")
    return pd.DataFrame({"num1": x1, "num2": x2, "cat1": cat, "target": y})


def _make_regression_df(n: int = 60) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    x1 = rng.normal(size=n)
    x2 = rng.uniform(1, 20, size=n)
    cat = rng.choice(["X", "Y"], size=n)
    y = 3.5 * x1 + 2.0 * x2 + rng.normal(scale=0.5, size=n)
    return pd.DataFrame({"num1": x1, "num2": x2, "cat1": cat, "target": y})


@pytest.mark.parametrize(
    "model_name",
    [
        "random_forest",
        "gradient_boosting",
        "logistic_regression",
        "svm",
        "knn",
        "neural_network",
        "naive_bayes",
    ],
)
def test_all_classification_models_and_universal_xai(isolated_env, model_name: str) -> None:
    df = _make_classification_df()
    res = process_and_train(df, "classification", "target", model_name, max_iter_val=300)
    assert res["model_id"]
    assert "Accuracy" in res["metrics"]
    assert "F1-Score (Weighted)" in res["metrics"]
    assert res["cv_mean"] is not None
    assert res["overfit_info"]["status"] in {"healthy", "overfitting", "underfitting"}
    assert res["plot_url"]
    assert res["feature_importance_plot"]


@pytest.mark.parametrize(
    "model_name",
    [
        "random_forest_regressor",
        "gradient_boosting_regressor",
        "linear_regression",
        "svm_regressor",
        "knn_regressor",
        "neural_network_regressor",
        "decision_tree",
    ],
)
def test_all_regression_models_and_metrics(isolated_env, model_name: str) -> None:
    df = _make_regression_df()
    res = process_and_train(df, "regression", "target", model_name, max_iter_val=300)
    assert res["model_id"]
    assert "R2 Score" in res["metrics"]
    assert "RMSE" in res["metrics"]
    assert res["cv_mean"] is not None
    assert res["plot_url"]
    assert res["feature_importance_plot"]


def test_auto_compare_classification_and_regression(isolated_env) -> None:
    res_cls = process_and_train(_make_classification_df(50), "classification", "target", "auto")
    assert res_cls["leaderboard"] is not None
    assert len(res_cls["leaderboard"]) >= 2
    assert sum(1 for row in res_cls["leaderboard"] if row["is_winner"]) == 1
    scores = [row["cv_mean"] for row in res_cls["leaderboard"]]
    assert scores == sorted(scores, reverse=True)

    res_reg = process_and_train(_make_regression_df(50), "regression", "target", "auto")
    assert res_reg["leaderboard"] is not None
    assert sum(1 for row in res_reg["leaderboard"] if row["is_winner"]) == 1


def test_preprocessing_handles_dirty_columns_inf_and_multiclass_coef(isolated_env) -> None:
    rng = np.random.default_rng(123)
    n = 60
    df = pd.DataFrame(
        {
            "id_col": [f"UID_{i}" for i in range(n)],
            "all_null": [np.nan] * n,
            "const_col": ["same"] * n,
            "high_card": [f"cat_{i % 35}" for i in range(n)],
            "num_with_inf": np.where(np.arange(n) == 0, np.inf, rng.normal(size=n)),
            "target": rng.choice(["c1", "c2", "c3"], size=n),
        }
    )
    res = process_and_train(df, "classification", "target", "logistic_regression")
    assert res["feature_importance_plot"]
    assert "id_col" not in res["features_list"]
    assert "all_null" not in res["features_list"]
    assert "const_col" not in res["features_list"]
    assert len(res["preprocessing_notes"]) >= 3


def test_coerce_live_payload_preserves_leading_zero_categories() -> None:
    schema = [
        {"name": "zip_code", "type": "categorical"},
        {"name": "income", "type": "numeric"},
    ]
    df_live = model_store.coerce_live_payload({"zip_code": "00123", "income": "45000.5"}, schema)
    assert df_live["zip_code"].iloc[0] == "00123"
    assert isinstance(df_live["zip_code"].iloc[0], str)
    assert float(df_live["income"].iloc[0]) == pytest.approx(45000.5)
