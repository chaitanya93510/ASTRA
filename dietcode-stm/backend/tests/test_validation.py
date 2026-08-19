import pytest
import math
from datetime import datetime, timezone, timedelta
from backend.app.schemas.orbital import TLEModel
from backend.app.services.propagation import propagate_tle
from backend.app.services.conjunction import analyze_conjunction
from simulation.monte_carlo import run_monte_carlo
from simulation.maneuvers import generate_candidate_maneuvers
from simulation.schemas import UncertaintyModel

ISS_LINE1 = "1 25544U 98067A   20316.41783333  .00000000  00000-0  00000-0 0  9997"
ISS_LINE2 = "2 25544  51.6430  92.5110 0005770 125.7580 345.5460 15.48970000 13350"
DEBRIS_LINE1 = "1 99999U 98067B   20316.41783333  .00000000  00000-0  00000-0 0  9997"
DEBRIS_LINE2 = "2 99999  51.6430  92.5110 0005770 125.7580 345.5560 15.48970000 13350"

def test_propagation_finiteness():
    tle = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="ISS")
    epoch = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    state = propagate_tle(tle, epoch)
    
    assert len(state.position) == 3
    assert len(state.velocity) == 3
    
    for val in state.position + state.velocity:
        assert math.isfinite(val), "State contains non-finite values"

def test_conjunction_bounds():
    tle_a = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="ISS")
    tle_b = TLEModel(line1=DEBRIS_LINE1, line2=DEBRIS_LINE2, object_id="Debris")
    start = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    end = datetime(2020, 11, 11, 13, 0, 0, tzinfo=timezone.utc)
    
    result = analyze_conjunction(tle_a, tle_b, start, end, coarse_step_sec=60.0, fine_step_sec=10.0)
    
    assert result.miss_distance >= 0.0
    assert result.relative_velocity >= 0.0
    assert start <= result.tca <= end

def test_monte_carlo_ordering():
    tle_a = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="ISS")
    tle_b = TLEModel(line1=DEBRIS_LINE1, line2=DEBRIS_LINE2, object_id="Debris")
    start = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=1)
    
    nominal_state_a = propagate_tle(tle_a, start)
    nominal_state_b = propagate_tle(tle_b, start)
    
    uncertainty = UncertaintyModel(
        position_sigma_km=2.0,
        velocity_sigma_km_s=0.01
    )
    
    mc = run_monte_carlo(
        nominal_state_a=nominal_state_a,
        nominal_state_b=nominal_state_b,
        analysis_start=start,
        analysis_end=end,
        uncertainty=uncertainty,
        maneuver=None,
        sample_count=20,
        seed=42
    )
    
    assert mc.percentile_1_km <= mc.percentile_5_km <= mc.percentile_50_km <= mc.percentile_95_km <= mc.percentile_99_km
    assert math.isfinite(mc.mean_miss_distance_km)

def test_monte_carlo_reproducibility():
    tle_a = TLEModel(line1=ISS_LINE1, line2=ISS_LINE2, object_id="ISS")
    tle_b = TLEModel(line1=DEBRIS_LINE1, line2=DEBRIS_LINE2, object_id="Debris")
    start = datetime(2020, 11, 11, 12, 0, 0, tzinfo=timezone.utc)
    end = start + timedelta(hours=1)
    
    nominal_state_a = propagate_tle(tle_a, start)
    nominal_state_b = propagate_tle(tle_b, start)
    uncertainty = UncertaintyModel(position_sigma_km=2.0, velocity_sigma_km_s=0.01)
    
    mc1 = run_monte_carlo(nominal_state_a, nominal_state_b, start, end, uncertainty, None, 20, 42)
    mc2 = run_monte_carlo(nominal_state_a, nominal_state_b, start, end, uncertainty, None, 20, 42)
    
    assert mc1.median_miss_distance_km == mc2.median_miss_distance_km
    assert mc1.percentile_5_km == mc2.percentile_5_km

def test_maneuver_finite():
    candidates = generate_candidate_maneuvers("ISS", datetime.utcnow(), [7.0, 0.0, 0.0])
    for m in candidates:
        assert len(m.delta_v_vector) == 3
        for val in m.delta_v_vector:
            assert math.isfinite(val)
