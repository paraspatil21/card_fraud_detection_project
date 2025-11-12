import pandas as pd
import os
import sys
import numpy as np
from utils.data_preprocessor import DataPreprocessor
from models.fraud_model import FraudDetectionModel
import config

def main():
    print("🚀 Starting Fraud Detection Model Training...")
    
    try:
        # Initialize preprocessor
        preprocessor = DataPreprocessor()
        
        # Load and preprocess data
        print("📊 Loading and preprocessing data...")
        df = preprocessor.load_data(config.DATA_PATH)
        print(f"✓ Loaded {len(df)} transactions")
        
        df_processed = preprocessor.preprocess_data(df)
        print(f"✓ Preprocessed data with {len(preprocessor.feature_columns)} features")
        
        # Train model
        print("🤖 Training XGBoost model...")
        model = FraudDetectionModel(model_type='xgb')
        model.train(df_processed, preprocessor.feature_columns)
        
        # Save model
        print("💾 Saving model...")
        os.makedirs(os.path.dirname(config.MODEL_PATH), exist_ok=True)
        model.save_model(config.MODEL_PATH, config.SCALER_PATH)
        
        print("🎉 Training completed successfully!")
        print(f"Model saved to: {config.MODEL_PATH}")
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
