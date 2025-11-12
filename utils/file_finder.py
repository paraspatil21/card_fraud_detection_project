import os
import glob

def find_data_file():
    \"\"\"Automatically find the bank_transactions.csv file\"\"\"
    # List of possible locations
    possible_locations = [
        # Your current structure
        r"C:\Users\paras\Desktop\card_fraud_detection_project\data\bank_transactions.csv",
        r"C:\Users\paras\Desktop\card_fraud_detection_project\card_fraud_detection_project\data\bank_transactions.csv",
        
        # Relative paths
        os.path.join(os.path.dirname(__file__), "..", "data", "bank_transactions.csv"),
        os.path.join(os.path.dirname(__file__), "..", "..", "data", "bank_transactions.csv"),
        os.path.join(os.path.dirname(__file__), "..", "card_fraud_detection_project", "data", "bank_transactions.csv"),
        
        # Search in current directory and parents
        "data/bank_transactions.csv",
        "./data/bank_transactions.csv",
        "../data/bank_transactions.csv",
    ]
    
    # Also search recursively in the project directory
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for root, dirs, files in os.walk(project_dir):
        if "bank_transactions.csv" in files:
            found_path = os.path.join(root, "bank_transactions.csv")
            possible_locations.append(found_path)
    
    # Check all possible locations
    for location in possible_locations:
        abs_path = os.path.abspath(location)
        if os.path.exists(abs_path):
            print(f"✓ Found data file at: {abs_path}")
            return abs_path
    
    # If not found, show available files
    print("❌ Data file not found. Searching for CSV files...")
    csv_files = []
    for root, dirs, files in os.walk(project_dir):
        for file in files:
            if file.endswith('.csv'):
                csv_files.append(os.path.join(root, file))
    
    if csv_files:
        print("Available CSV files:")
        for csv_file in csv_files:
            print(f"  - {csv_file}")
    
    return None

if __name__ == "__main__":
    path = find_data_file()
    if path:
        print(f"Data file location: {path}")
    else:
        print("No data file found.")
