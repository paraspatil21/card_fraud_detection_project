import pandas as pd
import sys
import os

# Add current directory to path
sys.path.append('.')

try:
    from utils.data_preprocessor import DataPreprocessor
    print("✓ Successfully imported DataPreprocessor")
    
    preprocessor = DataPreprocessor()
    data_path = r'C:\Users\paras\Desktop\card_fraud_detection_project\card_fraud_detection_project\data\bank_transactions.csv'
    
    print(f"Loading data from: {data_path}")
    df = preprocessor.load_data(data_path)
    print(f"✓ Successfully loaded {len(df)} transactions")
    
    # Test preprocessing
    print("Testing preprocessing...")
    df_processed = preprocessor.preprocess_data(df)
    print(f"✓ Preprocessing completed. Features: {len(preprocessor.feature_columns)}")
    print(f"  Fraud cases: {df_processed['IsFraud'].sum()} ({df_processed['IsFraud'].mean()*100:.2f}%)")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
