import os
import numpy as np
import tensorflow as tf
import joblib

class TensorFlowRiskService:
    def __init__(self, model_dir="models/tensorflow"):
        self.model_path = os.path.join(model_dir, "risk_model.keras")
        self.scaler_path = os.path.join(model_dir, "scaler.pkl")
        
        self.model = None
        self.scaler = None
        self.label_map_rev = {0: "LOW", 1: "MEDIUM", 2: "HIGH", 3: "CRITICAL"}
        
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            self.model = tf.keras.models.load_model(self.model_path)
            self.scaler = joblib.load(self.scaler_path)
            
    def assess_risk(self, features: dict) -> dict:
        """
        Assesses the risk class from physics-derived features.
        """
        if self.model is None or self.scaler is None:
            return {"risk_class": "UNKNOWN", "confidence": 0.0, "error": "Model not loaded"}
            
        feature_vector = np.array([[
            features.get("miss_distance_km", 0.0),
            features.get("relative_velocity_km_s", 0.0),
            features.get("time_to_tca_seconds", 0.0),
            features.get("analysis_window_seconds", 0.0)
        ]])
        
        scaled_features = self.scaler.transform(feature_vector)
        
        preds = self.model.predict(scaled_features, verbose=0)[0]
        class_idx = np.argmax(preds)
        confidence = float(preds[class_idx])
        
        return {
            "risk_class": self.label_map_rev[class_idx],
            "confidence": confidence
        }
