const translations = {
    es: {
        // base.html
        "nexus_ai_badge": "Nexus AI",
        "chat_bot_greeting": "¡Hola! Soy Nexus AI 🤖. Estoy aquí para resolver tus dudas de Machine Learning o ayudarte a entrenar tu modelo. ¿En qué te ayudo?",
        "chat_placeholder": "Escribe tu duda...",
        "lang_toggle_btn": "ENG",

        // index.html
        "brand_title": "Nexus ML Pro",
        "brand_subtitle_html": "Entrena modelos de Inteligencia Artificial en segundos <br><a href='/historial' style='color: var(--primary); text-decoration: none; font-weight: 600; display: inline-block; margin-top: 10px;' data-i18n='view_history_link'>🏆 Ver Historial de Ejecuciones</a>",
        "view_history_link": "🏆 Ver Historial de Ejecuciones",
        "dataset_label": "📊 Dataset (Archivo CSV)",
        "dataset_help": "Asegúrate de que contenga columnas de atributos además de la respuesta. El texto se convierte a categorías automáticamente.",
        "problem_type_label": "🎯 Tipo de Problema",
        "select_prediction_default": "Selecciona predicción...",
        "class_option": "Clasificación (Categorías)",
        "reg_option": "Regresión (Números)",
        "target_col_label": "📌 Columna Objetivo (Y)",
        "target_col_default": "Automático (última columna)",
        "target_col_help": "¿Qué predecirá la IA?",
        "math_algo_label": "🧠 Algoritmo Matemático",
        "math_algo_default": "Primero selecciona un tipo arriba",
        "advanced_config_summary": "⚙️ Configuración Avanzada de IA (Opcional)",
        "n_estimators_label": "🌳 Número de Árboles (Sólo Random Forest)",
        "max_iter_label": "🔄 Iteraciones (Sólo Regresión Logística)",
        "start_training_btn": "✨ Iniciar Entrenamiento Profundo",
        "checkup_title": "🩺 Check-Up de Dataset",
        "checkup_desc": "Audita la calidad y sanidad de tu CSV antes de entrenarlo (AutoEDA).",
        "upload_csv_scan_label": "📂 Subir CSV para Profiling",
        "diagnose_btn": "🔍 Diagnosticar Mi Archivo",
        "predict_title": "🔮 Predecir lo Desconocido",
        "predict_desc": "Sube un CSV sin respuestas y deja que el último modelo de la IA las llene.",
        "upload_csv_predict_label": "📂 Subir CSV de Examen",
        "predict_help": "Debe contener las mismas columnas que el dataset original, sin la columna objetivo.",
        "download_answers_btn": "⚡ Descargar Excel con Respuestas",
        
        // models JS
        "rf_class": "🏆 Random Forest Classifier (Recomendado)",
        "gb_class": "🔥 Gradient Boosting (Máxima Precisión)",
        "lr_class": "📉 Regresión Logística (Básico)",
        "svm_class": "🛡️ Support Vector Machine (SVM)",
        "knn_class": "📍 K-Nearest Neighbors (KNN)",
        "nn_class": "🧠 Red Neuronal (Deep Learning)",
        "nb_class": "📊 Naive Bayes (Ideal para Texto/Spam)",
        "rf_reg": "🏆 Random Forest Regressor (Recomendado)",
        "gb_reg": "🔥 Gradient Boosting Regressor",
        "lr_reg": "📈 Regresión Lineal (Básico)",
        "svr_reg": "🛡️ Support Vector Regressor (SVR)",
        "knn_reg": "📍 K-Nearest Neighbors Regressor",
        "nn_reg": "🧠 Red Neuronal Regresiva",
        "dt_reg": "🌳 Decision Tree Regressor",

        // diagnostic.html
        "diag_title": "🩺 Escáner Médico de Datos",
        "diag_index_title": "Índice Automático de Salud (Data Health)",
        "diag_index_desc": "Calculado en base a la densidad de valores nulos y registros clonados en tu dataset.",
        "diag_rows_cols": "Filas y Columnas",
        "diag_memory": "Peso en Memoria Ram",
        "diag_clones": "Clones Detectados",
        "diag_details_title": "🕵️ Detalles Analíticos Profundos",
        "diag_comp": "Composición Analítica (Data Types)",
        "diag_empty_cells": "Total de Celdas Vacías (Nulos Generales)",
        "diag_verdict": "💡 Veredicto Médico de Nexus AI:",
        "diag_back_btn": "← Proceder al Entrenamiento IA",

        "desc_logistic_regression": "💡 Categorización Básica. Ideal para separar datos en grupos claros (Ej. Aprobado/Reprobado). Simple y estadísticamente veloz.",
        "desc_random_forest": "🌲 Poderoso y versátil. Usa múltiples 'árboles de decisión' votando juntos. Excelente previniendo sobreajustes.",
        "desc_gradient_boosting": "⚡ Secuencial y letal. Perfecciona sus errores paso a paso. Usar si buscas ganar con máxima precisión.",
        "desc_svm": "🎯 Traza fronteras geométricas complejas. Excelente trazando márgenes si tus datos tienen cientos de columnas.",
        "desc_knn": "🏘️ Dime con quién andas y te diré quién eres. Agrupa buscando datos 'vecinos' similares. Lento pero eficaz.",
        "desc_neural_network": "🧠 Simulador cerebral profundo. Hallan patrones ocultos, pero operan como 'Caja Negra'. Necesita buenos datos.",
        "desc_naive_bayes": "📊 Basado en pura probabilidad. Excelente para análisis de textos o donde las columnas no dependen entre sí (Ej. Spam).",
        
        "desc_linear_regression": "📈 Tendencias Básicas. Excelente para predecir precios, cantidades de ventas o magnitudes en forma de línea recta.",
        "desc_decision_tree": "🌲 Un solo árbol de reglas. Fácil de entender con los ojos, memoriza rápido pero no generaliza tan bien a futuro.",
        "desc_random_forest_regressor": "🌲 Ensamble Poderoso. Promedia muchos árboles de decisión para calcular cifras exactas (como Salarios o Temperaturas).",
        "desc_gradient_boosting_regressor": "⚡ Extrema Precisión Analítica. Corrige números exactos secuencialmente para el menor margen de error posible.",
        "desc_svm_regressor": "🎯 Efectivo trazando un 'tubo matemático' para predecir variaciones. Bueno en espacios dimensionales complejos.",
        "desc_knn_regressor": "🏘️ Predice un número simplemente calculando el promedio de sus vecinos más cercanos o parecidos.",
        "desc_neural_network_regressor": "🧠 Aprendizaje profundo. Extrae relaciones no-lineales complejas para predecir cifras, ideal con grandes volúmenes de datos.",

        // results.html
        "res_title": "🏁 Entrenamiento Finalizado",
        "res_type_title": "Tipo:",
        "res_model_title": "Modelo:",
        "res_target_title": "Columna Objetivo:",
        "res_time_title": "Tiempo de Entrenamiento:",
        "res_ai_analysis": "🤖 Análisis Automático de la IA",
        "res_perf_metrics": "Métricas de Rendimiento",
        "res_orig_dist": "Distribución Original de Respuestas",
        "res_live_infer_title": "⚡ Adivinador en Vivo (Inferencia)",
        "res_live_infer_desc": "Prueba tu modelo ahora mismo. Escribe datos arbitrarios en los campos para que la IA prediga una respuesta al instante.",
        "res_predict_btn": "🧠 Predecir Ahora",
        "res_vis_eval": "Evaluación Visual",
        "res_feat_imp": "Importancia de Variables (XAI)",
        "res_feat_imp_desc": "¿Qué pensó más en la decisión del modelo?",
        "res_corr_title": "Mapa de Correlación",
        "res_corr_desc": "¿Qué tan conectadas están tus variables numéricas?",
        "res_download_btn": "💾 Descargar Modelo (.joblib)",
        "res_back_btn": "← Volver y Entrenar Otro",

        // history.html
        "hist_title": "🏆 Ranking de Modelos Entrenados",
        "hist_th_type": "Tipo",
        "hist_th_algo": "Algoritmo",
        "hist_th_target": "Objetivo (Target)",
        "hist_th_score": "Score principal",
        "hist_th_date": "Fecha",
        "hist_empty": "Aún no has entrenado ningún modelo.",
        "hist_back_btn": "← Volver al Inicio"
    },
    en: {
        // base.html
        "nexus_ai_badge": "Nexus AI",
        "chat_bot_greeting": "Hello! I'm Nexus AI 🤖. I'm here to solve your Machine Learning questions or help you train your model. How can I help?",
        "chat_placeholder": "Type your question...",
        "lang_toggle_btn": "ESP",

        // index.html
        "brand_title": "Nexus ML Pro",
        "brand_subtitle_html": "Train Artificial Intelligence models in seconds <br><a href='/historial' style='color: var(--primary); text-decoration: none; font-weight: 600; display: inline-block; margin-top: 10px;' data-i18n='view_history_link'>🏆 View Execution History</a>",
        "view_history_link": "🏆 View Execution History",
        "dataset_label": "📊 Dataset (CSV File)",
        "dataset_help": "Make sure it contains feature columns in addition to the answer. Text is automatically converted to categories.",
        "problem_type_label": "🎯 Problem Type",
        "select_prediction_default": "Select prediction...",
        "class_option": "Classification (Categories)",
        "reg_option": "Regression (Numbers)",
        "target_col_label": "📌 Target Column (Y)",
        "target_col_default": "Automatic (last column)",
        "target_col_help": "What will the AI predict?",
        "math_algo_label": "🧠 Mathematical Algorithm",
        "math_algo_default": "First select a type above",
        "advanced_config_summary": "⚙️ Advanced AI Configuration (Optional)",
        "n_estimators_label": "🌳 Number of Trees (Random Forest Only)",
        "max_iter_label": "🔄 Iterations (Logistic Regression Only)",
        "start_training_btn": "✨ Start Deep Training",
        "checkup_title": "🩺 Dataset Check-Up",
        "checkup_desc": "Audit the quality and health of your CSV before training (AutoEDA).",
        "upload_csv_scan_label": "📂 Upload CSV for Profiling",
        "diagnose_btn": "🔍 Diagnose My File",
        "predict_title": "🔮 Predict the Unknown",
        "predict_desc": "Upload a CSV without answers and let the AI's last model fill them in.",
        "upload_csv_predict_label": "📂 Upload Exam CSV",
        "predict_help": "Must contain the same columns as the original dataset, without the target column.",
        "download_answers_btn": "⚡ Download Excel with Answers",
        
        // models JS
        "rf_class": "🏆 Random Forest Classifier (Recommended)",
        "gb_class": "🔥 Gradient Boosting (Max Precision)",
        "lr_class": "📉 Logistic Regression (Basic)",
        "svm_class": "🛡️ Support Vector Machine (SVM)",
        "knn_class": "📍 K-Nearest Neighbors (KNN)",
        "nn_class": "🧠 Neural Network (Deep Learning)",
        "nb_class": "📊 Naive Bayes (Ideal for Text/Spam)",
        "rf_reg": "🏆 Random Forest Regressor (Recommended)",
        "gb_reg": "🔥 Gradient Boosting Regressor",
        "lr_reg": "📈 Linear Regression (Basic)",
        "svr_reg": "🛡️ Support Vector Regressor (SVR)",
        "knn_reg": "📍 K-Nearest Neighbors Regressor",
        "nn_reg": "🧠 Regression Neural Network",
        "dt_reg": "🌳 Decision Tree Regressor",

        // diagnostic.html
        "diag_title": "🩺 Data Medical Scanner",
        "diag_index_title": "Automatic Health Index (Data Health)",
        "diag_index_desc": "Calculated based on the density of null values and cloned records in your dataset.",
        "diag_rows_cols": "Rows and Columns",
        "diag_memory": "RAM Memory Weight",
        "diag_clones": "Clones Detected",
        "diag_details_title": "🕵️ Deep Analytical Details",
        "diag_comp": "Analytical Composition (Data Types)",
        "diag_empty_cells": "Total Empty Cells (General Nulls)",
        "diag_verdict": "💡 Nexus AI Medical Verdict:",
        "diag_back_btn": "← Proceed to AI Training",

        "desc_logistic_regression": "💡 Basic Categorization. Ideal for separating data into clear groups (e.g. Pass/Fail). Simple and fast.",
        "desc_random_forest": "🌲 Powerful and versatile. Uses multiple voting 'decision trees'. Excellent for preventing overfitting.",
        "desc_gradient_boosting": "⚡ Sequential and deadly. Perfects its errors step-by-step. Use it for maximum predictive precision.",
        "desc_svm": "🎯 Draws complex geometric boundaries. Excellent for tracing margins if you have thousands of columns.",
        "desc_knn": "🏘️ Tell me who you associate with, and I will tell you who you are. Groups based on 'neighboring' data.",
        "desc_neural_network": "🧠 Deep cerebral simulator. Finds hidden patterns but operates as a 'Black Box'. Requires good data.",
        "desc_naive_bayes": "📊 Pure probability. Excellent for text analysis or independent column distributions (e.g. Spam detection).",
        
        "desc_linear_regression": "📈 Straight trends. Excellent for predicting flat prices, sales volumes, or literal straight lines.",
        "desc_decision_tree": "🌲 A single tree of rules. Easily visualizable, but tends to memorize the data rather than generalizing.",
        "desc_random_forest_regressor": "🌲 Powerful Ensemble. Averages many decision trees to calculate exact figures (like Salaries or Temps).",
        "desc_gradient_boosting_regressor": "⚡ Extreme Analytics. Sequentially corrects numerical errors for the lowest possible margin of error.",
        "desc_svm_regressor": "🎯 Effective mathematically carving a prediction 'tube' around complex dimensional spaces.",
        "desc_knn_regressor": "🏘️ Predicts an exact number logically by averaging its closest known similar 'neighbors'.",
        "desc_neural_network_regressor": "🧠 Deep Learning. Extracts hidden non-linear relationships to predict digits based on huge volumes of big-data.",

        // results.html
        "res_title": "🏁 Training Finished",
        "res_type_title": "Type:",
        "res_model_title": "Model:",
        "res_target_title": "Target Column:",
        "res_time_title": "Training Time:",
        "res_ai_analysis": "🤖 Automatic AI Analysis",
        "res_perf_metrics": "Performance Metrics",
        "res_orig_dist": "Original Response Distribution",
        "res_live_infer_title": "⚡ Live Guesser (Inference)",
        "res_live_infer_desc": "Test your model right now. Enter arbitrary data in the fields for the AI to instantly predict an answer.",
        "res_predict_btn": "🧠 Predict Now",
        "res_vis_eval": "Visual Evaluation",
        "res_feat_imp": "Variable Importance (XAI)",
        "res_feat_imp_desc": "What mattered most in the model's decision?",
        "res_corr_title": "Correlation Map",
        "res_corr_desc": "How connected are your numerical variables?",
        "res_download_btn": "💾 Download Model (.joblib)",
        "res_back_btn": "← Go Back and Train Another",

        // history.html
        "hist_title": "🏆 Trained Models Ranking",
        "hist_th_type": "Type",
        "hist_th_algo": "Algorithm",
        "hist_th_target": "Target",
        "hist_th_score": "Main Score",
        "hist_th_date": "Date",
        "hist_empty": "You haven't trained any models yet.",
        "hist_back_btn": "← Back to Home"
    }
};

let currentLang = localStorage.getItem('nexus_lang') || 'es';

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

    // Handle title components mixed with span styling (e.g. diag_title with stats that are not translated)
    document.querySelectorAll('[data-i18n-prefix]').forEach(el => {
        const key = el.getAttribute('data-i18n-prefix');
        if(translations[currentLang][key]) {
            const originalChildren = Array.from(el.children);
            el.innerHTML = translations[currentLang][key] + ' ';
            originalChildren.forEach(child => el.appendChild(child));
        }
    });
    
    if (typeof updateModels === 'function' && document.getElementById('problemType')) {
        updateModels(); 
    }
}

function toggleLanguage() {
    currentLang = currentLang === 'es' ? 'en' : 'es';
    localStorage.setItem('nexus_lang', currentLang);
    updateUI();
}

document.addEventListener('DOMContentLoaded', () => {
    updateUI();
});
