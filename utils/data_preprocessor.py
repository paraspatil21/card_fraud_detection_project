import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DataPreprocessor:
    def __init__(self):
        self.feature_columns = []
        
    def load_data(self, file_path):
        df = pd.read_csv(file_path)
        print(f"Loaded data with {len(df)} transactions")
        return df
    
    def preprocess_data(self, df):
        df_clean = self._clean_data(df)
        df_features = self._feature_engineering(df_clean)
        return df_features
    
    def _clean_data(self, df):
        df['CustAccountBalance'] = df['CustAccountBalance'].fillna(0)
        df['CustGender'] = df['CustGender'].fillna('Unknown')
        
        df['TransactionDate'] = pd.to_datetime(df['TransactionDate'], format='%d/%m/%y', errors='coerce')
        df['CustomerDOB'] = pd.to_datetime(df['CustomerDOB'], format='%d/%m/%y', errors='coerce')
        
        invalid_dob_mask = df['CustomerDOB'] < pd.Timestamp('1900-01-01')
        df.loc[invalid_dob_mask, 'CustomerDOB'] = pd.NaT
        
        df['CustomerAge'] = (df['TransactionDate'] - df['CustomerDOB']).dt.days // 365
        df['CustomerAge'] = df['CustomerAge'].fillna(df['CustomerAge'].median())
        df['CustomerAge'] = df['CustomerAge'].clip(18, 100)
        
        df['TransactionTime'] = pd.to_datetime(df['TransactionTime'].astype(str).str.zfill(6), format='%H%M%S', errors='coerce').dt.time
        df['TransactionHour'] = pd.to_datetime(df['TransactionTime'].astype(str), format='%H:%M:%S').dt.hour
        
        return df
    
    def _feature_engineering(self, df):
        features_df = df.copy()
        
        features_df['AmountToBalanceRatio'] = features_df['TransactionAmount (INR)'] / (features_df['CustAccountBalance'] + 1)
        features_df['IsHighValue'] = (features_df['TransactionAmount (INR)'] > 10000).astype(int)
        features_df['IsLowBalance'] = (features_df['CustAccountBalance'] < 1000).astype(int)
        
        features_df['TransactionDayOfWeek'] = features_df['TransactionDate'].dt.dayofweek
        features_df['TransactionMonth'] = features_df['TransactionDate'].dt.month
        features_df['IsWeekend'] = features_df['TransactionDayOfWeek'].isin([5, 6]).astype(int)
        features_df['IsNight'] = ((features_df['TransactionHour'] >= 22) | (features_df['TransactionHour'] <= 6)).astype(int)
        
        np.random.seed(42)
        features_df['CustomerTransactionFrequency'] = np.random.poisson(5, len(features_df))
        features_df['CustomerAvgTransaction'] = np.random.normal(5000, 2000, len(features_df))
        features_df['AmountDeviation'] = (features_df['TransactionAmount (INR)'] - features_df['CustomerAvgTransaction']).abs()
        
        top_locations = features_df['CustLocation'].value_counts().head(20).index
        features_df['IsCommonLocation'] = features_df['CustLocation'].isin(top_locations).astype(int)
        
        features_df['IsMale'] = (features_df['CustGender'] == 'M').astype(int)
        features_df['IsFemale'] = (features_df['CustGender'] == 'F').astype(int)
        
        features_df = self._create_synthetic_fraud_labels(features_df)
        
        self.feature_columns = [
            'TransactionAmount (INR)', 'CustAccountBalance', 'CustomerAge', 
            'AmountToBalanceRatio', 'IsHighValue', 'IsLowBalance',
            'TransactionDayOfWeek', 'TransactionMonth', 'IsWeekend', 'IsNight',
            'CustomerTransactionFrequency', 'CustomerAvgTransaction', 'AmountDeviation',
            'IsCommonLocation', 'IsMale', 'IsFemale', 'TransactionHour'
        ]
        
        return features_df
    
    def _create_synthetic_fraud_labels(self, df):
        high_amount_low_balance = (df['TransactionAmount (INR)'] > 50000) & (df['CustAccountBalance'] < 1000)
        unusual_hours = df['IsNight'] == 1
        high_deviation = df['AmountDeviation'] > 10000
        uncommon_location = df['IsCommonLocation'] == 0
        
        fraud_score = (
            high_amount_low_balance.astype(int) * 0.4 +
            unusual_hours.astype(int) * 0.2 +
            high_deviation.astype(int) * 0.3 +
            uncommon_location.astype(int) * 0.1
        )
        
        np.random.seed(42)
        random_component = np.random.random(len(df)) * 0.2
        fraud_score += random_component
        
        fraud_threshold = np.percentile(fraud_score, 99)
        df['IsFraud'] = (fraud_score >= fraud_threshold).astype(int)
        
        print(f"Created synthetic fraud labels: {df['IsFraud'].sum()} fraud cases ({df['IsFraud'].mean()*100:.2f}%)")
        
        return df
