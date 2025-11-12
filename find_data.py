import os
import glob

def find_all_csv_files():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"Searching in: {project_dir}")
    print("=" * 50)
    
    csv_files = []
    for root, dirs, files in os.walk(project_dir):
        for file in files:
            if file.endswith('.csv'):
                full_path = os.path.join(root, file)
                csv_files.append(full_path)
                print(f"CSV File: {file}")
                print(f"Location: {full_path}")
                print(f"Size: {os.path.getsize(full_path) / (1024*1024):.2f} MB")
                print()
    
    return csv_files

def check_data_locations():
    common_locations = [
        "data/bank_transactions.csv",
        "./data/bank_transactions.csv", 
        "../data/bank_transactions.csv",
        "card_fraud_detection_project/data/bank_transactions.csv",
        "./card_fraud_detection_project/data/bank_transactions.csv",
        r"C:\Users\paras\Desktop\card_fraud_detection_project\data\bank_transactions.csv",
        r"C:\Users\paras\Desktop\card_fraud_detection_project\card_fraud_detection_project\data\bank_transactions.csv",
    ]
    
    print("Checking common data locations:")
    print("=" * 50)
    
    found = False
    for location in common_locations:
        abs_path = os.path.abspath(location)
        exists = os.path.exists(abs_path)
        status = "FOUND" if exists else "NOT FOUND"
        print(f"{status}: {abs_path}")
        if exists:
            found = True
            file_size = os.path.getsize(abs_path) / (1024*1024)
            print(f"     Size: {file_size:.2f} MB")
    
    return found

if __name__ == "__main__":
    print("DATA FILE DIAGNOSTIC TOOL")
    print("=" * 60)
    
    found_in_common = check_data_locations()
    
    print("\n" + "=" * 60)
    print("ALL CSV FILES IN PROJECT:")
    print("=" * 60)
    
    all_csv_files = find_all_csv_files()
    
    if all_csv_files:
        print(f"Found {len(all_csv_files)} CSV file(s) in project")
        print("\nSUGGESTION: Copy your data file to: data/bank_transactions.csv")
    else:
        print("No CSV files found in the project directory")
        print("\nPlease download the bank_transactions.csv file and place it in:")
        print("   data/bank_transactions.csv")
