from fastapi import APIRouter, HTTPException
from typing import List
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

@router.get("/catalog-state", response_model=List[OrbitalState])
def get_catalog_state():
    """
    Returns a snapshot of the current orbital environment for visualization.
    Reads the configured data source, selects a subset of objects, and propagates
    them to the current UTC time.
    """
    from backend.app.config import settings
    import os
    import json
    
    mode = settings.orbital_data_mode.lower()
    if mode == "live":
        data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'live_orbitals.json'))
    else:
        data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'demo_orbitals.json'))
        
    if not os.path.exists(data_path):
        return []
        
    try:
        with open(data_path, "r") as f:
            raw_data = json.load(f)
            
        # Limit to 200 objects for performance
        subset = raw_data[:200]
        
        current_time = datetime.utcnow()
        states = []
        for obj in subset:
            if "tle_line_1" in obj and "tle_line_2" in obj and "object_id" in obj:
                try:
                    tle = TLEModel(
                        line1=obj["tle_line_1"],
                        line2=obj["tle_line_2"],
                        object_id=obj["object_id"]
                    )
                    state = propagate_tle(tle, current_time)
                    states.append(state)
                except Exception:
                    continue # Skip invalid TLEs or propagation errors
                    
        return states
    except Exception as e:
        logger.error(f"Failed to fetch catalog state: {e}")
        return []
