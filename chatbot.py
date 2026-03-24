import os
import google.generativeai as genai

def get_chatbot_response(message, context=None):
    api_key = os.environ.get("GEMINI_API_KEY")
    
    if not api_key or api_key == "Pega_aqui_tu_api_key":
        return "⚠️ **Modo Simulado**: No se encontró `GEMINI_API_KEY` en tus variables de entorno. Para IA real, necesitas configurarla."
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        if context == "RAW":
            prompt = message
        elif context and isinstance(context, dict) and context.get('problem_type'):
            prompt = f"""
            Eres un Científico de Datos Experto integrado en Nexus ML.
            Tu trabajo es analizar las métricas de un modelo recién entrenado:
            
            - Problema: {context.get('problem_type')}
            - Algoritmo: {context.get('model_name')}
            - Columna Objetivo: {context.get('target_column')}
            - Métricas: {context.get('metrics')}
            
            Usuario: "{message}"
            
            Da una propuesta, sugerencia o explicación muy profesional, útil y formateada en Markdown.
            """
        else:
            prompt = f"""
            Eres un Científico de Datos Experto integrado en Nexus ML.
            El usuario está en la página principal y aún no ha entrenado un modelo.
            Ayuda a responder sus dudas teóricas sobre Machine Learning.
            
            Usuario: "{message}"
            
            Responde de forma profesional, clara, directa y formateada en Markdown.
            """
            
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error llamando a Gemini: {e}")
        if context == "RAW":
            return f"API_ERROR: {str(e)}"
        return f"❌ Error de API: {str(e)}"
