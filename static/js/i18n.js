const translations = {
    es: {
        "brand_title": "Mini Plataforma de Machine Learning",
        "brand_subtitle": "Entrena modelos de predicción subiendo tus datos en CSV.",
        "view_history": "Ver Historial",
        "step1_label": "1. Sube tu Dataset (CSV)",
        "step1_help": "El archivo debe tener columnas de atributos y una columna de respuesta.",
        "step2_label": "2. Tipo de Problema",
        "step2_default": "Selecciona...",
        "opt_classification": "Clasificación",
        "opt_regression": "Regresión",
        "step3_label": "3. Columna Objetivo",
        "step3_default": "Automático (última)",
        "step4_label": "4. Algoritmo",
        "step4_default": "Selecciona tipo primero",
        "train_btn": "Entrenar Modelo",
        "diag_title": "Diagnóstico de Dataset",
        "diag_desc": "Analiza la calidad de tu CSV antes de entrenarlo. Detecta valores nulos, duplicados y más.",
        "diag_btn": "Diagnosticar Archivo",
        "predict_title": "Predecir con Modelo",
        "predict_desc": "Sube un CSV sin la columna de respuesta y el último modelo entrenado generará las predicciones.",
        "predict_btn": "Descargar Predicciones",
        "how_title": "¿Cómo funciona?",
        "how_1": "<strong>Sube un CSV</strong> con tus datos de entrenamiento.",
        "how_2": "<strong>Selecciona</strong> si es clasificación o regresión.",
        "how_3": "<strong>Elige el algoritmo</strong> que deseas usar.",
        "how_4": "<strong>Entrena</strong> y el sistema evaluará el modelo.",
        "how_5": "<strong>Descarga</strong> el modelo o genera predicciones.",
        "lang_toggle": "ENG",
        "chat_greeting": "¡Hola! Soy tu asistente de Machine Learning. ¿En qué te ayudo?",
        "chat_placeholder": "Escribe tu duda...",
        "loader_text": "Procesando...",

        "rf_class": "Random Forest Classifier (Recomendado)",
        "gb_class": "Gradient Boosting",
        "lr_class": "Regresión Logística",
        "svm_class": "Support Vector Machine (SVM)",
        "knn_class": "K-Nearest Neighbors (KNN)",
        "nn_class": "Red Neuronal (MLP)",
        "nb_class": "Naive Bayes",
        "rf_reg": "Random Forest Regressor (Recomendado)",
        "gb_reg": "Gradient Boosting Regressor",
        "lr_reg": "Regresión Lineal",
        "svr_reg": "Support Vector Regressor (SVR)",
        "knn_reg": "K-Nearest Neighbors Regressor",
        "nn_reg": "Red Neuronal Regresiva",
        "dt_reg": "Decision Tree Regressor",

        "res_title": "Entrenamiento Finalizado",
        "res_ai_title": "Análisis de la IA",
        "res_metrics": "Métricas de Rendimiento",
        "res_dist": "Distribución Original",
        "res_live_title": "Probar Predicción en Vivo",
        "res_live_desc": "Introduce valores para obtener una predicción del modelo entrenado.",
        "res_predict_btn": "Predecir Ahora",
        "res_eval": "Evaluación Visual",
        "res_feat_imp": "Importancia de Variables",
        "res_feat_desc": "¿Qué factores pesan más en la predicción?",
        "res_corr": "Mapa de Correlación",
        "res_corr_desc": "Relación entre las variables numéricas.",
        "res_download": "Descargar Modelo (.joblib)",
        "res_script": "Generar Script Python",
        "res_back": "← Entrenar Otro Modelo",

        "hist_title": "Historial de Entrenamientos",
        "hist_back": "← Volver al Inicio",

        "diag_page_title": "Diagnóstico del Dataset",
        "diag_health": "Índice de Salud del Dataset",
        "diag_health_desc": "Se calcula en base a los valores nulos y registros duplicados.",
        "diag_back": "← Volver al Inicio"
    },
    en: {
        "brand_title": "Mini Machine Learning Platform",
        "brand_subtitle": "Train prediction models by uploading your CSV data.",
        "view_history": "View History",
        "step1_label": "1. Upload your Dataset (CSV)",
        "step1_help": "The file must have attribute columns and a response column.",
        "step2_label": "2. Problem Type",
        "step2_default": "Select...",
        "opt_classification": "Classification",
        "opt_regression": "Regression",
        "step3_label": "3. Target Column",
        "step3_default": "Automatic (last)",
        "step4_label": "4. Algorithm",
        "step4_default": "Select type first",
        "train_btn": "Train Model",
        "diag_title": "Dataset Diagnostics",
        "diag_desc": "Analyze the quality of your CSV before training. Detects null values, duplicates and more.",
        "diag_btn": "Diagnose File",
        "predict_title": "Predict with Model",
        "predict_desc": "Upload a CSV without the response column and the last trained model will generate predictions.",
        "predict_btn": "Download Predictions",
        "how_title": "How does it work?",
        "how_1": "<strong>Upload a CSV</strong> with your training data.",
        "how_2": "<strong>Select</strong> classification or regression.",
        "how_3": "<strong>Choose the algorithm</strong> you want to use.",
        "how_4": "<strong>Train</strong> and the system will evaluate the model.",
        "how_5": "<strong>Download</strong> the model or generate predictions.",
        "lang_toggle": "ESP",
        "chat_greeting": "Hello! I'm your Machine Learning assistant. How can I help?",
        "chat_placeholder": "Type your question...",
        "loader_text": "Processing...",

        "rf_class": "Random Forest Classifier (Recommended)",
        "gb_class": "Gradient Boosting",
        "lr_class": "Logistic Regression",
        "svm_class": "Support Vector Machine (SVM)",
        "knn_class": "K-Nearest Neighbors (KNN)",
        "nn_class": "Neural Network (MLP)",
        "nb_class": "Naive Bayes",
        "rf_reg": "Random Forest Regressor (Recommended)",
        "gb_reg": "Gradient Boosting Regressor",
        "lr_reg": "Linear Regression",
        "svr_reg": "Support Vector Regressor (SVR)",
        "knn_reg": "K-Nearest Neighbors Regressor",
        "nn_reg": "Regression Neural Network",
        "dt_reg": "Decision Tree Regressor",

        "res_title": "Training Finished",
        "res_ai_title": "AI Analysis",
        "res_metrics": "Performance Metrics",
        "res_dist": "Original Distribution",
        "res_live_title": "Test Live Prediction",
        "res_live_desc": "Enter values to get a prediction from the trained model.",
        "res_predict_btn": "Predict Now",
        "res_eval": "Visual Evaluation",
        "res_feat_imp": "Variable Importance",
        "res_feat_desc": "What factors matter most in the prediction?",
        "res_corr": "Correlation Map",
        "res_corr_desc": "Relationship between numerical variables.",
        "res_download": "Download Model (.joblib)",
        "res_script": "Generate Python Script",
        "res_back": "← Train Another Model",

        "hist_title": "Training History",
        "hist_back": "← Back to Home",

        "diag_page_title": "Dataset Diagnostics",
        "diag_health": "Dataset Health Index",
        "diag_health_desc": "Calculated based on null values and duplicated records.",
        "diag_back": "← Back to Home"
    }
};

let currentLang = localStorage.getItem('ml_lang') || 'es';

function updateUI() {
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (translations[currentLang][key]) {
            if (el.tagName === 'INPUT' && (el.type === 'text' || el.type === 'number')) {
                el.placeholder = translations[currentLang][key];
            } else if (el.hasAttribute('data-i18n-html')) {
                el.innerHTML = translations[currentLang][key];
            } else {
                el.textContent = translations[currentLang][key];
            }
        }
    });

    if (typeof updateModels === 'function' && document.getElementById('problemType')) {
        updateModels();
    }
}

function toggleLanguage() {
    currentLang = currentLang === 'es' ? 'en' : 'es';
    localStorage.setItem('ml_lang', currentLang);
    updateUI();
}

document.addEventListener('DOMContentLoaded', () => {
    updateUI();
});
