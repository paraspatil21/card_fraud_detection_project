import os
from utils.file_finder import find_data_file

# Find data file automatically
DATA_PATH = find_data_file()

if DATA_PATH is None:
    print("❌ CRITICAL: No data file found!")
    print("Please ensure bank_transactions.csv is in one of these locations:")
    print("1. data/bank_transactions.csv")
    print("2. card_fraud_detection_project/data/bank_transactions.csv")
    print("3. The project root directory")
    exit(1)

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Model paths
MODEL_PATH = os.path.join(BASE_DIR, "models", "fraud_model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "models", "scaler.pkl")

# Model parameters
RANDOM_STATE = 42
TEST_SIZE = 0.2
VALIDATION_SIZE = 0.2

# Feature engineering parameters
TIME_WINDOWS = [1, 7, 30]
AMOUNT_THRESHOLDS = [1000, 5000, 10000, 50000]

# Fraud detection thresholds
FRAUD_PROBABILITY_THRESHOLD = 0.7
HIGH_RISK_THRESHOLD = 0.9

print(f"✅ Configuration loaded successfully!")
print(f"📁 Data file: {DATA_PATH}")
print(f"📁 Model directory: {os.path.dirname(MODEL_PATH)}")
