import os

# Configuration with correct data path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = r"C:\Users\paras\Desktop\card_fraud_detection_project\data\bank_transactions.csv"
MODEL_PATH = os.path.join(BASE_DIR, "models", "fraud_model.pkl")
SCALER_PATH = os.path.join(BASE_DIR, "models", "scaler.pkl")

print(f"Configuration loaded:")
print(f"Data path: {DATA_PATH}")
print(f"Data exists: {os.path.exists(DATA_PATH)}")
