from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import os
import json
from datetime import datetime

from backend.app.config import settings
from backend.app.providers.orbital_data import SpaceTrackProvider, LocalDataProvider

router = APIRouter()

class DataSourceStatus(BaseModel):
    mode: str
    provider: str
    retrieved_at: str
    object_count: int
    status: str

@router.get("/status", response_model=DataSourceStatus)
def get_data_source_status():
    """Returns the status of the currently configured data source."""
    
    if settings.orbital_data_mode == "live":
        provider_name = "Space-Track"
        cache_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'live_orbitals.json'))
        if not settings.space_track_username or not settings.space_track_password:
            return DataSourceStatus(
                mode="LIVE",
                provider=provider_name,
                retrieved_at="N/A",
                object_count=0,
                status="ERROR: Space-Track credentials are not configured."
            )
    else:
        provider_name = "Synthetic Orbital Dataset"
        cache_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'demo_orbitals.json'))

    # Read basic cache info
    if os.path.exists(cache_path):
        mtime = os.path.getmtime(cache_path)
        retrieved_at = datetime.utcfromtimestamp(mtime).isoformat() + "Z"
        try:
            with open(cache_path, "r") as f:
                data = json.load(f)
                count = len(data)
        except Exception:
            count = 0
        status = "CONNECTED" if settings.orbital_data_mode == "live" else "READY"
    else:
        retrieved_at = "N/A"
        count = 0
        status = "WAITING FOR REFRESH"
        
    return DataSourceStatus(
        mode=settings.orbital_data_mode.upper(),
        provider=provider_name,
        retrieved_at=retrieved_at,
        object_count=count,
        status=status
    )

@router.post("/refresh")
def refresh_data_source():
    """Forces a refresh of the orbital data source."""
    if settings.orbital_data_mode != "live":
        return {"message": "Refresh ignored. Currently in DEMO mode."}
        
    try:
        provider = SpaceTrackProvider(
            username=settings.space_track_username, 
            password=settings.space_track_password
        )
        records = provider.fetch_data()
        return {
            "message": "Orbital data refreshed successfully",
            "retrieved": len(records)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
