import numpy as np
from typing import List, Optional
from datetime import datetime, timedelta
import math
import copy

from backend.app.schemas.orbital import OrbitalState, TLEModel
from backend.app.services.propagation import propagate_sequence
from simulation.schemas import UncertaintyModel, Maneuver, MonteCarloResult
from simulation.engine import propagate_rk4

def sample_uncertainty(nominal_state: OrbitalState, model: UncertaintyModel, count: int, seed: int) -> List[OrbitalState]:
    """
    Generates N perturbed states based on a Gaussian uncertainty model.
    """
    rng = np.random.default_rng(seed)
    
    samples = []
    nom_pos = np.array(nominal_state.position)
    nom_vel = np.array(nominal_state.velocity)
    
    for _ in range(count):
        d_pos = rng.normal(0, model.position_sigma_km, 3)
        d_vel = rng.normal(0, model.velocity_sigma_km_s, 3)
        
        samples.append(OrbitalState(
            object_id=nominal_state.object_id,
            epoch=nominal_state.epoch,
            position=(nom_pos + d_pos).tolist(),
            velocity=(nom_vel + d_vel).tolist(),
            reference_frame=nominal_state.reference_frame
        ))
    return samples

def apply_maneuver(state: OrbitalState, maneuver: Maneuver) -> OrbitalState:
    """
    Applies a Delta V maneuver to an OrbitalState.
    """
    new_vel = np.array(state.velocity) + np.array(maneuver.delta_v_vector)
    return OrbitalState(
        object_id=state.object_id,
        epoch=state.epoch,
        position=state.position,
        velocity=new_vel.tolist(),
        reference_frame=state.reference_frame
    )

def _find_miss_distance_rk4(state_a: OrbitalState, state_b: OrbitalState, start_time: datetime, end_time: datetime, step_sec: float = 10.0) -> float:
    """
    A simplified conjunction loop that propagates a numerically derived state_a and a TLE state_b (or both numerically)
    For this simulation, we'll propagate state_a via RK4, and assume state_b is also an OrbitalState starting at start_time.
    """
    current_time = start_time
    min_dist = float('inf')
    
    # We step them forward synchronously
    a_curr = state_a
    b_curr = state_b
    
    while current_time <= end_time:
        pos_a = np.array(a_curr.position)
        pos_b = np.array(b_curr.position)
        dist = np.linalg.norm(pos_a - pos_b)
        
        if dist < min_dist:
            min_dist = dist
            
        current_time += timedelta(seconds=step_sec)
        if current_time <= end_time:
            a_curr = propagate_rk4(a_curr, current_time, step_seconds=step_sec)
            b_curr = propagate_rk4(b_curr, current_time, step_seconds=step_sec)
            
    return float(min_dist)

def run_monte_carlo(
    nominal_state_a: OrbitalState, 
    nominal_state_b: OrbitalState, 
    analysis_start: datetime, 
    analysis_end: datetime,
    uncertainty: UncertaintyModel, 
    maneuver: Optional[Maneuver], 
    sample_count: int, 
    seed: int,
    safety_threshold_km: float = 5.0
) -> MonteCarloResult:
    """
    Executes Monte Carlo simulation over the conjunction window.
    """
    # Sample uncertainty at the nominal state epoch
    samples_a = sample_uncertainty(nominal_state_a, uncertainty, sample_count, seed)
    
    # We assume object B has no uncertainty for this prototype to simplify, or sample it too.
    # For now, deterministic B.
    
    miss_distances = []
    
    for state_a in samples_a:
        # 1. Apply maneuver if present
        if maneuver:
            # We assume maneuver execution time is the same as the nominal_state_a epoch for simplicity.
            # If it's different, we would RK4 propagate to execution time, apply dv, then continue.
            if abs((state_a.epoch - maneuver.execution_time).total_seconds()) > 1.0:
                state_a = propagate_rk4(state_a, maneuver.execution_time)
            
            state_a = apply_maneuver(state_a, maneuver)
            
        # 2. Propagate to analysis_start
        if state_a.epoch < analysis_start:
            state_a = propagate_rk4(state_a, analysis_start)
            
        state_b = nominal_state_b
        if state_b.epoch < analysis_start:
            state_b = propagate_rk4(state_b, analysis_start)
            
        # 3. Find TCA/Miss distance in window
        dist = _find_miss_distance_rk4(state_a, state_b, analysis_start, analysis_end, step_sec=30.0)
        miss_distances.append(dist)
        
    miss_distances = np.array(miss_distances)
    
    # Calculate stats
    nominal_miss = float(np.mean(miss_distances)) # fallback
    if sample_count > 0:
        mean_miss = float(np.mean(miss_distances))
        median_miss = float(np.median(miss_distances))
        std_miss = float(np.std(miss_distances))
        min_miss = float(np.min(miss_distances))
        max_miss = float(np.max(miss_distances))
        p1 = float(np.percentile(miss_distances, 1))
        p5 = float(np.percentile(miss_distances, 5))
        p50 = float(np.percentile(miss_distances, 50))
        p95 = float(np.percentile(miss_distances, 95))
        p99 = float(np.percentile(miss_distances, 99))
        unsafe_frac = float(np.sum(miss_distances < safety_threshold_km) / sample_count)
    else:
        mean_miss = median_miss = std_miss = min_miss = max_miss = p1 = p5 = p50 = p95 = p99 = unsafe_frac = 0.0

    return MonteCarloResult(
        sample_count=sample_count,
        random_seed=seed,
        nominal_miss_distance_km=nominal_miss,
        mean_miss_distance_km=mean_miss,
        median_miss_distance_km=median_miss,
        standard_deviation_km=std_miss,
        minimum_miss_distance_km=min_miss,
        maximum_miss_distance_km=max_miss,
        percentile_1_km=p1,
        percentile_5_km=p5,
        percentile_50_km=p50,
        percentile_95_km=p95,
        percentile_99_km=p99,
        threshold_exceedance_fraction=unsafe_frac
    )
