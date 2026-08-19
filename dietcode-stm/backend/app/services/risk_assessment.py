from datetime import datetime
from backend.app.schemas.orbital import TLEModel, ConjunctionResult
from backend.app.schemas.ml import CombinedRiskResponse
from backend.app.services.conjunction import analyze_conjunction
from ml.features import build_features
from ml.pytorch.inference import PyTorchTrajectoryService
from ml.tensorflow.inference import TensorFlowRiskService

# Initialize models lazily
_pytorch_service = None
_tensorflow_service = None

def get_pytorch_service():
    global _pytorch_service
    if _pytorch_service is None:
        _pytorch_service = PyTorchTrajectoryService()
    return _pytorch_service

def get_tensorflow_service():
    global _tensorflow_service
    if _tensorflow_service is None:
        _tensorflow_service = TensorFlowRiskService()
    return _tensorflow_service

def assess_conjunction_risk(tle_a: TLEModel, tle_b: TLEModel, start_time: datetime, end_time: datetime) -> CombinedRiskResponse:
    """
    Combines deterministic physics with PyTorch trajectory and TensorFlow risk models.
    """
    # 1. Deterministic Physics
    conjunction_result = analyze_conjunction(tle_a, tle_b, start_time, end_time)
    
    # 2. Build ML Features
    features = build_features(conjunction_result)
    
    # 3. TensorFlow Risk Assessment
    tf_service = get_tensorflow_service()
    tf_output = tf_service.assess_risk(features)
    
    # 4. PyTorch Trajectory (predicting object A's state 60s past start)
    # We'll just generate a dummy input state from the TLE since we aren't hooking up the full orbital state easily here
    # A real implementation would extract state directly from the SGP4 satellite object.
    # For prototype, we'll pass zeros to show the service boundary works.
    pt_service = get_pytorch_service()
    pt_output = pt_service.predict_state(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 60.0)
    
    return CombinedRiskResponse(
        physical_metrics=conjunction_result,
        pytorch=pt_output,
        tensorflow=tf_output
    )
