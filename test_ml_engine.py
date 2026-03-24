import pandas as pd
import numpy as np
from ml_engine import process_and_train

print("--- Testing ML Engine ---")

try:
    # 1. Classification Datasets
    print("Test 1: Classification (Logistic Regression)")
    df_class = pd.DataFrame({
        'feature1': np.random.rand(100),
        'feature2': np.random.rand(100),
        'target_class': np.random.choice(['A', 'B'], 100)
    })
    res_lr = process_and_train(df_class, 'classification', 'target_class', 'logistic_regression')
    print("✅ LR OK. Metrics:", res_lr['metrics'])

    print("Test 2: Classification (Random Forest)")
    res_rf = process_and_train(df_class, 'classification', 'target_class', 'random_forest')
    print("✅ RF OK. Metrics:", res_rf['metrics'])

    # 2. Regression Datasets
    print("Test 3: Regression (Linear Regression)")
    df_reg = pd.DataFrame({
        'feature1': np.random.rand(100),
        'feature2': np.random.rand(100),
        'target_reg': np.random.rand(100) * 100
    })
    res_lin = process_and_train(df_reg, 'regression', 'target_reg', 'linear_regression')
    print("✅ LinReg OK. Metrics:", res_lin['metrics'])

    print("Test 4: Regression (Decision Tree)")
    res_dt = process_and_train(df_reg, 'regression', 'target_reg', 'decision_tree')
    print("✅ DT OK. Metrics:", res_dt['metrics'])

    print("\n🚀 ALL TESTS PASSED SUCCESSFULLY!")
except Exception as e:
    import traceback
    print("\n❌ TEST FAILED:")
    traceback.print_exc()
