import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DataPreprocessor:
    def __init__(self, data_path):
        self.data_path = data_path
        self.data = None
        
    def load_data(self):
        try:
            self.data = pd.read_csv(self.data_path)
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def preprocess(self):
        if self.data is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        # Convert date columns safely
        self.data['TransactionDate'] = pd.to_datetime(self.data['TransactionDate'], errors='coerce')
        self.data['CustomerDOB'] = pd.to_datetime(self.data['CustomerDOB'], errors='coerce')
        
        # Handle missing values
        self.data['CustAccountBalance'] = self.data['CustAccountBalance'].fillna(0)
        self.data['TransactionAmount (INR)'] = self.data['TransactionAmount (INR)'].fillna(0)
        self.data['CustGender'] = self.data['CustGender'].fillna('Unknown')
        self.data['CustLocation'] = self.data['CustLocation'].fillna('Unknown')
        
        # Create features
        self.create_features()
        
        return self.data
    
    def create_features(self):
        # Time-based features
        self.data['TransactionHour'] = (self.data['TransactionTime'] // 3600).astype(int)
        self.data['DayOfWeek'] = self.data['TransactionDate'].dt.day_name()
        self.data['Month'] = self.data['TransactionDate'].dt.month_name()
        self.data['Year'] = self.data['TransactionDate'].dt.year
        
        # Transaction categories
        amount_bins = [0, 100, 500, 1000, 5000, 10000, 50000, float('inf')]
        amount_labels = ['Micro', 'Very Small', 'Small', 'Medium', 'Large', 'Very Large', 'Huge']
        self.data['TransactionCategory'] = pd.cut(
            self.data['TransactionAmount (INR)'],
            bins=amount_bins,
            labels=amount_labels
        )
        
        # Customer age (approximate)
        self.data['CustomerAge'] = (self.data['TransactionDate'] - self.data['CustomerDOB']).dt.days // 365
        
        # Balance categories
        balance_bins = [0, 1000, 5000, 10000, 50000, 100000, float('inf')]
        balance_labels = ['Very Low', 'Low', 'Medium', 'High', 'Very High', 'Extreme']
        self.data['BalanceCategory'] = pd.cut(
            self.data['CustAccountBalance'],
            bins=balance_bins,
            labels=balance_labels
        )
    
    def get_summary_stats(self):
        if self.data is None:
            return {}
            
        return {
            'total_transactions': len(self.data),
            'total_customers': self.data['CustomerID'].nunique(),
            'total_amount': self.data['TransactionAmount (INR)'].sum(),
            'date_range': {
                'start': self.data['TransactionDate'].min(),
                'end': self.data['TransactionDate'].max()
            },
            'locations_count': self.data['CustLocation'].nunique()
        }

# Singleton instance
preprocessor = DataPreprocessor('data/bank_transactions.csv')
