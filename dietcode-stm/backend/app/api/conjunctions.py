from fastapi import APIRouter, HTTPException
from datetime import datetime
from pydantic import BaseModel, Field
import logging

from backend.app.schemas.orbital import TLEModel, ConjunctionResult
from backend.app.services.conjunction import analyze_conjunction

router = APIRouter()
logger = logging.getLogger(__name__)


class ConjunctionRequest(BaseModel):
    tle_a: TLEModel
    tle_b: TLEModel
    start_time: datetime = Field(..., description="Start of analysis window in UTC")
    end_time: datetime = Field(..., description="End of analysis window in UTC")


@router.post("/analyze", response_model=ConjunctionResult)
def analyze_conjunction_route(request: ConjunctionRequest):
    """
    Analyze conjunction between two orbital objects.
    """
    try:
        logger.info(
            f"Conjunction analysis requested - Object A: {request.tle_a.object_id}, "
            f"Object B: {request.tle_b.object_id}, "
            f"Window: {request.start_time} to {request.end_time}"
        )
        result = analyze_conjunction(
            tle_a=request.tle_a,
            tle_b=request.tle_b,
            start_time=request.start_time,
            end_time=request.end_time
        )
        return result
    except ValueError as ve:
        logger.error(f"Conjunction analysis validation error: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Conjunction analysis failed: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during conjunction analysis")
