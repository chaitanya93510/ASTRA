from fastapi import APIRouter, HTTPException
from datetime import datetime
from pydantic import BaseModel, Field
import logging

from backend.app.schemas.orbital import TLEModel, OrbitalState
from backend.app.services.propagation import propagate_tle

router = APIRouter()
logger = logging.getLogger(__name__)


class PropagationRequest(BaseModel):
    tle: TLEModel
    target_time: datetime = Field(..., description="Target time for propagation in UTC")


@router.post("/propagate", response_model=OrbitalState)
def propagate_orbit(request: PropagationRequest):
    """
    Propagate an orbital object to a target time using SGP4.
    """
    try:
        logger.info(
            f"Propagation requested - Object ID: {request.tle.object_id}, "
            f"Target time: {request.target_time}"
        )
        result = propagate_tle(request.tle, request.target_time)
        return result
    except Exception as e:
        logger.error(f"Propagation failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))
