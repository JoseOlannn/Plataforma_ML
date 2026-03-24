import pandas as pd
import numpy as np
from ml_engine import process_and_train
import traceback

# 1. Dataset de Clasificación (Dummy)
df_class = pd.DataFrame({
    'num1': np.random.rand(50),
    'num2': np.random.rand(50) * 100,
    'cat1': np.random.choice(['A', 'B', 'C'], 50),
    'target': np.random.choice([0, 1], 50)
})

# 2. Dataset de Regresión (Dummy)
df_reg = pd.DataFrame({
    'num1': np.random.rand(50),
    'num2': np.random.rand(50) * 100,
    'cat1': np.random.choice(['A', 'B', 'C'], 50),
    'target': np.random.rand(50) * 1000
})

class_models = ['logistic_regression', 'random_forest', 'gradient_boosting', 'svm', 'knn', 'neural_network', 'naive_bayes']
reg_models = ['linear_regression', 'decision_tree', 'random_forest_regressor', 'gradient_boosting_regressor', 'svm_regressor', 'knn_regressor', 'neural_network_regressor']

print("--- INICIANDO BATERÍA DE PRUEBAS ---")

fallos = 0

print("\n--- TEST: CLASIFICACIÓN ---")
for model in class_models:
    try:
        res = process_and_train(df_class.copy(), 'classification', 'target', model)
        print(f"✅ {model} - OK | Time: {res['training_time_ms']}ms | Acc: {res['metrics']['Accuracy']}")
    except Exception as e:
        print(f"❌ {model} - FALLÓ: {str(e)}")
        fallos += 1

print("\n--- TEST: REGRESIÓN ---")
for model in reg_models:
    try:
        res = process_and_train(df_reg.copy(), 'regression', 'target', model)
        print(f"✅ {model} - OK | Time: {res['training_time_ms']}ms | R2: {res['metrics']['R2 Score']}")
    except Exception as e:
        print(f"❌ {model} - FALLÓ: {str(e)}")
        fallos += 1

print(f"\n✅✅✅ VERIFICACIÓN COMPLETADA | Fallos: {fallos}")
