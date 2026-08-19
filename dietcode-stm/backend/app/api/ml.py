from fastapi import APIRouter, HTTPException
from datetime import datetime
from pydantic import BaseModel
from backend.app.schemas.orbital import TLEModel
from backend.app.schemas.ml import CombinedRiskResponse
from backend.app.services.risk_assessment import assess_conjunction_risk

router = APIRouter()

class MLRiskRequest(BaseModel):
    tle_a: TLEModel
    tle_b: TLEModel
    start_time: datetime
    end_time: datetime

@router.post("/risk", response_model=CombinedRiskResponse)
def analyze_ml_risk(request: MLRiskRequest):
    """
    Evaluates conjunction risk using both deterministic physics and Machine Learning models.
    """
    try:
        return assess_conjunction_risk(
            request.tle_a, 
            request.tle_b, 
            request.start_time, 
            request.end_time
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
