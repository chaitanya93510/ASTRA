from datetime import datetime, timedelta
import numpy as np

from backend.app.schemas.orbital import TLEModel, ConjunctionResult
from backend.app.services.propagation import propagate_sequence, propagate_tle


def analyze_conjunction(
    tle_a: TLEModel, 
    tle_b: TLEModel, 
    start_time: datetime, 
    end_time: datetime, 
    coarse_step_sec: float = 60.0,
    fine_step_sec: float = 1.0
) -> ConjunctionResult:
    """
    Analyzes the conjunction between two objects within a specified window.
    
    1. Performs coarse temporal sampling.
    2. Identifies the region of minimum distance.
    3. Refines the search around the minimum to calculate TCA.
    4. Calculates miss distance and relative velocity at TCA.
    """
    if start_time >= end_time:
        raise ValueError("start_time must be strictly before end_time")
        
    # 1. Coarse search
    states_a_coarse = propagate_sequence(tle_a, start_time, end_time, coarse_step_sec)
    states_b_coarse = propagate_sequence(tle_b, start_time, end_time, coarse_step_sec)
    
    distances_coarse = []
    for sa, sb in zip(states_a_coarse, states_b_coarse):
        pos_a = np.array(sa.position)
        pos_b = np.array(sb.position)
        dist = np.linalg.norm(pos_a - pos_b)
        distances_coarse.append(dist)
        
    min_coarse_idx = np.argmin(distances_coarse)
    min_coarse_time = states_a_coarse[min_coarse_idx].epoch
    
    # 2. Refine search around minimum
    # Look one coarse step backwards and forwards
    refine_start = max(start_time, min_coarse_time - timedelta(seconds=coarse_step_sec))
    refine_end = min(end_time, min_coarse_time + timedelta(seconds=coarse_step_sec))
    
    states_a_fine = propagate_sequence(tle_a, refine_start, refine_end, fine_step_sec)
    states_b_fine = propagate_sequence(tle_b, refine_start, refine_end, fine_step_sec)
    
    distances_fine = []
    for sa, sb in zip(states_a_fine, states_b_fine):
        pos_a = np.array(sa.position)
        pos_b = np.array(sb.position)
        dist = np.linalg.norm(pos_a - pos_b)
        distances_fine.append(dist)
        
    min_fine_idx = np.argmin(distances_fine)
    tca_state_a = states_a_fine[min_fine_idx]
    tca_state_b = states_b_fine[min_fine_idx]
    
    miss_distance = float(distances_fine[min_fine_idx])
    tca = tca_state_a.epoch
    
    # 3. Calculate relative velocity at TCA
    vel_a = np.array(tca_state_a.velocity)
    vel_b = np.array(tca_state_b.velocity)
    relative_velocity = float(np.linalg.norm(vel_a - vel_b))
    
    return ConjunctionResult(
        object_a=tle_a.object_id or "Object A",
        object_b=tle_b.object_id or "Object B",
        tca=tca,
        miss_distance=miss_distance,
        relative_velocity=relative_velocity,
        analysis_window_start=start_time,
        analysis_window_end=end_time
    )
