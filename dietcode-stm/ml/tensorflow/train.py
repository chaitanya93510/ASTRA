import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix
import joblib

from ml.tensorflow.model import build_risk_classifier

def train_model(data_path="data/synthetic_training_data.csv", model_dir="models/tensorflow", epochs=20):
    os.makedirs(model_dir, exist_ok=True)
    
    if not os.path.exists(data_path):
        print("No training data found.")
        return
        
    df = pd.read_csv(data_path)
    
    features = ["miss_distance_km", "relative_velocity_km_s", "time_to_tca_seconds", "analysis_window_seconds"]
    X = df[features].values
    
    # Map labels to integers
    label_map = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}
    y = df["risk_label"].map(label_map).values
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Save scaler
    scaler_path = os.path.join(model_dir, "scaler.pkl")
    joblib.dump(scaler, scaler_path)
    
    model = build_risk_classifier(input_dim=len(features), num_classes=4)
    
    print("Starting TensorFlow training...")
    model.fit(X_train_scaled, y_train, validation_split=0.2, epochs=epochs, batch_size=32)
    
    # Evaluate
    print("Evaluating TensorFlow model...")
    y_pred_prob = model.predict(X_test_scaled)
    y_pred = np.argmax(y_pred_prob, axis=1)
    
    print("Classification Report:")
    target_names = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    print(classification_report(y_test, y_pred, target_names=target_names))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Save model
    model_path = os.path.join(model_dir, "risk_model.keras")
    model.save(model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_model()
