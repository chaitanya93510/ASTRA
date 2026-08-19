from pydantic import BaseModel, Field
from typing import Dict, Any
from backend.app.schemas.orbital import ConjunctionResult

class CombinedRiskResponse(BaseModel):
    """
    Structured result combining deterministic physics and ML outputs.
    """
    physical_metrics: ConjunctionResult = Field(..., description="Deterministic physical measurements")
    pytorch: Dict[str, Any] = Field(..., description="Physics-informed trajectory predictions")
    tensorflow: Dict[str, Any] = Field(..., description="Prototype risk classification")
