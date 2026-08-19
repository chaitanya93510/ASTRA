import pytest
from datetime import datetime, timedelta
import numpy as np

from backend.app.schemas.orbital import OrbitalState, TLEModel
from simulation.schemas import UncertaintyModel, Maneuver, MonteCarloResult, ManeuverEvaluation
from simulation.engine import propagate_rk4
from simulation.monte_carlo import sample_uncertainty, apply_maneuver, run_monte_carlo
from simulation.maneuvers import generate_candidate_maneuvers, evaluate_and_recommend

@pytest.fixture
def nominal_state():
    return OrbitalState(
        object_id="TEST",
        epoch=datetime(2023, 1, 1, 12, 0, 0),
        position=[7000.0, 0.0, 0.0],
        velocity=[0.0, 7.5, 0.0],
        reference_frame="TEME"
    )

def test_rk4_propagation(nominal_state):
    # Propagate 60 seconds
    target = nominal_state.epoch + timedelta(seconds=60)
    new_state = propagate_rk4(nominal_state, target, step_seconds=10.0)
    
    assert new_state.epoch == target
    # Position should have moved primarily in Y direction
    assert new_state.position[1] > 0
    # Position should be approx 7000 in X, 7.5*60 = 450 in Y
    assert abs(new_state.position[0] - 7000.0) < 100.0
    assert abs(new_state.position[1] - 450.0) < 100.0

def test_monte_carlo_sampling(nominal_state):
    uncertainty = UncertaintyModel(position_sigma_km=1.0, velocity_sigma_km_s=0.01)
    samples1 = sample_uncertainty(nominal_state, uncertainty, count=100, seed=42)
    samples2 = sample_uncertainty(nominal_state, uncertainty, count=100, seed=42)
    
    assert len(samples1) == 100
    # Reproducibility check
    assert samples1[0].position == samples2[0].position
    
    # Check that they vary
    assert samples1[0].position != samples1[1].position

def test_maneuver_application(nominal_state):
    maneuver = Maneuver(
        maneuver_id="M1",
        object_id="TEST",
        execution_time=nominal_state.epoch,
        delta_v_vector=[0.0, 0.1, 0.0],
        delta_v_magnitude=0.1,
        description="Test"
    )
    
    new_state = apply_maneuver(nominal_state, maneuver)
    assert new_state.velocity[1] == nominal_state.velocity[1] + 0.1
    assert new_state.position == nominal_state.position

def test_maneuver_generation(nominal_state):
    maneuvers = generate_candidate_maneuvers("TEST", nominal_state.epoch, nominal_state.velocity)
    
    assert len(maneuvers) == 6 # 3 magnitudes * 2 directions (prograde, retrograde)
    assert maneuvers[0].delta_v_magnitude == 0.001
    assert "Prograde" in maneuvers[0].description
    # Velocity is purely in Y, so Prograde Delta V should be in Y
    assert maneuvers[0].delta_v_vector[1] > 0
    assert maneuvers[0].delta_v_vector[0] == 0

def test_optimizer_recommendation():
    baseline_mc = MonteCarloResult(
        sample_count=100, random_seed=42,
        nominal_miss_distance_km=2.0, mean_miss_distance_km=2.0, median_miss_distance_km=2.0,
        standard_deviation_km=0.1, minimum_miss_distance_km=1.8, maximum_miss_distance_km=2.2,
        percentile_1_km=1.9, percentile_5_km=1.9, percentile_50_km=2.0, percentile_95_km=2.1, percentile_99_km=2.2,
        threshold_exceedance_fraction=1.0
    )
    
    maneuver = Maneuver(maneuver_id="M1", object_id="TEST", execution_time=datetime.now(), delta_v_vector=[0.01,0,0], delta_v_magnitude=0.01, description="M1")
    
    # Maneuver 1 improves median miss to 6.0, safety (p5) to 5.5
    mc1 = MonteCarloResult(
        sample_count=100, random_seed=42,
        nominal_miss_distance_km=6.0, mean_miss_distance_km=6.0, median_miss_distance_km=6.0,
        standard_deviation_km=0.1, minimum_miss_distance_km=5.0, maximum_miss_distance_km=7.0,
        percentile_1_km=5.2, percentile_5_km=5.5, percentile_50_km=6.0, percentile_95_km=6.5, percentile_99_km=6.8,
        threshold_exceedance_fraction=0.0
    )
    
    eval1 = ManeuverEvaluation(
        maneuver=maneuver, post_maneuver_miss_distance_km=6.0, monte_carlo_stats=mc1, safety_score=0, risk_reduction_proxy=0
    )
    
    # Maneuver 2 has huge deltaV, better safety
    m2 = Maneuver(maneuver_id="M2", object_id="TEST", execution_time=datetime.now(), delta_v_vector=[1.0,0,0], delta_v_magnitude=1.0, description="M2")
    mc2 = MonteCarloResult(
        sample_count=100, random_seed=42,
        nominal_miss_distance_km=10.0, mean_miss_distance_km=10.0, median_miss_distance_km=10.0,
        standard_deviation_km=0.1, minimum_miss_distance_km=9.0, maximum_miss_distance_km=11.0,
        percentile_1_km=9.2, percentile_5_km=9.5, percentile_50_km=10.0, percentile_95_km=10.5, percentile_99_km=10.8,
        threshold_exceedance_fraction=0.0
    )
    eval2 = ManeuverEvaluation(
        maneuver=m2, post_maneuver_miss_distance_km=10.0, monte_carlo_stats=mc2, safety_score=0, risk_reduction_proxy=0
    )
    
    best = evaluate_and_recommend(baseline_mc, [eval1, eval2], min_acceptable_miss=5.0)
    
    # M1 score = (4.0 * 10) - (0.01 * 1000) - 0 = 40 - 10 = 30
    # M2 score = (8.0 * 10) - (1.0 * 1000) - 0 = 80 - 1000 = -920
    # M1 should win
    assert best.maneuver.maneuver_id == "M1"
    
    # Check rejection
    mc_reject = MonteCarloResult(
        sample_count=100, random_seed=42,
        nominal_miss_distance_km=4.0, mean_miss_distance_km=4.0, median_miss_distance_km=4.0,
        standard_deviation_km=0.1, minimum_miss_distance_km=3.0, maximum_miss_distance_km=5.0,
        percentile_1_km=3.2, percentile_5_km=3.5, percentile_50_km=4.0, percentile_95_km=4.5, percentile_99_km=4.8,
        threshold_exceedance_fraction=0.5
    )
    eval_reject = ManeuverEvaluation(
        maneuver=maneuver, post_maneuver_miss_distance_km=4.0, monte_carlo_stats=mc_reject, safety_score=0, risk_reduction_proxy=0
    )
    
    best_reject = evaluate_and_recommend(baseline_mc, [eval_reject], min_acceptable_miss=5.0)
    assert best_reject is None
    assert eval_reject.rejected == True
