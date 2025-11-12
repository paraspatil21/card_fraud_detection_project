import sys
import os

def main():
    print("Financial Fraud Detection System")
    print("=" * 40)
    
    from config import MODEL_PATH
    if not os.path.exists(MODEL_PATH):
        print("No trained model found. Training model...")
        from train_model import main as train_main
        train_main()
    else:
        print("Trained model found.")
    
    print("\nTo launch the web interface, run:")
    print("streamlit run app.py")

if __name__ == "__main__":
    main()
