import math
from typing import Dict, Any
from backend.app.schemas.orbital import ConjunctionResult

def build_features(result: ConjunctionResult) -> Dict[str, Any]:
    """
    Builds a physics-derived feature vector from a ConjunctionResult.
    
    Features include:
    - miss_distance_km: minimum predicted separation
    - relative_velocity_km_s: relative speed at TCA
    - time_to_tca_seconds: seconds from analysis start to TCA
    - analysis_window_seconds: total analysis window duration
    """
    # Time to TCA from the start of the window
    time_to_tca = (result.tca - result.analysis_window_start).total_seconds()
    
    # Analysis window duration
    window_duration = (result.analysis_window_end - result.analysis_window_start).total_seconds()
    
    # Extract features
    features = {
        "miss_distance_km": result.miss_distance,
        "relative_velocity_km_s": result.relative_velocity,
        "time_to_tca_seconds": time_to_tca,
        "analysis_window_seconds": window_duration
    }
    
    return features
