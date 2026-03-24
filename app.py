import os
import os
from flask import Flask, render_template, request, redirect, flash, url_for, jsonify, send_file
import pandas as pd
from dotenv import load_dotenv

from ml_engine import process_and_train
from chatbot import get_chatbot_response
import sqlite3

# Cargar variables de entorno al iniciar
load_dotenv()

def init_db():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            problem_type TEXT,
            model_name TEXT,
            target_column TEXT,
            score TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

app = Flask(__name__)
app.secret_key = 'super_secret_key_para_mvp'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/entrenar', methods=['POST'])
def entrenar():
    if 'file' not in request.files:
        flash('No se subió ningún archivo')
        return redirect(request.url)

    file = request.files['file']
    if file.filename == '':
        flash('No seleccionaste ningún archivo')
        return redirect(request.url)

    problem_type = request.form.get('problem_type')
    model_type = request.form.get('model')
    target_column = request.form.get('target_column')
    
    n_estimators = request.form.get('n_estimators')
    max_iter = request.form.get('max_iter')

    # Parsear valores personalizados o asignar defaults
    try: 
        n_est = int(n_estimators) if n_estimators else 100
        if n_est < 1: n_est = 100
    except: 
        n_est = 100
        
    try: 
        m_iter = int(max_iter) if max_iter else 2000
        if m_iter < 1: m_iter = 2000
    except: 
        m_iter = 2000

    if not problem_type or not model_type:
        flash('Debes seleccionar el tipo de problema y el modelo')
        return redirect(url_for('index'))

    try:
        df = pd.read_csv(file)
    except Exception as e:
        flash(f'Error leyendo el archivo CSV: {str(e)}')
        return redirect(url_for('index'))

    try:
        results = process_and_train(df, problem_type, target_column, model_type, n_estimators_val=n_est, max_iter_val=m_iter)
        
        # 🤖 Generar Resumen Ejecutivo con IA (Gemini)
        try:
            prompt = f"El modelo {results['model_name']} para predecir la columna '{results['target_column']}' se ha entrenado. Métricas obtenidas: {results['metrics']}. Escribe un resumen corto (máximo 3-4 renglones) muy claro y profesional diciéndole al usuario qué tan confiable es su modelo basado en la métrica. NO uses bloques de código markdown."
            ai_text = get_chatbot_response(prompt, context="RAW")
            if ai_text.startswith("API_ERROR"):
                error_body = ai_text.lower()
                if "429" in error_body or "quota" in error_body:
                    results['ai_summary'] = "⚠️ La conectividad con la Inteligencia Artificial está temporalmente pausada (Límite Gratuito de la API alcanzado). Por favor, espera 60 segundos antes de volver a solicitar un reporte."
                else:
                    results['ai_summary'] = f"El resumen de IA falló por un problema de conexión. Motivo: {ai_text[:50]}..."
            else:
                results['ai_summary'] = ai_text.replace('```markdown', '').replace('```', '').strip()
        except:
            results['ai_summary'] = "El resumen automático no está disponible en este momento."

        try:
            conn = sqlite3.connect('history.db')
            c = conn.cursor()
            main_metric = results['metrics'].get('Accuracy', results['metrics'].get('R2 Score', 'N/A'))
            c.execute('INSERT INTO history (problem_type, model_name, target_column, score) VALUES (?, ?, ?, ?)',
                      (problem_type, model_type, results['target_column'], str(main_metric)))
            conn.commit()
            conn.close()
        except Exception as db_err:
            print("Error guardando en BD:", db_err)

        return render_template('results.html', results=results)
    except ValueError as ve:
        flash(str(ve))
        return redirect(url_for('index'))
    except Exception as e:
        flash(f'Error interno entrenando el modelo: {str(e)}')
        return redirect(url_for('index'))

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '')
    context = data.get('context', {})
    
    if not message:
        return jsonify({"response": "Por favor, escribe un mensaje."}), 400
        
    bot_response = get_chatbot_response(message, context)
    return jsonify({"response": bot_response})

@app.route('/download_model')
def download_model():
    model_path = os.path.join('models', 'latest_model.joblib')
    if os.path.exists(model_path):
        return send_file(model_path, as_attachment=True)
    else:
        flash("No hay ningún modelo entrenado disponible para descargar.")
        return redirect(url_for('index'))

@app.route('/download_code')
def download_code():
    model_path = os.path.join('models', 'latest_model.joblib')
    if not os.path.exists(model_path):
        flash("No hay ningún modelo entrenado disponible para generar código.")
        return redirect(url_for('index'))
    
    code_content = f"""# ==============================================================================
# Script Autogenerado por Nexus ML Pro
# Descripción: Código para cargar y usar tu modelo de Machine Learning en Producción
# ==============================================================================

import pandas as pd
import joblib

# 1. Cargar el modelo desde el disco
# Asegúrate de que 'latest_model.joblib' esté en la misma carpeta que este script
try:
    print("Cargando el cerebro de la IA (latest_model.joblib)...")
    modelo = joblib.load('latest_model.joblib')
except FileNotFoundError:
    print("Error: El archivo 'latest_model.joblib' no se encuentra en este directorio.")
    exit(1)

# 2. Preparar los datos reales para la predicción
# Las columnas DEBEN llamarse exactamente igual que tu dataset original de entrenamiento.
datos_nuevos = {{
    # 'NombreDeColumnaExacto': [Valor_Para_Predecir],
    # Ejemplo: 'edad': [25], 'genero': ['M']
}}
nuevos_df = pd.DataFrame(datos_nuevos)

# Si tienes un archivo CSV entero para evaluarlo automáticamente, usa esta línea en su lugar:
# nuevos_df = pd.read_csv('archivo_de_nuevos_pacientes_sin_respuestas.csv')

# 3. Hacer que la Inteligencia Artificial genere la predicción
print("Calculando la predicción...")
predicciones = modelo.predict(nuevos_df)

print(f"El resultado predicho por la Inteligencia Artificial es: {{predicciones}}")
"""
    import io
    output = io.BytesIO()
    output.write(code_content.encode('utf-8'))
    output.seek(0)
    return send_file(output, as_attachment=True, download_name='usar_modelo.py', mimetype='text/x-python')

