# 🧠 Mini Plataforma de Machine Learning

> Plataforma web interactiva para entrenar, evaluar y desplegar modelos de Machine Learning sin escribir código.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.0+-000000?logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.0+-F7931E?logo=scikit-learn&logoColor=white)
![Gemini AI](https://img.shields.io/badge/Gemini_AI-Integrado-4285F4?logo=google&logoColor=white)

---

## 📋 Descripción

**Mini Plataforma de ML** es una aplicación web construida con Flask que permite a cualquier usuario (sin necesidad de saber programar) entrenar modelos de Machine Learning simplemente subiendo un archivo CSV. El sistema se encarga automáticamente del preprocesamiento de datos, entrenamiento del modelo, evaluación de métricas y visualización de resultados.

---

## ✨ Características Principales

| Característica                     | Descripción                                                                                     |
| ---------------------------------- | ----------------------------------------------------------------------------------------------- |
| 🎯 **Entrenamiento No-Code**       | Sube un CSV, selecciona el tipo de problema y el algoritmo, y entrena tu modelo con un clic.    |
| 📊 **Visualizaciones Automáticas** | Matriz de confusión, scatter plots, mapas de correlación e importancia de variables (XAI).      |
| 🤖 **Resumen con IA (Gemini)**     | Genera un análisis inteligente de las métricas del modelo usando Google Gemini.                 |
| 💬 **Chatbot Integrado**           | Asistente de IA para resolver dudas sobre Machine Learning en tiempo real.                      |
| 🔮 **Predicción en Vivo**          | Ingresa valores manualmente y obtén predicciones instantáneas con el modelo entrenado.          |
| 🩺 **Diagnóstico de Dataset**      | Analiza la calidad de tus datos: detecta nulos, duplicados y genera un puntaje de salud.        |
| 🧹 **Auto-Curado de Datos**        | Limpia automáticamente tu CSV (rellena nulos, elimina duplicados) y descárgalo listo para usar. |
| 💾 **Descarga de Modelos**         | Exporta tu modelo entrenado como archivo `.joblib` para usarlo en otros proyectos.              |
| 📝 **Generador de Código**         | Descarga un script Python auto-generado para cargar y usar tu modelo exportado.                 |
| 📜 **Historial de Entrenamientos** | Registro persistente (SQLite) de todos los modelos entrenados con sus métricas.                 |
| 🌐 **Interfaz Bilingüe**           | Soporte para Español e Inglés con un toggle de idioma integrado.                                |

---

## 🛠️ Tecnologías Utilizadas

- **Backend:** Python 3.10+, Flask
- **Machine Learning:** scikit-learn (pipelines automáticos con preprocesamiento)
- **Visualización:** Matplotlib, Seaborn
- **IA Generativa:** Google Gemini API (`gemini-2.5-flash`)
- **Base de Datos:** SQLite (historial de entrenamientos)
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Otros:** pandas, joblib, python-dotenv

---

## 🧮 Algoritmos Soportados

### Clasificación

| Algoritmo                    | Identificador         |
| ---------------------------- | --------------------- |
| Regresión Logística          | `logistic_regression` |
| Random Forest                | `random_forest`       |
| Gradient Boosting            | `gradient_boosting`   |
| SVM (Support Vector Machine) | `svm`                 |
| K-Nearest Neighbors          | `knn`                 |
| Red Neuronal (MLP)           | `neural_network`      |
| Naive Bayes                  | `naive_bayes`         |

### Regresión

| Algoritmo                      | Identificador                 |
| ------------------------------ | ----------------------------- |
| Regresión Lineal               | `linear_regression`           |
| Árbol de Decisión              | `decision_tree`               |
| Random Forest Regressor        | `random_forest_regressor`     |
| Gradient Boosting Regressor    | `gradient_boosting_regressor` |
| SVR (Support Vector Regressor) | `svm_regressor`               |
| K-Nearest Neighbors Regressor  | `knn_regressor`               |
| Red Neuronal (MLP Regressor)   | `neural_network_regressor`    |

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
├── app.py                 # Servidor Flask principal (rutas y lógica web)
├── ml_engine.py           # Motor de Machine Learning (preprocesamiento, entrenamiento, métricas)
├── chatbot.py             # Integración con Google Gemini para chatbot e IA
├── requirements.txt       # Dependencias del proyecto
├── .env                   # Variables de entorno (API Key de Gemini)
├── .gitignore             # Archivos excluidos de Git
│
├── templates/             # Plantillas HTML (Jinja2)
│   ├── base.html          # Layout base (navbar, loader, chatbot)
│   ├── index.html         # Página principal (formulario de entrenamiento)
│   ├── results.html       # Resultados (métricas, gráficas, predictor en vivo)
│   ├── diagnostic.html    # Diagnóstico de dataset
│   └── history.html       # Historial de entrenamientos
│
├── static/                # Archivos estáticos
│   ├── css/style.css      # Estilos personalizados
│   └── js/
│       ├── main.js        # Lógica principal del frontend
│       ├── chat.js        # Lógica del chatbot
│       └── i18n.js        # Sistema de internacionalización (ES/EN)
│
├── models/                # Modelos entrenados (.joblib) — NO se sube a GitHub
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

Crea un archivo `.env` en la raíz del proyecto:

```env
GEMINI_API_KEY="tu_api_key_de_gemini_aqui"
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
3. **Elige la columna objetivo** que quieres predecir
4. **Selecciona el algoritmo** de Machine Learning
5. **Haz clic en "Entrenar Modelo"** y espera los resultados con métricas, gráficas y análisis de IA
6. **Descarga** el modelo entrenado, genera predicciones con nuevos datos, o usa el predictor en vivo

---

## 🔒 Seguridad

- La API Key de Gemini se maneja exclusivamente a través de variables de entorno (`.env`)
- El archivo `.env` está protegido por `.gitignore` y **nunca se sube al repositorio**
- La aplicación está diseñada para uso local/académico

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Para contribuir:

1. Haz un fork del repositorio
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Haz commit de tus cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Haz push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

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
