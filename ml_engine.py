"""Machine Learning training, validation, explainability, and visualization engine."""

from __future__ import annotations

import base64
import io
import logging
import time
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    GradientBoostingClassifier,
    GradientBoostingRegressor,
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
    root_mean_squared_error,
)
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_score, train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeRegressor

import model_store

logger = logging.getLogger(__name__)
sns.set_theme(style="whitegrid")

MODEL_LABELS: dict[str, str] = {
    "auto": "Auto-Comparar Modelos",
    "random_forest": "Random Forest Classifier",
    "gradient_boosting": "Gradient Boosting",
    "logistic_regression": "Regresión Logística",
    "svm": "Support Vector Machine (SVM)",
    "knn": "K-Nearest Neighbors (KNN)",
    "neural_network": "Red Neuronal (MLP)",
    "naive_bayes": "Naive Bayes",
    "random_forest_regressor": "Random Forest Regressor",
    "gradient_boosting_regressor": "Gradient Boosting Regressor",
    "linear_regression": "Regresión Lineal",
    "svm_regressor": "Support Vector Regressor (SVR)",
    "knn_regressor": "K-Nearest Neighbors Regressor",
    "neural_network_regressor": "Red Neuronal Regresiva (MLP)",
    "decision_tree": "Decision Tree Regressor",
}

AUTO_CLASSIFICATION_CANDIDATES = [
    "random_forest",
    "gradient_boosting",
    "logistic_regression",
    "svm",
    "knn",
    "naive_bayes",
]

AUTO_REGRESSION_CANDIDATES = [
    "random_forest_regressor",
    "gradient_boosting_regressor",
    "linear_regression",
    "svm_regressor",
    "knn_regressor",
    "decision_tree",
]


def _build_estimator(
    problem_type: str,
    model_type: str,
    n_estimators_val: int,
    max_iter_val: int,
    knn_neighbors: int,
) -> Any:
    if problem_type == "classification":
        builders = {
            "logistic_regression": lambda: LogisticRegression(max_iter=max_iter_val),
            "random_forest": lambda: RandomForestClassifier(
                n_estimators=n_estimators_val, random_state=42
            ),
            "gradient_boosting": lambda: GradientBoostingClassifier(
                n_estimators=n_estimators_val, random_state=42
            ),
            "svm": lambda: SVC(probability=True, random_state=42),
            "knn": lambda: KNeighborsClassifier(n_neighbors=knn_neighbors),
            "neural_network": lambda: MLPClassifier(random_state=42, max_iter=max_iter_val),
            "naive_bayes": lambda: GaussianNB(),
        }
    elif problem_type == "regression":
        builders = {
            "linear_regression": lambda: LinearRegression(),
            "decision_tree": lambda: DecisionTreeRegressor(random_state=42),
            "random_forest_regressor": lambda: RandomForestRegressor(
                n_estimators=n_estimators_val, random_state=42
            ),
            "gradient_boosting_regressor": lambda: GradientBoostingRegressor(
                n_estimators=n_estimators_val, random_state=42
            ),
            "svm_regressor": lambda: SVR(),
            "knn_regressor": lambda: KNeighborsRegressor(n_neighbors=knn_neighbors),
            "neural_network_regressor": lambda: MLPRegressor(
                random_state=42, max_iter=max_iter_val
            ),
        }
    else:
        raise ValueError(f"Tipo de problema no soportado: {problem_type}")

    builder = builders.get(model_type)
    if builder is None:
        raise ValueError(f"Modelo maestro no soportado: {model_type}")
    return builder()


def _make_cv(problem_type: str, y_train: pd.Series, cv_folds: int) -> Any:
    if problem_type == "classification":
        min_count = int(y_train.value_counts().min())
        n_splits = min(cv_folds, min_count)
        if n_splits < 2:
            return None
        return StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)

    n_splits = min(cv_folds, len(y_train))
    if n_splits < 2:
        return None
    return KFold(n_splits=n_splits, shuffle=True, random_state=42)


