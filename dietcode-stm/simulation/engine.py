import numpy as np
from datetime import datetime, timedelta
from backend.app.schemas.orbital import OrbitalState

MU_EARTH_KM3_S2 = 398600.4418

def two_body_derivatives(state_vector: np.ndarray) -> np.ndarray:
    """
    Computes [velocity, acceleration] for a given [position, velocity] state.
    state_vector = [rx, ry, rz, vx, vy, vz]
    """
    r = state_vector[:3]
    v = state_vector[3:]
    
    r_norm = np.linalg.norm(r)
    a = -MU_EARTH_KM3_S2 * r / (r_norm**3)
    
    return np.concatenate((v, a))

def propagate_rk4(initial_state: OrbitalState, target_time: datetime, step_seconds: float = 10.0) -> OrbitalState:
    """
    Propagates an OrbitalState to target_time using RK4 integration of the two-body problem.
    """
    current_time = initial_state.epoch
    delta_t_total = (target_time - current_time).total_seconds()
    
    if delta_t_total == 0:
        return initial_state
        
    state_vector = np.array(initial_state.position + initial_state.velocity, dtype=float)
    
    # We step forward or backward depending on the sign of delta_t
    sign = 1.0 if delta_t_total > 0 else -1.0
    
    time_remaining = abs(delta_t_total)
    
    while time_remaining > 0:
        h = min(step_seconds, time_remaining) * sign
        
        k1 = two_body_derivatives(state_vector)
        k2 = two_body_derivatives(state_vector + 0.5 * h * k1)
        k3 = two_body_derivatives(state_vector + 0.5 * h * k2)
        k4 = two_body_derivatives(state_vector + h * k3)
        
        state_vector += (h / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
        time_remaining -= abs(h)
        
    return OrbitalState(
        object_id=initial_state.object_id,
        epoch=target_time,
        position=state_vector[:3].tolist(),
        velocity=state_vector[3:].tolist(),
        reference_frame=initial_state.reference_frame
    )
