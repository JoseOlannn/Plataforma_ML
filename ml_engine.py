import os
import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.svm import SVC, SVR
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, mean_absolute_error, mean_squared_error, r2_score
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64

def _process_and_train_internal(df, problem_type, target_column, model_type, n_estimators_val=100, max_iter_val=2000):
    if not target_column:
        target_column = df.columns[-1]
        
    # 1. SANITIZAR DATOS: Eliminar columnas duplicadas y limpiar la columna objetivo
    df = df.loc[:, ~df.columns.duplicated()]
    
    if target_column not in df.columns:
        raise ValueError(f"La columna objetivo '{target_column}' no existe en el sistema.")

    # Eliminar filas donde no hay respuesta (NaN) en la columna objetivo
    df = df.dropna(subset=[target_column])

    y = df[target_column]
    X = df.drop(columns=[target_column])

    # Asegurar que y sea 1-Dimensional (por si el dropna o algo más lo volvió 2D)
    y_values = np.ravel(y.values)
    
    if problem_type == 'classification':
        y = pd.Series(y_values).astype(str)
    else:
        y = pd.Series(y_values)

    if X.shape[0] < 5:
        raise ValueError('El dataset es demasiado pequeño tras limpiar los vacíos (menos de 5 filas de atributos). Sube datos válidos y completos.')
        
    if X.shape[1] < 1:
        raise ValueError('El dataset no tiene columnas de atributos válidas. (Solo subiste la columna objetivo).')

    if problem_type == 'regression' and not pd.api.types.is_numeric_dtype(y):
        example_val = y.dropna().iloc[0] if not y.empty else ""
        raise ValueError(f'Error: Elegiste Regresión, pero la columna "{target_column}" tiene texto (ej. "{example_val}"). La regresión predice números continuos. Cambia a Clasificación.')

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    if problem_type == 'classification' and len(y_train.unique()) < 2:
        raise ValueError('Cuidado: Los datos de entrenamiento solo aprendieron una clase. El sistema necesita variación de respuesta (ej. tener ambos "Sí" y "No").')

    # Identificar las características numéricas y categóricas para el súper Pipeline
    numeric_features = X.select_dtypes(include=['int64', 'float64']).columns.tolist()
    categorical_features = X.select_dtypes(exclude=['int64', 'float64']).columns.tolist()

    if len(numeric_features) == 0 and len(categorical_features) == 0:
        raise ValueError('El archivo no posee columnas de atributos aprovechables.')

    # Procesador para NÚMEROS (imputar promedios y escalar estándar)
    numeric_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='mean')),
        ('scaler', StandardScaler())
    ])

    # Procesador para TEXTO/CATEGORÍAS (imputar más frecuente, crear columnas booleanas - OHE)
    categorical_transformer = Pipeline(steps=[
        ('imputer', SimpleImputer(strategy='most_frequent')),
        ('onehot', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
    ])

    # Ensamblar las transformaciones
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numeric_transformer, numeric_features),
            ('cat', categorical_transformer, categorical_features)
        ])

    # Crear la lógica del Algoritmo Matemático (Massive Expansion V5)
    base_model = None
    if problem_type == 'classification':
        if model_type == 'logistic_regression':
            base_model = LogisticRegression(max_iter=max_iter_val)
        elif model_type == 'random_forest':
            base_model = RandomForestClassifier(n_estimators=n_estimators_val, random_state=42)
        elif model_type == 'gradient_boosting':
            base_model = GradientBoostingClassifier(n_estimators=n_estimators_val, random_state=42)
        elif model_type == 'svm':
            base_model = SVC(probability=True, random_state=42)
        elif model_type == 'knn':
            base_model = KNeighborsClassifier(n_neighbors=5)
        elif model_type == 'neural_network':
            base_model = MLPClassifier(random_state=42, max_iter=max_iter_val)
        elif model_type == 'naive_bayes':
            base_model = GaussianNB()
            
    elif problem_type == 'regression':
        if model_type == 'linear_regression':
            base_model = LinearRegression()
        elif model_type == 'decision_tree':
            base_model = DecisionTreeRegressor(random_state=42)
        elif model_type == 'random_forest_regressor':
            base_model = RandomForestRegressor(n_estimators=n_estimators_val, random_state=42)
        elif model_type == 'gradient_boosting_regressor':
            base_model = GradientBoostingRegressor(n_estimators=n_estimators_val, random_state=42)
        elif model_type == 'svm_regressor':
            base_model = SVR()
        elif model_type == 'knn_regressor':
            base_model = KNeighborsRegressor(n_neighbors=5)
        elif model_type == 'neural_network_regressor':
            base_model = MLPRegressor(random_state=42, max_iter=max_iter_val)

    if base_model is None:
        raise ValueError(f"Modelo maestro no soportado: {model_type}")

    # === ALGORITHM SPECIFIC VALIDATIONS ===
    # Prevenir errores crípticos (como 'estimators_') interceptando incompatibilidades conocidas antes de entrenar
    
    if problem_type == 'classification':
        unique_classes = y_train.nunique()
        if unique_classes > 50 and unique_classes > (len(y_train) * 0.1):
            raise ValueError(f"No se puede usar Clasificación porque tu columna '{target_column}' tiene demasiados valores diferentes ({unique_classes}). Esto parece un problema de Regresión continua. Por favor, selecciona Regresión o agrupa tus datos.")

    if model_type == 'logistic_regression':
        if len(y_train.unique()) > 20:
            raise ValueError(f"Regresión Logística fallará al intentar clasificar tantas categorías distintas ({len(y_train.unique())}). Selecciona Random Forest, Gradient Boosting, o reduce tus categorías.")

    if model_type in ['knn', 'knn_regressor']:
        if X_train.shape[0] < 5:
            raise ValueError(f"El algoritmo K-Nearest Neighbors requiere que el dataset de entrenamiento tenga al menos 5 ejemplos. Tienes solo {X_train.shape[0]} datos útiles para aprender.")
            
    if model_type in ['random_forest', 'random_forest_regressor', 'gradient_boosting', 'gradient_boosting_regressor']:
        if n_estimators_val < 1:
            raise ValueError("Estos algoritmos de 'ensamble' (Bosques/Boosting) requieren configurar al menos 1 estimador (n_estimators).")

    # Construir el Master Pipeline Automático
    model_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('model', base_model)
    ])

    # 🚀 Entrenar todo el sistema midiendo el tiempo
    import time
    start_time = time.time()
    try:
        model_pipeline.fit(X_train, y_train)
    except Exception as e:
        raise ValueError(f"Falla durante la compilación/entrenamiento. Tus datos posiblemente contienen formatos severamente rotos: {str(e)}")
    end_time = time.time()
    training_time_ms = int((end_time - start_time) * 1000)

    try:
        predictions = model_pipeline.predict(X_test)
    except Exception as e:
        raise ValueError(f"El modelo aprendió, pero falló al verificar (validación). Detalle técnico: {str(e)}")

    # 💾 Guardar el Pipeline Máster para uso futuro!
    if not os.path.exists('models'):
        os.makedirs('models')
    joblib.dump(model_pipeline, 'models/latest_model.joblib')

    # Distribución de Clases para gráfica de dona en frontend
    class_dist = y.value_counts().to_dict() if problem_type == 'classification' else None

    # Módulo XAI: Extraer la "Importancia de Variables" del pipeline entrenado de forma segura
    feature_importance_plot = None
    try:
        # get_feature_names_out requires scikit-learn 1.0+
        feature_names = preprocessor.get_feature_names_out()
        # Limpiar los prefijos molestos (e.g., 'num__', 'cat__')
        clean_names = [n.split('__')[-1] for n in feature_names]

        # El modelo final es el segundo paso del pipeline
        model_step = model_pipeline.named_steps['model']
        
        importances = None
        if hasattr(model_step, 'feature_importances_'):
            try:
                importances = model_step.feature_importances_
            except Exception as e:
                print(f"Warning: Model supports feature_importances_ but threw an error: {e}")
        elif hasattr(model_step, 'coef_'):
            try:
                importances = np.abs(model_step.coef_[0]) if problem_type == 'classification' else np.abs(model_step.coef_)
            except Exception as e:
                print(f"Warning: Model supports coef_ but threw an error: {e}")
            
        if importances is not None and len(importances) == len(clean_names):
            plt.figure(figsize=(6, 4))
            series = pd.Series(importances, index=clean_names).nlargest(10).sort_values()
            series.plot(kind='barh', color='#EC4899')
            plt.title('🔮 Variables Más Influyentes (XAI)')
            plt.xlabel('Nivel de Impacto en la IA')
            plt.tight_layout()
            img_fi = io.BytesIO()
            plt.savefig(img_fi, format='png')
            img_fi.seek(0)
            feature_importance_plot = base64.b64encode(img_fi.getvalue()).decode()
            plt.close()
    except Exception as e:
        print("XAI Feature Importance extraction skipped due to error:", e)

    # Evaluar métricas
    metrics = {}
    if problem_type == 'classification':
        metrics['Accuracy'] = round(accuracy_score(y_test, predictions), 4)
        metrics['Precision (Macro)'] = round(precision_score(y_test, predictions, average='macro', zero_division=0), 4)
        metrics['Recall (Macro)'] = round(recall_score(y_test, predictions, average='macro', zero_division=0), 4)
        metrics['F1-Score (Macro)'] = round(f1_score(y_test, predictions, average='macro', zero_division=0), 4)
    else:
        metrics['MAE'] = round(mean_absolute_error(y_test, predictions), 4)
        metrics['MSE'] = round(mean_squared_error(y_test, predictions), 4)
        metrics['R2 Score'] = round(r2_score(y_test, predictions), 4)

    # Graficar matriz / scatter original
    plt.figure(figsize=(6, 4))
    if problem_type == 'classification':
        from sklearn.metrics import confusion_matrix
        cm = confusion_matrix(y_test, predictions)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
        plt.title('Matriz de Confusión')
        plt.xlabel('Realidad predicha (Eje-X)')
        plt.ylabel('Realidad verdadera del dataset (Eje-Y)')
    else:
        plt.scatter(y_test, predictions, alpha=0.5, color="#4F46E5")
        plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--')
        plt.title('Real vs Predicción de la Inteligencia Artificial')
        plt.xlabel('Valor Real')
        plt.ylabel('Valor Predicho')

    plt.tight_layout()
    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)
    plot_url = base64.b64encode(img.getvalue()).decode()
    plt.close()

    # === Correlation Heatmap ===
    correlation_plot = None
    try:
        num_cols = X.select_dtypes(include=['int64', 'float64', 'int32', 'float32']).columns
        if len(num_cols) > 1:
            plt.figure(figsize=(6, 5))
            corr = X[num_cols].corr()
            sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f", square=True, linewidths=.5)
            plt.title('Mapa de Correlacion Numerica')
            plt.tight_layout()
            img_corr = io.BytesIO()
            plt.savefig(img_corr, format='png')
            img_corr.seek(0)
            correlation_plot = base64.b64encode(img_corr.getvalue()).decode()
            plt.close()
    except Exception as e:
        print("Correlation heatmap skipped:", e)

    # Construir feature_info descriptivo para el UX del Adivinador en Vivo
    feature_info = []
    for col in X.columns:
        if pd.api.types.is_numeric_dtype(X[col]):
            dtype_hint = "Número"
        else:
            dtype_hint = "Texto"
        ex_val = str(X[col].dropna().iloc[0]) if not X[col].dropna().empty else ""
        feature_info.append({"name": col, "type": dtype_hint, "example": ex_val})

    return {
        "problem_type": problem_type,
        "model_name": model_type,
        "target_column": target_column,
        "metrics": metrics,
        "plot_url": plot_url,
        "feature_importance_plot": feature_importance_plot,
        "correlation_plot": correlation_plot,
        "training_time_ms": training_time_ms,
        "class_dist": class_dist,
        "features_list": X.columns.tolist(),
        "feature_info": feature_info
    }

def process_and_train(df, problem_type, target_column, model_type, n_estimators_val=100, max_iter_val=2000):
    try:
        return _process_and_train_internal(df, problem_type, target_column, model_type, n_estimators_val, max_iter_val)
    except ValueError as ve:
        # Re-raise known clear constraints directly to frontend
        raise ve
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        raise ValueError(f"CRÍTICO: El motor falló estrepitosamente. Ocurrió un error inesperado al entrenar: {str(e)} \nDetalles de código interno:\n{tb}")