def _fig_to_base64(fig: plt.Figure) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    buf.seek(0)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _render_evaluation_plot(
    problem_type: str,
    y_all: pd.Series,
    y_test: pd.Series,
    predictions: np.ndarray,
) -> str:
    if problem_type == "classification":
        labels = sorted(y_all.unique().tolist())
        short_labels = [lbl[:14] + "..." if len(lbl) > 14 else lbl for lbl in labels]
        cm = confusion_matrix(y_test, predictions, labels=labels)
        fig_size = (6.5, 4.8) if len(labels) <= 6 else (7.5, 5.5)
        fig, ax = plt.subplots(figsize=fig_size)
        try:
            sns.heatmap(
                cm,
                annot=True,
                fmt="d",
                cmap="Blues",
                xticklabels=short_labels,
                yticklabels=short_labels,
                ax=ax,
            )
            ax.set_title("Matriz de Confusión (Test)", fontweight="bold")
            ax.set_xlabel("Predicción")
            ax.set_ylabel("Valor Real")
            plt.xticks(rotation=30, ha="right")
            plt.yticks(rotation=0)
            fig.tight_layout()
            return _fig_to_base64(fig)
        finally:
            plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
    try:
        ax1.scatter(y_test, predictions, alpha=0.65, color="#3730A3", edgecolors="white", s=45)
        min_v = float(min(y_test.min(), predictions.min()))
        max_v = float(max(y_test.max(), predictions.max()))
        ax1.plot([min_v, max_v], [min_v, max_v], "--", color="#B91C1C", linewidth=1.5)
        ax1.set_title("Valor Real vs. Predicción", fontweight="bold")
        ax1.set_xlabel("Valor Real")
        ax1.set_ylabel("Valor Predicho")

        residuals = np.asarray(y_test, dtype=float) - np.asarray(predictions, dtype=float)
        ax2.scatter(predictions, residuals, alpha=0.65, color="#047857", edgecolors="white", s=45)
        ax2.axhline(0.0, linestyle="--", color="#B91C1C", linewidth=1.5)
        ax2.set_title("Gráfico de Residuales", fontweight="bold")
        ax2.set_xlabel("Valor Predicho")
        ax2.set_ylabel("Residual (Real - Predicho)")

        fig.tight_layout()
        return _fig_to_base64(fig)
    finally:
        plt.close(fig)


def _render_xai_plot(
    model_pipeline: Pipeline,
    preprocessor: ColumnTransformer,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    problem_type: str,
) -> tuple[str | None, str | None]:
    model_step = model_pipeline.named_steps["model"]
    importances: np.ndarray | None = None
    feature_labels: list[str] = []
    xai_method: str | None = None

    try:
        transformed_names = [n.split("__")[-1] for n in preprocessor.get_feature_names_out()]
    except Exception:
        transformed_names = []

    if hasattr(model_step, "feature_importances_") and transformed_names:
        raw_imp = np.asarray(model_step.feature_importances_, dtype=float)
        if len(raw_imp) == len(transformed_names):
            importances = raw_imp
            feature_labels = transformed_names
            xai_method = "native"
    elif hasattr(model_step, "coef_") and transformed_names:
        coef = np.asarray(model_step.coef_, dtype=float)
        if coef.ndim == 2:
            raw_imp = np.mean(np.abs(coef), axis=0)
        else:
            raw_imp = np.abs(coef)
        if len(raw_imp) == len(transformed_names):
            importances = raw_imp
            feature_labels = transformed_names
            xai_method = "native"

    if importances is None and len(X_test) >= 3:
        try:
            n_repeats = 5 if X_test.shape[1] <= 30 else 3
            scoring = "accuracy" if problem_type == "classification" else "r2"
            perm = permutation_importance(
                model_pipeline,
                X_test,
                y_test,
                n_repeats=n_repeats,
                random_state=42,
                scoring=scoring,
            )
            importances = np.maximum(0.0, np.asarray(perm.importances_mean, dtype=float))
            feature_labels = [str(c) for c in X_test.columns]
            xai_method = "permutation"
        except Exception as exc:
            logger.warning("Permutation importance omitido: %s", exc)
            return None, None

    if importances is None or not feature_labels:
        return None, None

    series = pd.Series(importances, index=feature_labels).nlargest(10).sort_values()
    if series.empty or float(series.abs().sum()) == 0.0:
        return None, xai_method

    fig, ax = plt.subplots(figsize=(6.5, 4.3))
    try:
        series.plot(kind="barh", color="#3730A3", ax=ax)
        title = (
            "Importancia de Variables (XAI Nativa)"
            if xai_method == "native"
            else "Importancia de Variables (Permutación)"
        )
        ax.set_title(title, fontweight="bold")
        ax.set_xlabel("Impacto Relativo")
        fig.tight_layout()
        return _fig_to_base64(fig), xai_method
    finally:
        plt.close(fig)