@app.route('/curar_dataset', methods=['POST'])
def curar_dataset():
    if 'file' not in request.files or request.files['file'].filename == '':
        flash('Sube un archivo para curarlo automáticamente.')
        return redirect(url_for('index'))
    try:
        import io
        df = pd.read_csv(request.files['file'])
        
        # 1. Eliminar duplicados estrictos
        df = df.drop_duplicates()
        
        # 2. Rellenar nulos inteligentemente
        for col in df.columns:
            if df[col].isnull().sum() > 0:
                if pd.api.types.is_numeric_dtype(df[col]):
                    df[col] = df[col].fillna(df[col].mean())
                else:
                    mode_val = df[col].mode()[0] if not df[col].mode().empty else 'Desconocido'
                    df[col] = df[col].fillna(mode_val)
                    
        # Retornarlo al usuario procesado (download en formato bytes buffer)
        output = io.BytesIO()
        df.to_csv(output, index=False)
        output.seek(0)
        
        orig_name = request.files['file'].filename
        new_name = orig_name.replace('.csv', '') + '_CURADO.csv'
        return send_file(output, mimetype='text/csv', as_attachment=True, download_name=new_name)
    except Exception as e:
        flash(f'Fallo al auto-curar el archivo: {str(e)}')
        return redirect(url_for('index'))

@app.route('/predecir', methods=['POST'])
def predecir():
    if 'file' not in request.files or request.files['file'].filename == '':
        flash('Sube un archivo para predecir.')
        return redirect(url_for('index'))

    model_path = os.path.join('models', 'latest_model.joblib')
    if not os.path.exists(model_path):
        flash('No hay modelo entrenado guardado. Entrena uno primero.')
        return redirect(url_for('index'))

    try:
        import joblib
        import io
        df = pd.read_csv(request.files['file'])
        model = joblib.load(model_path)
        
        predicciones = model.predict(df)
        df['Predicciones_IA'] = predicciones
        
        output = io.BytesIO()
        df.to_csv(output, index=False)
        output.seek(0)
        
        return send_file(output, mimetype='text/csv', as_attachment=True, download_name='predicciones_IA.csv')
    except Exception as e:
        flash(f'Error haciendo la inferencia: Verifica que el CSV tenga las mismas columnas con las que se entrenó. Detalle: {str(e)}')
        return redirect(url_for('index'))

@app.route('/predict_live', methods=['POST'])
def predict_live():
    # ... logic unchanged ...
    data = request.json
    model_path = os.path.join('models', 'latest_model.joblib')
    if not os.path.exists(model_path):
        return jsonify({"error": "No hay modelo en memoria. Entrena uno primero."}), 400
    try:
        import joblib
        model = joblib.load(model_path)
        df_live = pd.DataFrame([data])
        for col in df_live.columns:
            val_str = str(df_live[col].iloc[0]).strip()
            if val_str.lstrip('-').isdigit():
                df_live[col] = df_live[col].astype(int)
            else:
                try: df_live[col] = df_live[col].astype(float)
                except ValueError: pass
        prediction = model.predict(df_live)[0]
        return jsonify({"prediction": str(prediction)})
    except Exception as e:
        import traceback
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500

@app.route('/diagnostico', methods=['POST'])
def diagnostico():
    if 'file' not in request.files or request.files['file'].filename == '':
        flash('Sube un archivo CSV para diagnosticar.')
        return redirect(url_for('index'))
    try:
        file = request.files['file']
        df = pd.read_csv(file)
        
        total_rows = len(df)
        total_cols = len(df.columns)
        memory_usage = sum(df.memory_usage(deep=True)) / 1024
        
        duplicates = int(df.duplicated().sum())
        missing_srs = df.isnull().sum()
        total_missing = int(missing_srs.sum())
        
        numeric_cols = len(df.select_dtypes(include=['number']).columns)
        categorical_cols = total_cols - numeric_cols
        missing_dict = missing_srs[missing_srs > 0].to_dict()
        
        pct_miss = total_missing / (total_rows * total_cols) if total_rows > 0 else 0
        pct_dups = duplicates / total_rows if total_rows > 0 else 0
        penalty = (pct_miss * 50) + (pct_dups * 40)
        health_score = max(0, min(100, int(100 - (penalty * 100))))
        
        stats = {
            "total_rows": total_rows,
            "total_cols": total_cols,
            "memory_kb": round(memory_usage, 2),
            "duplicates": duplicates,
            "total_missing": total_missing,
            "missing_dict": missing_dict,
            "numeric_cols": numeric_cols,
            "categorical_cols": categorical_cols,
            "health_score": health_score,
            "filename": file.filename
        }
        return render_template('diagnostic.html', stats=stats)
    except Exception as e:
        flash(f'Error leyendo el CSV para diagnóstico: {str(e)}')
        return redirect(url_for('index'))

@app.route('/historial')
def historial():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('SELECT * FROM history ORDER BY id DESC LIMIT 50')
    records = c.fetchall()
    conn.close()
    return render_template('history.html', records=records)

if __name__ == '__main__':
    app.run(debug=True, port=8000)
