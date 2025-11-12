import pandas as pd
import numpy as np
import joblib
from models.fraud_model import FraudDetectionModel
from utils.data_preprocessor import DataPreprocessor
import config

class FraudDetectionSystem:
    def __init__(self):
        self.model = FraudDetectionModel()
        self.preprocessor = DataPreprocessor()
        self.is_loaded = False
        
    def load_system(self):
        try:
            self.model.load_model(config.MODEL_PATH, config.SCALER_PATH)
            self.is_loaded = True
            print("Fraud detection system loaded successfully")
        except Exception as e:
            print(f"Error loading system: {e}")
            raise
    
    def analyze_single_transaction(self, transaction_data):
        if not self.is_loaded:
            self.load_system()
        
        if isinstance(transaction_data, dict):
            df = pd.DataFrame([transaction_data])
        else:
            df = transaction_data.copy()
        
        df_processed = self.preprocessor.preprocess_data(df)
        
        fraud_probability = self.model.predict(df_processed)
        
        risk_level = self._classify_risk(fraud_probability[0])
        
        return {
            'fraud_probability': float(fraud_probability[0]),
            'risk_level': risk_level,
            'is_fraud': fraud_probability[0] > config.FRAUD_PROBABILITY_THRESHOLD,
            'transaction_id': transaction_data.get('TransactionID', 'Unknown')
        }
    
    def analyze_batch_transactions(self, transactions_df):
        if not self.is_loaded:
            self.load_system()
        
        df_processed = self.preprocessor.preprocess_data(transactions_df)
        
        fraud_probabilities = self.model.predict(df_processed)
        
        results = []
        for i, prob in enumerate(fraud_probabilities):
            results.append({
                'transaction_id': transactions_df.iloc[i].get('TransactionID', f'TX_{i}'),
                'fraud_probability': float(prob),
                'risk_level': self._classify_risk(prob),
                'is_fraud': prob > config.FRAUD_PROBABILITY_THRESHOLD
            })
        
        return results
    
    def _classify_risk(self, probability):
        if probability >= config.HIGH_RISK_THRESHOLD:
            return "HIGH_RISK"
        elif probability >= config.FRAUD_PROBABILITY_THRESHOLD:
            return "MEDIUM_RISK"
        elif probability >= 0.3:
            return "LOW_RISK"
        else:
            return "SAFE"
    
    def get_system_stats(self):
        if not self.is_loaded:
            return {"error": "System not loaded"}
        
        return {
            "system_status": "ACTIVE",
            "model_type": type(self.model.model).__name__,
            "features_used": len(self.model.feature_columns),
            "fraud_threshold": config.FRAUD_PROBABILITY_THRESHOLD
        }

fraud_system = FraudDetectionSystem()
