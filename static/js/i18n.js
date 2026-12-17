const translations = {
    es: {
        skip_to_content: "Saltar al contenido principal",
        nav_brand: "Plataforma ML",
        nav_train: "Entrenar",
        nav_history: "Historial",
        lang_toggle: "ENG",
        loader_text: "Procesando...",

        chat_title: "Asistente ML",
        chat_greeting: "¡Hola! Soy tu asistente de Machine Learning. ¿En qué te ayudo?",
        chat_placeholder: "Escribe tu duda...",

        brand_title: "Plataforma de Machine Learning",
        brand_subtitle: "Entrena, valida y compara modelos predictivos subiendo tus datos en CSV.",
        view_history: "Ver Historial",
        step1_label: "1. Sube tu Dataset (CSV)",
        step1_help: "Formato CSV (máx. 16 MB, hasta 50,000 filas). Arrastra o selecciona un archivo.",
        preview_badge: "Vista previa (5 filas)",
        step2_label: "2. Tipo de Problema",
        step2_default: "Selecciona...",
        opt_classification: "Clasificación",
        opt_regression: "Regresión",
        step3_label: "3. Columna Objetivo",
        step3_default: "Automático (última)",
        step4_label: "4. Algoritmo",
        step4_default: "Selecciona tipo primero",
        adv_title: "Opciones avanzadas de validación e hiperparámetros",
        adv_test_size: "Proporción Test (0.1 - 0.4)",
        adv_cv_folds: "Pliegues K-Fold CV (2 - 10)",
        adv_n_est: "Estimadores (10 - 500)",
        adv_max_iter: "Iteraciones máx. (100 - 3000)",
        train_btn: "Entrenar Modelo",

        diag_title: "Diagnóstico de Dataset",
        diag_desc: "Analiza la calidad de tu CSV antes de entrenarlo: nulos, duplicados, columnas constantes y alta cardinalidad.",
        diag_file_label: "Archivo CSV a inspeccionar",
        diag_btn: "Diagnosticar Archivo",

        predict_title: "Predicción por Lotes (CSV)",
        predict_desc: "Sube un CSV con las mismas columnas de atributos para descargar las predicciones del modelo activo.",
        predict_file_label: "CSV para inferencia",
        predict_btn: "Descargar Predicciones",
        predict_empty_title: "Aún no hay un modelo activo en esta sesión.",
        predict_empty_desc: "Entrena primero un modelo arriba para habilitar la inferencia por lotes, la descarga de artefactos y el script en Python.",

        how_title: "¿Cómo funciona?",
        how_1: "<strong>1. Sube un CSV</strong> y revisa la vista previa instantánea.",
        how_2: "<strong>2. Selecciona</strong> clasificación o regresión.",
        how_3: "<strong>3. Elige</strong> Auto-Comparar o un algoritmo específico.",
        how_4: "<strong>4. Evalúa</strong> CV, overfitting y explicabilidad XAI.",
        how_5: "<strong>5. Predice</strong> en vivo, por lotes o descarga el modelo.",

        auto_class: "Auto-Comparar Modelos (Recomendado)",
        rf_class: "Random Forest Classifier",
        gb_class: "Gradient Boosting",
        lr_class: "Regresión Logística",
        svm_class: "Support Vector Machine (SVM)",
        knn_class: "K-Nearest Neighbors (KNN)",
        nn_class: "Red Neuronal (MLP)",
        nb_class: "Naive Bayes",

        auto_reg: "Auto-Comparar Modelos (Recomendado)",
        rf_reg: "Random Forest Regressor",
        gb_reg: "Gradient Boosting Regressor",
        lr_reg: "Regresión Lineal",
        svr_reg: "Support Vector Regressor (SVR)",
        knn_reg: "K-Nearest Neighbors Regressor",
        nn_reg: "Red Neuronal Regresiva (MLP)",
        dt_reg: "Decision Tree Regressor",

        res_title: "Entrenamiento Finalizado",
        res_badge_type: "Tipo:",
        res_badge_model: "Modelo:",
        res_badge_target: "Objetivo:",
        res_badge_time: "Tiempo:",
        status_healthy: "Saludable",
        status_overfitting: "Posible Sobreajuste",
        status_underfitting: "Posible Subajuste",
        res_download: "Descargar Modelo (.joblib)",
        res_script: "Descargar Script (.py)",
        res_back: "← Entrenar Otro Modelo",
        res_ai_title: "Análisis de la IA",
        res_prep_notes: "Ajustes automáticos de preprocesamiento:",
        res_leaderboard: "Comparativa de Modelos (Auto-Compare)",
        lb_model: "Algoritmo",
        lb_cv: "Score CV (Media ± Desv.)",
        lb_time: "Tiempo",
        lb_status: "Estado",
        lb_winner: "Ganador",
        lb_evaluated: "Evaluado",
        res_metrics: "Métricas de Rendimiento",
        res_dist: "Distribución de Clases",
        res_live_title: "Probar Predicción en Vivo",
        res_live_desc: "Introduce valores para obtener una predicción inmediata del modelo entrenado.",
        res_predict_btn: "Predecir Ahora",
        res_eval: "Evaluación Visual",
        res_unavailable: "No disponible",
        res_feat_imp: "Importancia de Variables",
        res_feat_desc: "¿Qué factores pesan más en la predicción?",
        res_xai_empty: "No se pudo calcular la importancia de variables para este conjunto de prueba.",
        res_corr: "Mapa de Correlación",
        res_corr_desc: "Relación entre las variables numéricas.",
        res_corr_empty: "No hay suficientes columnas numéricas para generar un mapa de correlación.",

        diag_page_title: "Diagnóstico del Dataset",
        diag_file_prefix: "Archivo:",
        diag_health: "Índice de Salud del Dataset",
        diag_health_desc: "Calculado en base a valores nulos, registros duplicados y columnas constantes.",
        diag_dims: "Filas y Columnas",
        diag_memory: "Memoria",
        diag_dups: "Duplicados",
        diag_details: "Detalles del Análisis",
        diag_col_types: "Tipos de columnas",
        diag_num: "Numéricas",
        diag_cat: "Categóricas",
        diag_missing: "Celdas vacías (nulos)",
        diag_no_missing: "Sin nulos",
        diag_missing_unit: "nulos",
        diag_const: "Columnas constantes (sin varianza)",
        diag_high_card: "Categóricas de alta cardinalidad (>20)",
        diag_id_cols: "Posibles columnas ID únicas",
        diag_missing_cols: "Columnas con valores nulos:",
        diag_clean_title: "Limpiar Dataset Automáticamente",
        diag_clean_desc: "Sube nuevamente el CSV para eliminar duplicados, imputar nulos (mediana/moda) y neutralizar fórmulas peligrosas antes de descargarlo.",
        diag_clean_label: "Archivo CSV a limpiar",
        diag_clean_btn: "Curar y Descargar CSV",
        diag_back: "← Volver al Inicio",

        hist_title: "Historial de Entrenamientos",
        hist_back: "← Volver al Inicio",
        hist_type: "Tipo",
        hist_algo: "Algoritmo",
        hist_target: "Objetivo",
        hist_score: "Score Test",
        hist_cv: "CV Score",
        hist_status: "Generalización",
        hist_date: "Fecha",
        hist_empty_title: "Aún no has entrenado ningún modelo.",
        hist_empty_desc: "Sube un CSV en la página principal para entrenar y comparar algoritmos automáticamente.",
        hist_empty_cta: "Ir a Entrenar"
    },
    en: {
        skip_to_content: "Skip to main content",
        nav_brand: "ML Platform",
        nav_train: "Train",
        nav_history: "History",
        lang_toggle: "ESP",
        loader_text: "Processing...",

        chat_title: "ML Assistant",
        chat_greeting: "Hello! I'm your Machine Learning assistant. How can I help?",
        chat_placeholder: "Type your question...",

        brand_title: "Machine Learning Platform",
        brand_subtitle: "Train, validate, and compare predictive models by uploading your CSV data.",
        view_history: "View History",
        step1_label: "1. Upload your Dataset (CSV)",
        step1_help: "CSV format (max 16 MB, up to 50,000 rows). Drag and drop or select a file.",
        preview_badge: "Preview (5 rows)",
        step2_label: "2. Problem Type",
        step2_default: "Select...",
        opt_classification: "Classification",
        opt_regression: "Regression",
        step3_label: "3. Target Column",
        step3_default: "Automatic (last)",
        step4_label: "4. Algorithm",
        step4_default: "Select type first",
        adv_title: "Advanced validation & hyperparameter options",
        adv_test_size: "Test Split (0.1 - 0.4)",
        adv_cv_folds: "K-Fold CV Splits (2 - 10)",
        adv_n_est: "Estimators (10 - 500)",
        adv_max_iter: "Max Iterations (100 - 3000)",
        train_btn: "Train Model",

        diag_title: "Dataset Diagnostics",
        diag_desc: "Inspect your CSV quality before training: missing values, duplicates, constant columns, and high cardinality.",
        diag_file_label: "CSV file to inspect",
        diag_btn: "Diagnose File",

        predict_title: "Batch Prediction (CSV)",
        predict_desc: "Upload a CSV with matching feature columns to download predictions from the active model.",
        predict_file_label: "CSV for inference",
        predict_btn: "Download Predictions",
        predict_empty_title: "No active model in this session yet.",
        predict_empty_desc: "Train a model above first to enable batch inference, model download, and the Python starter script.",

        how_title: "How does it work?",
        how_1: "<strong>1. Upload a CSV</strong> and inspect the instant preview.",
        how_2: "<strong>2. Select</strong> classification or regression.",
        how_3: "<strong>3. Choose</strong> Auto-Compare or a single algorithm.",
        how_4: "<strong>4. Evaluate</strong> CV scores, overfitting, and XAI.",
        how_5: "<strong>5. Predict</strong> live, in batch, or export the model.",

        auto_class: "Auto-Compare Models (Recommended)",
        rf_class: "Random Forest Classifier",
        gb_class: "Gradient Boosting",
        lr_class: "Logistic Regression",
        svm_class: "Support Vector Machine (SVM)",
        knn_class: "K-Nearest Neighbors (KNN)",
        nn_class: "Neural Network (MLP)",
        nb_class: "Naive Bayes",

        auto_reg: "Auto-Compare Models (Recommended)",
        rf_reg: "Random Forest Regressor",
        gb_reg: "Gradient Boosting Regressor",
        lr_reg: "Linear Regression",
        svr_reg: "Support Vector Regressor (SVR)",
        knn_reg: "K-Nearest Neighbors Regressor",
        nn_reg: "Regression Neural Network (MLP)",
        dt_reg: "Decision Tree Regressor",

        res_title: "Training Finished",
        res_badge_type: "Type:",
        res_badge_model: "Model:",
        res_badge_target: "Target:",
        res_badge_time: "Time:",
        status_healthy: "Healthy",
        status_overfitting: "Possible Overfitting",
        status_underfitting: "Possible Underfitting",
        res_download: "Download Model (.joblib)",
        res_script: "Download Script (.py)",
        res_back: "← Train Another Model",
        res_ai_title: "AI Analysis",
        res_prep_notes: "Automatic preprocessing adjustments:",
        res_leaderboard: "Model Comparison (Auto-Compare)",
        lb_model: "Algorithm",
        lb_cv: "CV Score (Mean ± Std)",
        lb_time: "Time",
        lb_status: "Status",
        lb_winner: "Winner",
        lb_evaluated: "Evaluated",
        res_metrics: "Performance Metrics",
        res_dist: "Class Distribution",
        res_live_title: "Test Live Prediction",
        res_live_desc: "Enter feature values to get an instant prediction from the trained model.",
        res_predict_btn: "Predict Now",
        res_eval: "Visual Evaluation",
        res_unavailable: "Unavailable",
        res_feat_imp: "Feature Importance",
        res_feat_desc: "Which features carry the highest weight?",
        res_xai_empty: "Feature importance could not be computed for this test split.",
        res_corr: "Correlation Map",
        res_corr_desc: "Linear relationship across numerical features.",
        res_corr_empty: "Not enough numerical columns to compute a correlation heatmap.",

        diag_page_title: "Dataset Diagnostics",
        diag_file_prefix: "File:",
        diag_health: "Dataset Health Index",
        diag_health_desc: "Calculated from missing values, duplicate rows, and constant columns.",
        diag_dims: "Rows & Columns",
        diag_memory: "Memory",
        diag_dups: "Duplicates",
        diag_details: "Analysis Details",
        diag_col_types: "Column types",
        diag_num: "Numerical",
        diag_cat: "Categorical",
        diag_missing: "Missing cells",
        diag_no_missing: "No nulls",
        diag_missing_unit: "nulls",
        diag_const: "Constant columns (zero variance)",
        diag_high_card: "High-cardinality categoricals (>20)",
        diag_id_cols: "Likely unique ID columns",
        diag_missing_cols: "Columns with missing values:",
        diag_clean_title: "Clean Dataset Automatically",
        diag_clean_desc: "Re-upload the CSV to drop duplicates, impute nulls (median/mode), and neutralize formula payloads before downloading.",
        diag_clean_label: "CSV file to clean",
        diag_clean_btn: "Clean & Download CSV",
        diag_back: "← Back to Home",

        hist_title: "Training History",
        hist_back: "← Back to Home",
        hist_type: "Type",
        hist_algo: "Algorithm",
        hist_target: "Target",
        hist_score: "Test Score",
        hist_cv: "CV Score",
        hist_status: "Generalization",
        hist_date: "Date",
        hist_empty_title: "You haven't trained any model yet.",
        hist_empty_desc: "Upload a CSV on the home page to train and compare algorithms automatically.",
        hist_empty_cta: "Go to Training"
    }
};

window.currentLang = localStorage.getItem("ml_lang") === "en" ? "en" : "es";

function updateUI() {
    const lang = window.currentLang;
    document.documentElement.lang = lang;

    document.querySelectorAll("[data-i18n]").forEach((el) => {
        const key = el.getAttribute("data-i18n");
        const val = translations[lang]?.[key];
        if (!val) return;
        if (el.tagName === "INPUT" && (el.type === "text" || el.type === "number")) {
            el.placeholder = val;
        } else if (el.hasAttribute("data-i18n-html")) {
            el.innerHTML = val;
        } else {
            el.textContent = val;
        }
    });

    if (typeof window.updateModels === "function" && document.getElementById("problemType")) {
        window.updateModels();
    }
}

function toggleLanguage() {
    window.currentLang = window.currentLang === "es" ? "en" : "es";
    localStorage.setItem("ml_lang", window.currentLang);
    updateUI();
}

document.addEventListener("DOMContentLoaded", () => {
    const langBtn = document.getElementById("lang-toggle");
    if (langBtn) {
        langBtn.addEventListener("click", toggleLanguage);
    }
    updateUI();
});