def _render_correlation_plot(X: pd.DataFrame, numeric_features: list[str]) -> str | None:
    if len(numeric_features) < 2:
        return None

    selected = numeric_features
    if len(selected) > 15:
        variances = X[selected].var(numeric_only=True).sort_values(ascending=False)
        selected = variances.head(15).index.tolist()

    corr = X[selected].corr()
    if corr.empty:
        return None

    fig, ax = plt.subplots(figsize=(6.5, 5.2))
    try:
        sns.heatmap(
            corr,
            annot=len(selected) <= 10,
            cmap="coolwarm",
            fmt=".2f",
            square=True,
            linewidths=0.5,
            vmin=-1,
            vmax=1,
            ax=ax,
        )
        ax.set_title("Mapa de Correlación Numérica", fontweight="bold")
        plt.xticks(rotation=30, ha="right")
        fig.tight_layout()
        return _fig_to_base64(fig)
    finally:
        plt.close(fig)


def _build_feature_info(
    X: pd.DataFrame,
    numeric_features: list[str],
) -> list[dict[str, Any]]:
    info: list[dict[str, Any]] = []
    numeric_set = set(numeric_features)

    for col in X.columns:
        series = X[col].dropna()
        example = str(series.iloc[0]) if not series.empty else ""
        if col in numeric_set:
            info.append(
                {
                    "name": str(col),
                    "type": "numeric",
                    "example": example,
                    "min": round(float(series.min()), 4) if not series.empty else None,
                    "max": round(float(series.max()), 4) if not series.empty else None,
                    "options": [],
                }
            )
        else:
            unique_vals = series.astype(str).unique().tolist()
            options = sorted(unique_vals)[:25] if 1 <= len(unique_vals) <= 25 else []
            info.append(
                {
                    "name": str(col),
                    "type": "categorical",
                    "example": example,
                    "min": None,
                    "max": None,
                    "options": options,
                }
            )
    return info


def _assess_generalization(
    problem_type: str,
    train_score: float,
    test_score: float,
) -> dict[str, Any]:
    gap = round(float(train_score - test_score), 4)
    if problem_type == "classification":
        if gap > 0.10:
            status = "overfitting"
        elif train_score < 0.60 and test_score < 0.60:
            status = "underfitting"
        else:
            status = "healthy"
    else:
        if gap > 0.15:
            status = "overfitting"
        elif train_score < 0.30 and test_score < 0.30:
            status = "underfitting"
        else:
            status = "healthy"

    return {
        "status": status,
        "train_score": round(float(train_score), 4),
        "test_score": round(float(test_score), 4),
        "gap": gap,
    }


