import pytest
from datetime import datetime, timedelta
import torch
import tensorflow as tf

from ml.features import build_features
from backend.app.schemas.orbital import ConjunctionResult
from ml.pytorch.model import PhysicsInformedTrajectoryModel
from ml.tensorflow.model import build_risk_classifier

def test_feature_builder():
    """Verify features exist and units are correct."""
    start_t = datetime(2021, 1, 1)
    end_t = start_t + timedelta(hours=2)
    tca = start_t + timedelta(hours=1)
    
    result = ConjunctionResult(
        object_a="ObjA",
        object_b="ObjB",
        tca=tca,
        miss_distance=4.5,
        relative_velocity=12.3,
        analysis_window_start=start_t,
        analysis_window_end=end_t
    )
    
    features = build_features(result)
    
    assert "miss_distance_km" in features
    assert features["miss_distance_km"] == 4.5
    assert features["relative_velocity_km_s"] == 12.3
    assert features["time_to_tca_seconds"] == 3600.0
    assert features["analysis_window_seconds"] == 7200.0

def test_pytorch_model():
    """Verify PyTorch model initializes and forward pass works."""
    model = PhysicsInformedTrajectoryModel()
    # Batch size 2, 7 features
    x = torch.zeros(2, 7)
    y = model(x)
    assert y.shape == (2, 6)

def test_tensorflow_model():
    """Verify TensorFlow model initializes, forward pass works, and probabilities sum to 1."""
    model = build_risk_classifier()
    x = tf.zeros((2, 4))
    y = model(x)
    
    assert y.shape == (2, 4)
    # Probabilities should sum to approximately 1 for each item in batch
    sums = tf.reduce_sum(y, axis=1).numpy()
    for s in sums:
        assert abs(s - 1.0) < 1e-5
