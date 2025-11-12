import os

class Config:
    DATA_PATH = 'data/bank_transactions.csv'
    MODEL_PATH = 'models/fraud_model.pkl'
    SCALER_PATH = 'models/scaler.pkl'
    
    # Performance settings
    CACHE_TTL = 300  # 5 minutes
    SAMPLE_SIZE = 1000
    CHUNK_SIZE = 10000
    
    # Dashboard settings
    DEFAULT_DATE_RANGE_DAYS = 365
    
    # Chart colors
    COLORS = {
        'primary': '#00ff41',
        'secondary': '#0080ff',
        'accent': '#ff0080',
        'warning': '#ffeb3b'
    }

config = Config()
