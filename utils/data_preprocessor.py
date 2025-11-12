import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

class DataPreprocessor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.feature_columns = []
    
    def load_and_preprocess(self, file_path):
        """Load and preprocess the transaction data"""
        try:
            # Load data
            df = pd.read_csv(file_path)
            
            # Basic preprocessing
            df = self._basic_preprocessing(df)
            
            # Feature engineering
            df = self._feature_engineering(df)
            
            # Create target variable (simulated fraud labels)
            df = self._create_fraud_labels(df)
            
            return df
            
        except Exception as e:
            print(f"Error in data preprocessing: {str(e)}")
            return None
    
    def _basic_preprocessing(self, df):
        """Perform basic data preprocessing"""
        # Convert date columns
        df['TransactionDate'] = pd.to_datetime(df['TransactionDate'], format='%d-%m-%Y', errors='coerce')
        
        # Handle missing values
        df['CustAccountBalance'] = df['CustAccountBalance'].fillna(0)
        df['TransactionAmount (INR)'] = df['TransactionAmount (INR)'].fillna(0)
        
        # Convert gender to numerical
        df['CustGender'] = df['CustGender'].map({'M': 0, 'F': 1}).fillna(0)
        
        return df
    
    def _feature_engineering(self, df):
        """Create additional features for fraud detection"""
        # Time-based features
        df['TransactionHour'] = df['TransactionTime'] // 10000
        df['TransactionDayOfWeek'] = df['TransactionDate'].dt.dayofweek
        df['TransactionMonth'] = df['TransactionDate'].dt.month
        
        # Amount-based features
        df['AmountToBalanceRatio'] = df['TransactionAmount (INR)'] / (df['CustAccountBalance'] + 1)
        df['LogTransactionAmount'] = np.log1p(df['TransactionAmount (INR)'])
        
        # Customer behavior features
        customer_stats = df.groupby('CustomerID').agg({
            'TransactionAmount (INR)': ['count', 'mean', 'std'],
            'TransactionDate': ['min', 'max']
        }).reset_index()
        
        customer_stats.columns = ['CustomerID', 'TotalTransactions', 'AvgAmount', 'StdAmount', 'FirstTransaction', 'LastTransaction']
        
        customer_stats['CustomerLifetime'] = (customer_stats['LastTransaction'] - customer_stats['FirstTransaction']).dt.days
        customer_stats['AvgTransactionGap'] = customer_stats['CustomerLifetime'] / customer_stats['TotalTransactions']
        
        df = df.merge(customer_stats, on='CustomerID', how='left')
        
        # Location encoding (simplified)
        top_locations = df['CustLocation'].value_counts().head(20).index
        df['CustLocationEncoded'] = df['CustLocation'].apply(lambda x: x if x in top_locations else 'Other')
        df = pd.get_dummies(df, columns=['CustLocationEncoded'], prefix='Location')
        
        return df
    
    def _create_fraud_labels(self, df):
        """Create simulated fraud labels for demonstration"""
        np.random.seed(42)
        
        # Fraud indicators based on patterns
        high_amount_fraud = (df['TransactionAmount (INR)'] > df['TransactionAmount (INR)'].quantile(0.95))
        unusual_hours = (df['TransactionHour'] < 6) | (df['TransactionHour'] > 22)
        new_customers = (df['TotalTransactions'] < 5)
        high_frequency = (df['TotalTransactions'] > df['TotalTransactions'].quantile(0.95))
        
        # Combine fraud indicators
        fraud_probability = (
            high_amount_fraud.astype(int) * 0.3 +
            unusual_hours.astype(int) * 0.2 +
            new_customers.astype(int) * 0.2 +
            high_frequency.astype(int) * 0.3
        )
        
        # Generate fraud labels
        df['IsFraud'] = np.random.binomial(1, fraud_probability.clip(0, 0.3))
        
        return df
    
    def prepare_training_data(self, df):
        """Prepare data for model training"""
        # Select features for training
        feature_columns = [
            'TransactionAmount (INR)', 'CustAccountBalance', 'CustGender',
            'TransactionHour', 'TransactionDayOfWeek', 'TransactionMonth',
            'AmountToBalanceRatio', 'LogTransactionAmount',
            'TotalTransactions', 'AvgAmount', 'StdAmount', 'CustomerLifetime', 'AvgTransactionGap'
        ]
        
        # Add location columns
        location_columns = [col for col in df.columns if col.startswith('Location_')]
        feature_columns.extend(location_columns)
        
        self.feature_columns = feature_columns
        
        # Handle missing values
        X = df[feature_columns].fillna(0)
        y = df['IsFraud']
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, y, feature_columns