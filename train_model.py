import pandas as pd
import os
import sys
from utils.data_preprocessor import DataPreprocessor
from models.fraud_model import FraudDetectionModel
import config

def main():
    print("Starting Fraud Detection Model Training...")
    
    preprocessor = DataPreprocessor()
    
    print("Loading and preprocessing data...")
    df = preprocessor.load_data(config.DATA_PATH)
    df_processed = preprocessor.preprocess_data(df)
    
    model = FraudDetectionModel(model_type='xgb')
    model.train(df_processed, preprocessor.feature_columns)
    
    os.makedirs(os.path.dirname(config.MODEL_PATH), exist_ok=True)
    model.save_model(config.MODEL_PATH, config.SCALER_PATH)
    
    print("\nTraining completed successfully!")
    print(f"Model saved to: {config.MODEL_PATH}")

if __name__ == "__main__":
    main()
