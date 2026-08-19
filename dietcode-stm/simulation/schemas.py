from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class Maneuver(BaseModel):
    maneuver_id: str = Field(..., description="Unique ID for the maneuver")
    object_id: str = Field(..., description="Object executing the maneuver")
    execution_time: datetime = Field(..., description="Time of execution in UTC")
    delta_v_vector: List[float] = Field(..., min_length=3, max_length=3, description="Delta V vector [dvx, dvy, dvz] in km/s")
    delta_v_magnitude: float = Field(..., description="Magnitude of delta V in km/s")
    reference_frame: str = Field(default="TEME", description="Reference frame for Delta V")
    description: str = Field(..., description="Human-readable description of maneuver direction/size")

class UncertaintyModel(BaseModel):
    position_sigma_km: float = Field(..., description="Standard deviation for position uncertainty (km)")
    velocity_sigma_km_s: float = Field(..., description="Standard deviation for velocity uncertainty (km/s)")

class MonteCarloResult(BaseModel):
    sample_count: int
    random_seed: int
    nominal_miss_distance_km: float
    mean_miss_distance_km: float
    median_miss_distance_km: float
    standard_deviation_km: float
    minimum_miss_distance_km: float
    maximum_miss_distance_km: float
    percentile_1_km: float
    percentile_5_km: float
    percentile_50_km: float
    percentile_95_km: float
    percentile_99_km: float
    threshold_exceedance_fraction: float = Field(..., description="Fraction of simulations below safety threshold (unsafe)")
    
class ManeuverEvaluation(BaseModel):
    maneuver: Maneuver
    post_maneuver_miss_distance_km: float
    monte_carlo_stats: MonteCarloResult
    safety_score: float
    risk_reduction_proxy: float
    rejected: bool = False
    rejection_reason: Optional[str] = None
