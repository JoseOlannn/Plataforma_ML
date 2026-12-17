# 🧠 Mini Plataforma de Machine Learning

> Plataforma web interactiva para entrenar, evaluar y usar modelos de Machine Learning sin escribir código.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.0+-000000?logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.0+-F7931E?logo=scikit-learn&logoColor=white)
![Gemini AI](https://img.shields.io/badge/Gemini_AI-Integrado-4285F4?logo=google&logoColor=white)

---

## 📋 Descripción

**Mini Plataforma de ML** es una aplicación web construida con Flask que permite a cualquier usuario (sin necesidad de saber programar) entrenar modelos de Machine Learning simplemente subiendo un archivo CSV. El sistema se encarga automáticamente del preprocesamiento de datos, entrenamiento del modelo, evaluación de métricas y visualización de resultados.

---

## ✨ Características Principales

| Característica                     | Descripción                                                                                  |
| ---------------------------------- | -------------------------------------------------------------------------------------------- |
| 🎯 **Entrenamiento No-Code**       | Sube un CSV, selecciona el tipo de problema y el algoritmo, y entrena tu modelo con un clic. |
| 📊 **Visualizaciones Automáticas** | Matriz de confusión, scatter plots, mapas de correlación e importancia de variables (XAI).   |
| 🤖 **Resumen con IA (Gemini)**     | Genera un análisis inteligente de las métricas del modelo usando Google Gemini.              |
| 💬 **Chatbot Integrado**           | Asistente de IA para resolver dudas sobre Machine Learning en tiempo real.                   |
| 🩺 **Diagnóstico de Dataset**      | Analiza la calidad de tus datos: detecta nulos, duplicados y genera un puntaje de salud.     |
| 📜 **Historial de Entrenamientos** | Registro persistente (SQLite) de todos los modelos entrenados con sus métricas.              |
| 🌐 **Interfaz Bilingüe**           | Soporte para Español e Inglés con un toggle de idioma integrado.                             |

---

## 🛠️ Tecnologías Utilizadas

- **Backend:** Python 3.10+, Flask
- **Machine Learning:** scikit-learn (pipelines automáticos con preprocesamiento)
- **Visualización:** Matplotlib, Seaborn
- **IA Generativa:** Google Gemini API (`google-genai`, `gemini-2.5-flash`)
- **Base de Datos:** SQLite (historial de entrenamientos)
- **Frontend:** HTML5, CSS3, JavaScript (DOMPurify, WCAG 2.1 AA), Bootstrap 5
- **Otros:** pandas, joblib, python-dotenv, pytest

---

## 🧮 Algoritmos Soportados

### Clasificación

| Algoritmo                    | Identificador         |
| ---------------------------- | --------------------- |
| Random Forest                | `random_forest`       |
| Gradient Boosting            | `gradient_boosting`   |
| Regresión Logística          | `logistic_regression` |
| SVM (Support Vector Machine) | `svm`                 |
| K-Nearest Neighbors (KNN)    | `knn`                 |
| Red Neuronal (MLP)           | `neural_network`      |
| Naive Bayes                  | `naive_bayes`         |

### Regresión

| Algoritmo                      | Identificador                 |
| ------------------------------ | ----------------------------- |
| Random Forest Regressor        | `random_forest_regressor`     |
| Gradient Boosting Regressor    | `gradient_boosting_regressor` |
| Regresión Lineal               | `linear_regression`           |
| SVR (Support Vector Regressor) | `svm_regressor`               |
| KNN Regressor                  | `knn_regressor`               |
| Red Neuronal Regressor (MLP)   | `neural_network_regressor`    |
| Árbol de Decisión              | `decision_tree`               |

---

## 📊 Métricas de Evaluación

### Clasificación

- **Accuracy** — Porcentaje de predicciones correctas
- **Precision (Macro)** — Exactitud de las predicciones positivas
- **Recall (Macro)** — Capacidad de encontrar todos los positivos
- **F1-Score (Macro)** — Balance entre Precision y Recall

### Regresión

- **MAE** (Mean Absolute Error) — Error absoluto promedio
- **MSE** (Mean Squared Error) — Error cuadrático medio
- **R² Score** — Qué tan bien el modelo explica la variabilidad de los datos

---

## 📁 Estructura del Proyecto

```
Plataforma_ML/
├── app.py                 # Servidor Flask principal (rutas, CSRF y cabeceras)
├── security.py            # Controles CSRF, CSP, validación CSV y saneamiento
├── model_store.py         # Persistencia aislada por sesión con firma SHA-256
├── ml_engine.py           # Motor ML (CV, Auto-Comparar, overfitting, XAI universal)
├── chatbot.py             # Integración con Google Gemini (google-genai)
├── requirements.txt       # Dependencias del proyecto
├── .env.example           # Plantilla de variables de entorno (sin secretos)
├── .gitignore             # Archivos excluidos de Git
│
├── templates/             # Plantillas HTML (Jinja2, WCAG 2.1 AA)
│   ├── base.html          # Layout base (navbar, loader, chatbot accesible)
│   ├── index.html         # Entrenamiento, vista previa CSV y predicción por lotes
│   ├── results.html       # Leaderboard, métricas CV, predictor en vivo y gráficas
│   ├── diagnostic.html    # Diagnóstico de dataset y auto-limpieza segura
│   └── history.html       # Historial de entrenamientos con CV y generalización
│
├── static/                # Archivos estáticos
│   ├── css/style.css      # Sistema de diseño accesible (WCAG 2.1 AA)
│   └── js/
│       ├── main.js        # Vista previa CSV, opciones avanzadas y toasts
│       ├── results.js     # Predicción en vivo con barras de confianza
│       ├── chat.js        # Chatbot accesible con sanitización DOMPurify
│       └── i18n.js        # Sistema de internacionalización (ES/EN)
│
├── tests/                 # Suite automatizada pytest (seguridad, ML y rutas)
├── models/                # Modelos aislados por UUID (.joblib + SHA-256)
└── uploads/               # Archivos CSV subidos — NO se sube a GitHub
```

---

## 🚀 Instalación y Ejecución

### Prerrequisitos

- **Python 3.10** o superior
- **pip** (administrador de paquetes de Python)
- (Opcional) **Google Gemini API Key** para funciones de IA — [Obtener aquí](https://aistudio.google.com/app/apikey)

### Paso 1: Clonar el repositorio

```bash
git clone https://github.com/JoseOlannn/Plataforma_ML.git
cd Plataforma_ML
```

### Paso 2: Crear y activar un entorno virtual

```bash
# Crear el entorno virtual
python3 -m venv .venv

# Activar (Linux / macOS)
source .venv/bin/activate

# Activar (Windows)
.venv\Scripts\activate
```

### Paso 3: Instalar dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar variables de entorno

Copia `.env.example` a `.env` en la raíz del proyecto y completa tu clave si deseas usar Gemini:

```env
GEMINI_API_KEY="tu_api_key_de_gemini_aqui"
FLASK_SECRET_KEY=""
FLASK_DEBUG=0
```

> **Nota:** Si no configuras la API Key, la plataforma funcionará correctamente pero las funciones de IA (chatbot y resúmenes automáticos) estarán en modo simulado.

### Paso 5: Ejecutar la aplicación

```bash
python app.py
```

La aplicación estará disponible en: **http://localhost:8000**

---

## 📖 ¿Cómo Usar?

1. **Sube un CSV** con tus datos de entrenamiento
2. **Selecciona el tipo de problema**: Clasificación (predecir categorías) o Regresión (predecir números)
3. **Elige la columna objetivo** que quieres predecir (o deja "Automático" para usar la última columna)
4. **Selecciona el algoritmo** de Machine Learning
5. **Haz clic en "Entrenar Modelo"** y espera los resultados con métricas, gráficas y análisis de IA
6. **Usa el Predictor en Vivo** para probar predicciones individuales con el modelo entrenado

También puedes usar el **Diagnóstico de Dataset** para analizar la calidad de tus datos antes de entrenar.

---

## 🔒 Seguridad y Pruebas

- Protección **CSRF** por sesión en todos los endpoints `POST` y cabeceras HTTP (`CSP` estricta sin JS inline, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`)
- Sanitización contra **XSS** (DOMPurify + JSON islands) y contra **CSV Formula Injection** en exportaciones
- Persistencia aislada por sesión (`models/<uuid>/`) verificada mediante firma **SHA-256** antes de cargar artefactos
- Sin `debug=True` ni secretos hardcodeados en el código; sin exposición de stack traces al cliente
- Suite de pruebas: `.venv\Scripts\pytest.exe -v` (Windows) o `pytest -v` (Linux/macOS)

---

## 👤 Autor

Desarrollado como proyecto de materia integradora.

---

## 📄 Licencia

Este proyecto fue desarrollado como proyecto de capstone universitario.

---

<p align="center">
  Hecho con ❤️ usando Python, Flask y scikit-learn
</p>
