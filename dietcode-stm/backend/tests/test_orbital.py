import pytest
from datetime import datetime, timezone
from backend.app.schemas.orbital import TLEModel
from backend.app.services.propagation import propagate_tle, propagate_sequence

# Example valid ISS TLE
ISS_LINE1 = "1 25544U 98067A   20316.41783333  .00000000  00000-0  00000-0 0  9997"
ISS_LINE2 = "2 25544  51.6430  92.5110 0005770 125.7580 345.5460 15.48970000 13350"

def test_tle_validation_valid():
    tle = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="25544")
    assert tle.object_id == "25544"

def test_tle_validation_invalid_length():
    with pytest.raises(ValueError):
        TLEModel(line1=ISS_LINE1 + " ", line2=ISS_LINE2)

def test_tle_validation_invalid_prefix():
    with pytest.raises(ValueError):
        TLEModel(line1="0 " + ISS_LINE1[2:], line2=ISS_LINE2)

def test_propagate_tle():
    tle = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="25544")
    target_time = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    
    state = propagate_tle(tle, target_time)
    
    assert state.object_id == "25544"
    assert state.epoch == target_time
    assert state.reference_frame == "TEME"
    assert len(state.position) == 3
    assert len(state.velocity) == 3

def test_propagate_determinism():
    tle = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="25544")
    target_time = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    
    state1 = propagate_tle(tle, target_time)
    state2 = propagate_tle(tle, target_time)
    
    # Check that position and velocity are exactly the same
    for p1, p2 in zip(state1.position, state2.position):
        assert abs(p1 - p2) < 1e-9
    for v1, v2 in zip(state1.velocity, state2.velocity):
        assert abs(v1 - v2) < 1e-9

def test_propagate_sequence():
    tle = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="25544")
    start_time = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    end_time = datetime(2020, 11, 11, 12, 5, 0, tzinfo=timezone.utc)
    
    states = propagate_sequence(tle, start_time, end_time, step_seconds=60.0)
    
    assert len(states) == 6  # 0, 1, 2, 3, 4, 5 mins -> 6 states
    assert states[-1].epoch == end_time
