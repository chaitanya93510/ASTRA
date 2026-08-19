import os
import csv
import random
from datetime import datetime, timedelta

from backend.app.schemas.orbital import TLEModel
from backend.app.services.conjunction import analyze_conjunction
from ml.features import build_features

def generate_random_tle(object_id: str, mean_motion_base: float) -> TLEModel:
    """Generates a pseudo-random TLE around a specific mean motion for testing."""
    # A simplified TLE generation for synthetic testing
    # Perturb the mean motion slightly
    mean_motion = mean_motion_base + random.uniform(-0.5, 0.5)
    
    line1 = f"1 {object_id}U 21000A   21001.00000000  .00000000  00000-0  00000-0 0  9999"
    # Format mean motion to fit TLE line 2 format (11 characters total, e.g., ' 15.50000000')
    mm_str = f"{mean_motion:11.8f}"
    line2 = f"2 {object_id}  51.6400 300.0000 0005000 100.0000 200.0000 {mm_str} 12345"
    
    # Just return the model. It's a synthetic approximation.
    return TLEModel(line1=line1, line2=line2, object_id=object_id)

def determine_risk_label(miss_distance_km: float) -> str:
    """
    Deterministic prototype rule for risk classification.
    CRITICAL: < 5 km
    HIGH: < 15 km
    MEDIUM: < 30 km
    LOW: >= 30 km
    """
    if miss_distance_km < 5.0:
        return "CRITICAL"
    elif miss_distance_km < 15.0:
        return "HIGH"
    elif miss_distance_km < 30.0:
        return "MEDIUM"
    else:
        return "LOW"

def generate_dataset(num_samples: int = 200, output_dir: str = "data"):
    os.makedirs(output_dir, exist_ok=True)
    
    tf_output_file = os.path.join(output_dir, "synthetic_training_data.csv")
    pt_output_file = os.path.join(output_dir, "synthetic_trajectory_data.csv")
    
    start_time = datetime(2021, 1, 1, 0, 0, 0)
    end_time = start_time + timedelta(hours=2) # 2 hour analysis window
    
    print(f"Generating {num_samples} synthetic scenarios...")
    
    with open(tf_output_file, mode="w", newline="") as tf_f, \
         open(pt_output_file, mode="w", newline="") as pt_f:
        
        tf_writer = csv.writer(tf_f)
        pt_writer = csv.writer(pt_f)
        
        # Write headers
        tf_writer.writerow(["sample_id", "miss_distance_km", "relative_velocity_km_s", "time_to_tca_seconds", "analysis_window_seconds", "risk_label"])
        pt_writer.writerow(["rx0", "ry0", "rz0", "vx0", "vy0", "vz0", "delta_t", "rx1", "ry1", "rz1", "vx1", "vy1", "vz1"])
        
        for i in range(num_samples):
            tle_a = generate_random_tle(f"{10000+i:05d}", 15.5)
            tle_b = generate_random_tle(f"{20000+i:05d}", 15.5)
            
            try:
                # Use the Phase 1 deterministic physics engine
                result = analyze_conjunction(tle_a, tle_b, start_time, end_time, coarse_step_sec=120.0, fine_step_sec=10.0)
                
                features = build_features(result)
                label = determine_risk_label(features["miss_distance_km"])
                
                tf_writer.writerow([
                    f"SCENARIO_{i}",
                    features["miss_distance_km"],
                    features["relative_velocity_km_s"],
                    features["time_to_tca_seconds"],
                    features["analysis_window_seconds"],
                    label
                ])
                
                # For PyTorch, we need an initial state and a target state.
                # Let's generate a couple of steps from tle_a
                from backend.app.services.propagation import propagate_sequence
                states = propagate_sequence(tle_a, start_time, start_time + timedelta(seconds=60), 60.0)
                if len(states) >= 2:
                    s0 = states[0]
                    s1 = states[1]
                    delta_t = (s1.epoch - s0.epoch).total_seconds()
                    pt_writer.writerow([
                        s0.position[0], s0.position[1], s0.position[2],
                        s0.velocity[0], s0.velocity[1], s0.velocity[2],
                        delta_t,
                        s1.position[0], s1.position[1], s1.position[2],
                        s1.velocity[0], s1.velocity[1], s1.velocity[2]
                    ])
                
                if (i + 1) % 50 == 0:
                    print(f"Generated {i + 1} samples.")
            except Exception as e:
                pass
                
    print(f"Dataset generation complete. Saved to {output_dir}")

if __name__ == "__main__":
    generate_dataset(num_samples=500)
