# 🧠 Mini Plataforma de Machine Learning para Predicción de Notas

Plataforma web interactiva que permite a usuarios sin experiencia en programación entrenar, evaluar y utilizar modelos de Machine Learning a través de una interfaz gráfica intuitiva. Desarrollada como proyecto de materia integradora.

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Tecnologías](#-tecnologías)
- [Requisitos Previos](#-requisitos-previos)
- [Instalación](#-instalación)
- [Configuración](#-configuración)
- [Ejecución](#-ejecución)
- [Uso de la Plataforma](#-uso-de-la-plataforma)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Algoritmos Disponibles](#-algoritmos-disponibles)
- [Autor](#-autor)

---

## ✨ Características

| Módulo | Descripción |
|---|---|
| **Entrenamiento de Modelos** | Sube un CSV, selecciona columna objetivo, tipo de problema y algoritmo. La plataforma entrena y evalúa automáticamente. |
| **Diagnóstico de Datos** | Analiza la calidad del dataset: filas, columnas, valores nulos, duplicados y puntaje de salud. |
| **Auto-Curación de Datos** | Limpia automáticamente el CSV (elimina duplicados, imputa nulos) y descarga el archivo procesado. |
| **Predicción por Lotes** | Sube un CSV nuevo y obtén predicciones masivas con el último modelo entrenado. |
| **Predicción en Vivo** | Introduce valores individuales y obtén una predicción en tiempo real. |
| **Visualizaciones** | Matriz de confusión, scatter Real vs Predicción, mapa de correlación y gráfica de importancia de variables (XAI). |
| **Asistente IA (Gemini)** | Chatbot integrado con Google Gemini que genera resúmenes ejecutivos y responde dudas de ML. |
| **Historial** | Registro SQLite de todos los entrenamientos realizados. |
| **Descarga de Modelo** | Descarga el modelo entrenado (`.joblib`) y un script Python autogenerado para usarlo. |
| **Bilingüe** | Interfaz con toggle Español / Inglés. |

---

## 🛠 Tecnologías

- **Backend:** Python 3.10+, Flask
- **Motor ML:** scikit-learn (pipelines automáticos con preprocesamiento)
- **Visualización:** Matplotlib, Seaborn
- **IA Generativa:** Google Gemini API (`gemini-2.5-flash`)
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript
- **Base de Datos:** SQLite
- **Fuentes:** Google Fonts (Outfit)

---

## 📌 Requisitos Previos

- **Python 3.10** o superior
- **pip** (gestor de paquetes de Python)
- **Git** (para clonar el repositorio)
- Una **API Key de Google Gemini** (gratuita) — [Obtener aquí](https://aistudio.google.com/app/apikey)

---

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/Plataforma_ML.git
cd Plataforma_ML
```

### 2. Crear un entorno virtual

```bash
python3 -m venv .venv
```

### 3. Activar el entorno virtual

**Linux / macOS:**
```bash
source .venv/bin/activate
```

**Windows:**
```bash
.venv\Scripts\activate
```

### 4. Instalar las dependencias

```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuración

### Crear el archivo `.env`

En la raíz del proyecto, crea un archivo llamado `.env` con tu API Key de Gemini:

```env
GEMINI_API_KEY="tu_api_key_aqui"
```

> **Nota:** El archivo `.env` está incluido en `.gitignore` y **nunca se sube a GitHub**. Cada persona que clone el proyecto debe crear el suyo.

---

## ▶️ Ejecución

```bash
python app.py
```

La aplicación se iniciará en: **http://localhost:8000**

---

## 📖 Uso de la Plataforma

### Entrenar un Modelo
1. Haz clic en **"Subir CSV"** y selecciona tu archivo de datos
2. Escribe el nombre de la **columna objetivo** (la que quieres predecir)
3. Selecciona el **tipo de problema**: Clasificación o Regresión
4. Elige el **algoritmo** de ML
5. (Opcional) Ajusta los hiperparámetros
6. Haz clic en **"Entrenar Modelo"**

### Diagnosticar un Dataset
1. En la sección de Diagnóstico, sube un CSV
2. La plataforma mostrará: total de filas/columnas, nulos, duplicados y un puntaje de salud

### Auto-Curar un Dataset
1. Sube un CSV con datos sucios
2. La plataforma eliminará duplicados, imputará valores nulos y descargará el archivo limpio

### Predecir con Modelo Existente
1. Entrena un modelo primero
2. Sube un nuevo CSV (sin la columna objetivo) para obtener predicciones masivas
3. O usa el **Adivinador en Vivo** para predecir con valores individuales

---

## 📁 Estructura del Proyecto

```
Plataforma_ML/
├── app.py                 # Servidor Flask (rutas y lógica principal)
├── ml_engine.py           # Motor de ML (preprocesamiento, entrenamiento, métricas, gráficas)
├── chatbot.py             # Integración con Google Gemini API
├── requirements.txt       # Dependencias del proyecto
├── .env                   # Variables de entorno (NO se sube a GitHub)
├── .gitignore             # Archivos excluidos de Git
│
├── templates/             # Plantillas HTML (Jinja2)
│   ├── base.html          # Layout base (navbar, loader, chatbot)
│   ├── index.html         # Página principal
│   ├── results.html       # Resultados del entrenamiento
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

## 🤖 Algoritmos Disponibles

### Clasificación
| Algoritmo | Clave Interna |
|---|---|
| Regresión Logística | `logistic_regression` |
| Random Forest | `random_forest` |
| Gradient Boosting | `gradient_boosting` |
| Support Vector Machine | `svm` |
| K-Nearest Neighbors | `knn` |
| Red Neuronal (MLP) | `neural_network` |
| Naive Bayes | `naive_bayes` |

### Regresión
| Algoritmo | Clave Interna |
|---|---|
| Regresión Lineal | `linear_regression` |
| Árbol de Decisión | `decision_tree` |
| Random Forest Regressor | `random_forest_regressor` |
| Gradient Boosting Regressor | `gradient_boosting_regressor` |
| SVR | `svm_regressor` |
| KNN Regressor | `knn_regressor` |
| Red Neuronal Regressor | `neural_network_regressor` |

---

## 📊 Métricas de Evaluación

- **Clasificación:** Accuracy, Precision (Macro), Recall (Macro), F1-Score (Macro)
- **Regresión:** MAE, MSE, R² Score

---

## 🔒 Seguridad

- La API Key de Gemini se maneja exclusivamente a través de variables de entorno (`.env`)
- El archivo `.env` está protegido por `.gitignore` y **nunca debe subirse al repositorio**
- La aplicación está diseñada para uso local/académico

---

## 👤 Autor

Desarrollado como proyecto de materia integradora.

---

## 📄 Licencia

Este proyecto es de uso académico.
