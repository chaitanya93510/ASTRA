import pytest
from datetime import datetime, timezone, timedelta
from backend.app.services.propagation import propagate_tle
from backend.app.schemas.orbital import OrbitalState, TLEModel
from pydantic import ValidationError

def test_sgp4_invalid_tle():
    """Verify that propagating an invalid TLE raises an exception or returns a safe error state."""
    target_time = datetime(2023, 10, 2, 12, 30, 0, tzinfo=timezone.utc)
    
    with pytest.raises((Exception, ValidationError)):
        invalid_tle = TLEModel(
            object_id="INVALID_123",
            name="BAD_SAT",
            line1="1 25544U 98067A   23275.52083333 -.00000000  00000-0 -11606-4 0  0000",
            # line2 has incorrect length and checksum for testing
            line2="2 25544  51.6400" 
        )
        # We expect a failure during propagation or initialization of a malformed TLE
        state = propagate_tle(invalid_tle, target_time)
        if state is None:
            raise ValueError("Propagation failed safely.")

def test_monte_carlo_zero_samples():
    """Verify that Monte Carlo simulator handles 0 samples gracefully."""
    from simulation.schemas import UncertaintyModel
    from simulation.monte_carlo import run_monte_carlo
    from backend.app.schemas.orbital import OrbitalState
    
    uncertainty = UncertaintyModel(position_sigma_km=5.0, velocity_sigma_km_s=0.01)
    
    nominal_a = OrbitalState(object_id="A", epoch=datetime(2021, 10, 1, tzinfo=timezone.utc), position=[0,0,0], velocity=[7,0,0], reference_frame="TEME")
    nominal_b = OrbitalState(object_id="B", epoch=datetime(2021, 10, 1, tzinfo=timezone.utc), position=[0,10,0], velocity=[7,0,0], reference_frame="TEME")
    
    tca = datetime(2021, 10, 1, 22, 21, 17, tzinfo=timezone.utc)
    
    # Expect a fallback to nominal if samples is 0, or an explicit ValueError
    try:
        results = run_monte_carlo(
            nominal_state_a=nominal_a,
            nominal_state_b=nominal_b,
            analysis_start=tca - timedelta(seconds=60),
            analysis_end=tca + timedelta(seconds=60),
            uncertainty=uncertainty,
            maneuver=None,
            sample_count=0,
            seed=42
        )
        assert results is not None
        assert results.percentile_50_km == 0.0
    except ValueError:
        pass # Also acceptable if explicitly rejected

def test_maneuver_zero_dv():
    """Verify maneuver simulation with 0.0 thrust vector doesn't crash."""
    from simulation.monte_carlo import apply_maneuver
    from simulation.schemas import Maneuver
    
    nominal_a = OrbitalState(object_id="A", epoch=datetime(2021, 10, 1, tzinfo=timezone.utc), position=[0,0,0], velocity=[7,0,0], reference_frame="TEME")
    
    burn_time = datetime(2021, 10, 1, 21, 21, 17, tzinfo=timezone.utc)
    
    candidate = Maneuver(
        maneuver_id="zero-burn",
        object_id="A",
        execution_time=burn_time,
        delta_v_vector=[0.0, 0.0, 0.0],
        delta_v_magnitude=0.0,
        description="Zero maneuver"
    )
    
    new_state = apply_maneuver(nominal_a, candidate)
    assert new_state is not None
    assert len(new_state.position) == 3
    assert len(new_state.velocity) == 3
