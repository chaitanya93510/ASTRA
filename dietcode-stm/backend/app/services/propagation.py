from typing import List
from datetime import datetime, timedelta
from sgp4.api import Satrec
import numpy as np

from backend.app.schemas.orbital import OrbitalState, TLEModel


def propagate_tle(tle: TLEModel, target_time: datetime) -> OrbitalState:
    """
    Propagates a TLE to a target timestamp using the SGP4 algorithm.
    
    Returns the state in the TEME (True Equator Mean Equinox) reference frame.
    SGP4 is an analytical propagator and provides a fast approximation suitable
    for conjunction analysis in this prototype.
    """
    satrec = Satrec.twoline2rv(tle.line1, tle.line2)
    
    # sgp4 requires jd and fr (Julian date integer part and fractional part)
    # We can use jday directly from the api, or just use sgp4's internal datetime support if available.
    # sgp4.api does not have a direct datetime method in basic Satrec, but we can compute jd, fr
    # A standard way in sgp4 is to use the jday function.
    from sgp4.api import jday
    
    jd, fr = jday(
        target_time.year, 
        target_time.month, 
        target_time.day, 
        target_time.hour, 
        target_time.minute, 
        target_time.second + target_time.microsecond / 1_000_000.0
    )
    
    e, r, v = satrec.sgp4(jd, fr)
    
    if e != 0:
        raise ValueError(f"SGP4 propagation error code: {e}")
        
    return OrbitalState(
        object_id=tle.object_id or "unknown",
        epoch=target_time,
        position=list(r),  # km
        velocity=list(v),  # km/s
        reference_frame="TEME"
    )

def propagate_sequence(tle: TLEModel, start_time: datetime, end_time: datetime, step_seconds: float) -> List[OrbitalState]:
    """
    Propagates a TLE over a sequence of times.
    """
    states = []
    current_time = start_time
    step = timedelta(seconds=step_seconds)
    
    while current_time <= end_time:
        states.append(propagate_tle(tle, current_time))
        current_time += step
        
    return states
