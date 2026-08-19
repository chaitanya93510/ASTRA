import numpy as np
from typing import List, Optional
from datetime import datetime
from simulation.schemas import Maneuver, MonteCarloResult, ManeuverEvaluation

def generate_candidate_maneuvers(object_id: str, execution_time: datetime, current_velocity: List[float]) -> List[Maneuver]:
    """
    Generates physically motivated candidate Delta V vectors based on the current velocity vector.
    Magnitudes are configurable proxies.
    """
    v_vec = np.array(current_velocity)
    v_mag = np.linalg.norm(v_vec)
    
    if v_mag == 0:
        along_track = np.array([1.0, 0.0, 0.0])
    else:
        along_track = v_vec / v_mag
        
    candidates = []
    
    # Define magnitudes: small (0.001 km/s), medium (0.01 km/s), large (0.05 km/s)
    magnitudes = {
        "small": 0.001,
        "medium": 0.010,
        "large": 0.050
    }
    
    idx = 1
    for label, mag in magnitudes.items():
        # Prograde (along-track)
        dv = (along_track * mag).tolist()
        candidates.append(Maneuver(
            maneuver_id=f"M{idx}",
            object_id=object_id,
            execution_time=execution_time,
            delta_v_vector=dv,
            delta_v_magnitude=mag,
            description=f"Prograde {label} ({mag} km/s)"
        ))
        idx += 1
        
        # Retrograde (anti-along-track)
        dv_retro = (-along_track * mag).tolist()
        candidates.append(Maneuver(
            maneuver_id=f"M{idx}",
            object_id=object_id,
            execution_time=execution_time,
            delta_v_vector=dv_retro,
            delta_v_magnitude=mag,
            description=f"Retrograde {label} ({mag} km/s)"
        ))
        idx += 1
        
    return candidates

def evaluate_and_recommend(baseline_mc: MonteCarloResult, evaluations: List[ManeuverEvaluation], min_acceptable_miss: float = 5.0) -> Optional[ManeuverEvaluation]:
    """
    Scores candidates and selects the best recommendation.
    Score balances Safety Improvement and Fuel Cost (Delta V magnitude).
    Hard constraints reject maneuvers that don't meet min_acceptable_miss at the 5th percentile.
    """
    best_eval = None
    best_score = -float('inf')
    
    for ev in evaluations:
        stats = ev.monte_carlo_stats
        
        # Hard safety constraint check
        if stats.percentile_5_km < min_acceptable_miss:
            ev.rejected = True
            ev.rejection_reason = f"Violates safety threshold (p5={stats.percentile_5_km:.2f} < {min_acceptable_miss})"
            continue
            
        # Scoring function:
        # +10 points for every km of median miss distance improvement
        # -100 points for every km/s of delta v (fuel cost penalty)
        # -50 points for every percent of threshold exceedance (uncertainty penalty)
        
        improvement = stats.median_miss_distance_km - baseline_mc.median_miss_distance_km
        fuel_penalty = ev.maneuver.delta_v_magnitude * 1000.0 # scale penalty up
        risk_penalty = stats.threshold_exceedance_fraction * 100.0
        
        score = (improvement * 10.0) - fuel_penalty - risk_penalty
        ev.safety_score = score
        ev.risk_reduction_proxy = improvement
        
        if score > best_score:
            best_score = score
            best_eval = ev
            
    return best_eval