def _process_and_train_internal(
    df: pd.DataFrame,
    problem_type: str,
    target_column: str | None,
    model_type: str,
    n_estimators_val: int = 100,
    max_iter_val: int = 2000,
    test_size: float = 0.2,
    cv_folds: int = 5,
    save_model: bool = True,
) -> dict[str, Any]:
    if df is None or df.empty:
        raise ValueError("El dataset está vacío.")

    test_size = max(0.1, min(0.4, float(test_size)))
    cv_folds = max(2, min(10, int(cv_folds)))
    n_estimators_val = max(10, min(500, int(n_estimators_val)))
    max_iter_val = max(100, min(3000, int(max_iter_val)))

    work_df = df.loc[:, ~df.columns.duplicated()].copy()
    work_df.columns = [str(c) for c in work_df.columns]

    if not target_column:
        target_column = work_df.columns[-1]

    if target_column not in work_df.columns:
        raise ValueError(f"La columna objetivo '{target_column}' no existe en el dataset.")

    work_df = work_df.replace([np.inf, -np.inf], np.nan)
    work_df = work_df.dropna(subset=[target_column])

    if len(work_df) < 5:
        raise ValueError(
            "El dataset es demasiado pequeño tras limpiar filas sin objetivo (menos de 5 filas)."
        )

    y_raw = work_df[target_column]
    X = work_df.drop(columns=[target_column]).copy()

    if X.shape[1] < 1:
        raise ValueError(
            "El dataset no tiene columnas de atributos válidas (solo contiene la columna objetivo)."
        )

    y_values = np.ravel(y_raw.values)
    if problem_type == "classification":
        y = pd.Series(y_values).astype(str).str.strip()
        if (y == "").any():
            valid_mask = (y != "").to_numpy()
            X = X.loc[valid_mask].copy()
            y = y.loc[valid_mask].reset_index(drop=True)
    elif problem_type == "regression":
        try:
            y = pd.to_numeric(pd.Series(y_values), errors="raise").astype(float)
        except (TypeError, ValueError) as exc:
            sample = pd.Series(y_values).dropna().iloc[0] if len(y_values) else ""
            raise ValueError(
                f'Elegiste Regresión, pero "{target_column}" contiene texto (ej. "{sample}"). '
                "La regresión requiere valores numéricos continuos."
            ) from exc
    else:
        raise ValueError(f"Tipo de problema no soportado: {problem_type}")

    X = X.reset_index(drop=True)
    y = y.reset_index(drop=True)

    if len(X) < 5:
        raise ValueError("Se requieren al menos 5 filas completas para entrenar.")

    preprocessing_notes: list[str] = []

    all_nan_cols = [c for c in X.columns if X[c].isna().all()]
    if all_nan_cols:
        X = X.drop(columns=all_nan_cols)
        preprocessing_notes.append(
            f"Columnas 100% vacías eliminadas: {', '.join(all_nan_cols[:5])}"
        )

    constant_cols = [c for c in X.columns if X[c].nunique(dropna=True) <= 1]
    if constant_cols and len(constant_cols) < X.shape[1]:
        X = X.drop(columns=constant_cols)
        preprocessing_notes.append(
            f"Columnas constantes eliminadas: {', '.join(constant_cols[:5])}"
        )

    if X.shape[1] < 1:
        raise ValueError("No quedan atributos útiles tras limpiar columnas vacías o constantes.")

    numeric_features = [
        c
        for c in X.select_dtypes(include=[np.number]).columns.tolist()
        if not pd.api.types.is_bool_dtype(X[c])
    ]
    categorical_features = [c for c in X.columns.tolist() if c not in numeric_features]

    # Prune high-uniqueness text ID-like columns if other attributes remain
    id_like_cols = [
        c
        for c in categorical_features
        if len(X) >= 20 and (X[c].nunique(dropna=True) / len(X)) > 0.95
    ]
    if id_like_cols and (X.shape[1] - len(id_like_cols)) >= 1:
        X = X.drop(columns=id_like_cols)
        categorical_features = [c for c in categorical_features if c not in id_like_cols]
        preprocessing_notes.append(
            f"Posibles columnas de ID único excluidas: {', '.join(id_like_cols[:5])}"
        )

    capped_cats: list[str] = []
    for col in categorical_features:
        non_null = X[col].notna()
        X[col] = X[col].astype(object)
        X.loc[non_null, col] = X.loc[non_null, col].astype(str).str.strip()
        if X[col].nunique(dropna=True) > 20:
            capped_cats.append(col)

    if capped_cats:
        preprocessing_notes.append(
            f"Alta cardinalidad acotada (top 20 categorías): {', '.join(capped_cats[:5])}"
        )

    if not numeric_features and not categorical_features:
        raise ValueError("El archivo no posee columnas de atributos aprovechables.")

    stratify_arg = None
    if problem_type == "classification":
        class_counts = y.value_counts()
        n_classes = int(y.nunique())
        n_test = int(np.floor(len(y) * test_size))
        n_train = len(y) - n_test
        if int(class_counts.min()) >= 2 and n_test >= n_classes and n_train >= n_classes:
            stratify_arg = y
        else:
            preprocessing_notes.append(
                "Split sin estratificación debido a clases minoritarias (< 2 muestras o test pequeño)."
            )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=stratify_arg
    )

    if problem_type == "classification":
        unique_classes = int(y_train.nunique())
        if unique_classes < 2:
            raise ValueError(
                "El conjunto de entrenamiento quedó con una sola clase. Se necesitan al menos 2 clases."
            )
        if unique_classes > 50 and unique_classes > (len(y_train) * 0.1):
            raise ValueError(
                f"La columna '{target_column}' tiene demasiadas clases únicas ({unique_classes}). "
                "Parece un problema de Regresión continua."
            )
        if model_type == "logistic_regression" and unique_classes > 20:
            raise ValueError(
                f"Regresión Logística no es recomendable con {unique_classes} clases distintas. "
                "Usa Auto-Comparar, Random Forest o Gradient Boosting."
            )

    transformers = []
    if numeric_features:
        transformers.append(
            (
                "num",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numeric_features,
            )
        )
    if categorical_features:
        transformers.append(
            (
                "cat",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        (
                            "onehot",
                            OneHotEncoder(
                                handle_unknown="ignore",
                                max_categories=20,
                                min_frequency=0.01,
                                sparse_output=False,
                            ),
                        ),
                    ]
                ),
                categorical_features,
            )
        )

    preprocessor = ColumnTransformer(transformers=transformers)

    cv = _make_cv(problem_type, y_train, cv_folds)
    effective_fold_train = (
        int(len(X_train) * (cv.get_n_splits() - 1) / cv.get_n_splits())
        if cv is not None
        else len(X_train)
    )
    knn_neighbors = min(5, max(1, effective_fold_train - 1)) if effective_fold_train > 1 else 1

    leaderboard: list[dict[str, Any]] | None = None
    cv_mean: float | None = None
    cv_std: float | None = None
    selected_model_type = model_type

    if model_type == "auto":
        candidates = (
            list(AUTO_CLASSIFICATION_CANDIDATES)
            if problem_type == "classification"
            else list(AUTO_REGRESSION_CANDIDATES)
        )
        if problem_type == "classification" and y_train.nunique() > 20:
            candidates = [c for c in candidates if c != "logistic_regression"]

        scoring = "f1_weighted" if problem_type == "classification" else "r2"
        leaderboard_rows: list[dict[str, Any]] = []
        auto_start = time.monotonic()

        for idx, cand in enumerate(candidates):
            if idx > 0 and (time.monotonic() - auto_start) > 25.0:
                preprocessing_notes.append(
                    "Auto-Comparación finalizada por presupuesto de tiempo (25 s) tras evaluar los primeros modelos."
                )
                break
            cand_start = time.monotonic()
            try:
                est = _build_estimator(
                    problem_type, cand, n_estimators_val, max_iter_val, knn_neighbors
                )
                cand_pipe = Pipeline(
                    steps=[("preprocessor", clone(preprocessor)), ("model", est)]
                )
                if cv is not None:
                    scores = cross_val_score(
                        cand_pipe, X_train, y_train, cv=cv, scoring=scoring
                    )
                    mean_val = float(np.nanmean(scores))
                    std_val = float(np.nanstd(scores))
                else:
                    cand_pipe.fit(X_train, y_train)
                    preds_tmp = cand_pipe.predict(X_test)
                    mean_val = float(
                        f1_score(y_test, preds_tmp, average="weighted", zero_division=0)
                        if problem_type == "classification"
                        else r2_score(y_test, preds_tmp)
                    )
                    std_val = 0.0

                if np.isfinite(mean_val):
                    leaderboard_rows.append(
                        {
                            "model_type": cand,
                            "display_name": MODEL_LABELS.get(cand, cand),
                            "cv_mean": round(mean_val, 4),
                            "cv_std": round(std_val, 4),
                            "time_ms": int((time.monotonic() - cand_start) * 1000),
                            "is_winner": False,
                        }
                    )
            except Exception as exc:
                logger.warning("Candidato %s falló en Auto-Comparar: %s", cand, exc)

        if not leaderboard_rows:
            raise ValueError(
                "Ninguno de los modelos candidatos pudo completar el entrenamiento con estos datos."
            )

        leaderboard_rows.sort(key=lambda row: row["cv_mean"], reverse=True)
        leaderboard_rows[0]["is_winner"] = True
        leaderboard = leaderboard_rows
        selected_model_type = leaderboard_rows[0]["model_type"]
        cv_mean = leaderboard_rows[0]["cv_mean"]
        cv_std = leaderboard_rows[0]["cv_std"]

    base_model = _build_estimator(
        problem_type, selected_model_type, n_estimators_val, max_iter_val, knn_neighbors
    )
    model_pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("model", base_model)])

    fit_start = time.monotonic()
    try:
        model_pipeline.fit(X_train, y_train)
    except Exception as exc:
        logger.warning("Error entrenando %s: %s", selected_model_type, exc)
        raise ValueError(
            "No se pudo entrenar el modelo con los datos proporcionados. "
            "Revisa los formatos de columnas o prueba otro algoritmo."
        ) from exc
    training_time_ms = int((time.monotonic() - fit_start) * 1000)

    if cv_mean is None and cv is not None:
        try:
            scoring = "f1_weighted" if problem_type == "classification" else "r2"
            cv_pipe = Pipeline(
                steps=[
                    ("preprocessor", clone(preprocessor)),
                    (
                        "model",
                        _build_estimator(
                            problem_type,
                            selected_model_type,
                            n_estimators_val,
                            max_iter_val,
                            knn_neighbors,
                        ),
                    ),
                ]
            )
            scores = cross_val_score(cv_pipe, X_train, y_train, cv=cv, scoring=scoring)
            if np.isfinite(scores).any():
                cv_mean = round(float(np.nanmean(scores)), 4)
                cv_std = round(float(np.nanstd(scores)), 4)
        except Exception as exc:
            logger.warning("Validación cruzada omitida: %s", exc)

    try:
        train_predictions = model_pipeline.predict(X_train)
        predictions = model_pipeline.predict(X_test)
    except Exception as exc:
        logger.warning("Error evaluando modelo %s: %s", selected_model_type, exc)
        raise ValueError("El modelo entrenó, pero falló al generar predicciones de validación.") from exc

    metrics: dict[str, Any] = {}
    if problem_type == "classification":
        train_score = float(accuracy_score(y_train, train_predictions))
        test_score = float(accuracy_score(y_test, predictions))
        metrics["Accuracy"] = round(test_score, 4)
        metrics["F1-Score (Weighted)"] = round(
            float(f1_score(y_test, predictions, average="weighted", zero_division=0)), 4
        )
        metrics["F1-Score (Macro)"] = round(
            float(f1_score(y_test, predictions, average="macro", zero_division=0)), 4
        )
        metrics["Precision (Weighted)"] = round(
            float(precision_score(y_test, predictions, average="weighted", zero_division=0)), 4
        )
        metrics["Recall (Weighted)"] = round(
            float(recall_score(y_test, predictions, average="weighted", zero_division=0)), 4
        )

        if hasattr(model_pipeline, "predict_proba") and y_test.nunique() >= 2:
            try:
                y_proba = model_pipeline.predict_proba(X_test)
                model_classes = list(model_pipeline.named_steps["model"].classes_)
                if len(model_classes) == 2 and set(y_test.unique()).issubset(set(model_classes)):
                    auc = roc_auc_score(
                        (y_test == model_classes[1]).astype(int), y_proba[:, 1]
                    )
                    metrics["ROC-AUC"] = round(float(auc), 4)
                elif len(model_classes) > 2 and set(y_test.unique()).issubset(set(model_classes)):
                    auc = roc_auc_score(
                        y_test,
                        y_proba,
                        multi_class="ovr",
                        average="weighted",
                        labels=model_classes,
                    )
                    metrics["ROC-AUC"] = round(float(auc), 4)
            except Exception as exc:
                logger.debug("ROC-AUC omitido: %s", exc)

        if cv_mean is not None and cv_std is not None:
            metrics["CV F1 (Mean ± Std)"] = f"{cv_mean:.4f} ± {cv_std:.4f}"
        metrics["Train Accuracy"] = round(train_score, 4)
    else:
        train_score = float(r2_score(y_train, train_predictions))
        test_score = float(r2_score(y_test, predictions))
        metrics["R2 Score"] = round(test_score, 4)
        metrics["RMSE"] = round(float(root_mean_squared_error(y_test, predictions)), 4)
        metrics["MAE"] = round(float(mean_absolute_error(y_test, predictions)), 4)
        metrics["MSE"] = round(float(mean_squared_error(y_test, predictions)), 4)
        if cv_mean is not None and cv_std is not None:
            metrics["CV R2 (Mean ± Std)"] = f"{cv_mean:.4f} ± {cv_std:.4f}"
        metrics["Train R2"] = round(train_score, 4)

    overfit_info = _assess_generalization(problem_type, train_score, test_score)
    class_dist = y.value_counts().to_dict() if problem_type == "classification" else None

    fitted_preprocessor = model_pipeline.named_steps["preprocessor"]
    plot_url = _render_evaluation_plot(problem_type, y, y_test, predictions)
    feature_importance_plot, xai_method = _render_xai_plot(
        model_pipeline, fitted_preprocessor, X_test, y_test, problem_type
    )
    correlation_plot = _render_correlation_plot(X, numeric_features)
    feature_info = _build_feature_info(X, numeric_features)

    model_id: str | None = None
    if save_model:
        metadata = {
            "problem_type": problem_type,
            "model_name": selected_model_type,
            "requested_model": model_type,
            "target_column": target_column,
            "metrics": metrics,
            "cv_mean": cv_mean,
            "cv_std": cv_std,
            "overfit_status": overfit_info["status"],
            "features": feature_info,
        }
        model_id = model_store.save_model(model_pipeline, metadata)

    return {
        "model_id": model_id,
        "problem_type": problem_type,
        "model_name": selected_model_type,
        "requested_model": model_type,
        "display_model_name": MODEL_LABELS.get(selected_model_type, selected_model_type),
        "target_column": target_column,
        "metrics": metrics,
        "cv_mean": cv_mean,
        "cv_std": cv_std,
        "overfit_info": overfit_info,
        "leaderboard": leaderboard,
        "preprocessing_notes": preprocessing_notes,
        "xai_method": xai_method,
        "plot_url": plot_url,
        "feature_importance_plot": feature_importance_plot,
        "correlation_plot": correlation_plot,
        "training_time_ms": training_time_ms,
        "class_dist": class_dist,
        "features_list": X.columns.tolist(),
        "feature_info": feature_info,
    }


def process_and_train(
    df: pd.DataFrame,
    problem_type: str,
    target_column: str | None,
    model_type: str,
    n_estimators_val: int = 100,
    max_iter_val: int = 2000,
    test_size: float = 0.2,
    cv_folds: int = 5,
    save_model: bool = True,
) -> dict[str, Any]:
    """Public entrypoint to sanitize, train, cross-validate, explain, and persist a model."""
    try:
        return _process_and_train_internal(
            df=df,
            problem_type=problem_type,
            target_column=target_column,
            model_type=model_type,
            n_estimators_val=n_estimators_val,
            max_iter_val=max_iter_val,
            test_size=test_size,
            cv_folds=cv_folds,
            save_model=save_model,
        )
    except ValueError:
        raise
    except Exception as exc:
        logger.exception("Error inesperado en process_and_train")
        raise ValueError(
            "Ocurrió un error interno al procesar o entrenar los datos. "
            "Verifica el archivo e inténtalo de nuevo."
        ) from exc
