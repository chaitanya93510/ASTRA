from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, model_validator


class SpaceObject(BaseModel):
    """
    Metadata about a space object.
    """
    object_id: str = Field(..., description="Unique identifier (e.g., NORAD catalog ID)")
    name: str = Field(..., description="Name of the object")
    object_type: Optional[str] = Field(None, description="Type of object (e.g., PAYLOAD, DEBRIS)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional properties")


class OrbitalState(BaseModel):
    """
    Represents the state of an orbital object at a specific epoch.
    """
    object_id: str = Field(..., description="Unique identifier of the object")
    epoch: datetime = Field(..., description="Timestamp of the state in UTC")
    position: List[float] = Field(..., min_length=3, max_length=3, description="Position vector [x, y, z] in kilometers")
    velocity: List[float] = Field(..., min_length=3, max_length=3, description="Velocity vector [vx, vy, vz] in kilometers / second")
    reference_frame: str = Field(default="TEME", description="Coordinate reference frame (e.g., TEME for SGP4)")


class TLEModel(BaseModel):
    """
    Two-Line Element set representation.
    """
    line1: str = Field(..., description="First line of the TLE")
    line2: str = Field(..., description="Second line of the TLE")
    object_id: Optional[str] = Field(None, description="Associated object ID if known")
    
    @model_validator(mode='after')
    def validate_tle_structure(self) -> 'TLEModel':
        """
        Validates the basic structural integrity of the TLE lines.
        """
        if len(self.line1) != 69 or len(self.line2) != 69:
            raise ValueError("TLE lines must be exactly 69 characters long.")
        if not self.line1.startswith("1 ") or not self.line2.startswith("2 "):
            raise ValueError("TLE lines must start with '1 ' and '2 ' respectively.")
        # Basic validation complete
        return self


class ConjunctionResult(BaseModel):
    """
    Result of a two-object conjunction analysis.
    """
    object_a: str = Field(..., description="ID of the primary object")
    object_b: str = Field(..., description="ID of the secondary object")
    tca: datetime = Field(..., description="Time of Closest Approach in UTC")
    miss_distance: float = Field(..., description="Minimum distance at TCA in kilometers")
    relative_velocity: float = Field(..., description="Relative speed at TCA in kilometers / second")
    analysis_window_start: datetime = Field(..., description="Start of the analysis window in UTC")
    analysis_window_end: datetime = Field(..., description="End of the analysis window in UTC")
