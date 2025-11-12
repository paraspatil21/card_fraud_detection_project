import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from lightgbm import LGBMClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score, precision_recall_curve
from imblearn.over_sampling import SMOTE
import joblib
import warnings
warnings.filterwarnings('ignore')

class FraudDetectionModel:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_columns = []
        self.is_trained = False
    
    def train(self, X, y, model_type='lightgbm'):
        """Train the fraud detection model"""
        try:
            # Handle class imbalance using SMOTE
            smote = SMOTE(random_state=42)
            X_resampled, y_resampled = smote.fit_resample(X, y)
            
            # Split the data
            X_train, X_test, y_train, y_test = train_test_split(
                X_resampled, y_resampled, test_size=0.2, random_state=42, stratify=y_resampled
            )
            
            # Initialize model
            if model_type == 'lightgbm':
                self.model = LGBMClassifier(
                    n_estimators=100,
                    learning_rate=0.1,
                    max_depth=7,
                    random_state=42,
                    is_unbalance=True
                )
            elif model_type == 'random_forest':
                self.model = RandomForestClassifier(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42,
                    class_weight='balanced'
                )
            else:  # logistic regression
                self.model = LogisticRegression(
                    random_state=42,
                    class_weight='balanced',
                    max_iter=1000
                )
            
            # Train model
            self.model.fit(X_train, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test)
            y_pred_proba = self.model.predict_proba(X_test)[:, 1]
            
            # Calculate metrics
            auc_score = roc_auc_score(y_test, y_pred_proba)
            
            print(f"Model trained successfully!")
            print(f"AUC Score: {auc_score:.4f}")
            print("\nClassification Report:")
            print(classification_report(y_test, y_pred))
            
            self.is_trained = True
            return auc_score
            
        except Exception as e:
            print(f"Error training model: {str(e)}")
            return None
    
    def predict(self, X):
        """Make predictions on new data"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        predictions = self.model.predict(X)
        probabilities = self.model.predict_proba(X)[:, 1]
        
        return predictions, probabilities
    
    def predict_single_transaction(self, transaction_data):
        """Predict fraud probability for a single transaction"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        # Convert to DataFrame and ensure correct feature order
        transaction_df = pd.DataFrame([transaction_data])
        
        # Ensure all feature columns are present
        for col in self.feature_columns:
            if col not in transaction_df.columns:
                transaction_df[col] = 0
        
        transaction_df = transaction_df[self.feature_columns]
        
        # Make prediction
        prediction = self.model.predict(transaction_df)[0]
        probability = self.model.predict_proba(transaction_df)[0, 1]
        
        return prediction, probability
    
    def save_model(self, file_path):
        """Save the trained model"""
        if self.is_trained:
            joblib.dump({
                'model': self.model,
                'feature_columns': self.feature_columns
            }, file_path)
            print(f"Model saved to {file_path}")
        else:
            print("No trained model to save")
    
    def load_model(self, file_path):
        """Load a trained model"""
        try:
            loaded_data = joblib.load(file_path)
            self.model = loaded_data['model']
            self.feature_columns = loaded_data['feature_columns']
            self.is_trained = True
            print(f"Model loaded from {file_path}")
        except Exception as e:
            print(f"Error loading model: {str(e)}")

# Example usage
if __name__ == "__main__":
    # This would be used in training scripts
    from utils.data_preprocessor import DataPreprocessor
    
    # Initialize preprocessor
    preprocessor = DataPreprocessor()
    
    # Load and preprocess data
    df = preprocessor.load_and_preprocess('data/bank_transactions.csv')
    
    if df is not None:
        # Prepare training data
        X, y, feature_columns = preprocessor.prepare_training_data(df)
        
        # Initialize and train model
        model = FraudDetectionModel()
        model.feature_columns = feature_columns
        auc_score = model.train(X, y)
        
        # Save model
        model.save_model('models/fraud_model.pkl')