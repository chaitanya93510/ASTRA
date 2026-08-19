# Scientific Architecture Documentation

This document describes the end-to-end scientific pipeline for DietCode STM.

## 1. Orbital State & TLE (Source of Truth)
An orbital object is represented by:
```text
position = [x, y, z] (km)
velocity = [vx, vy, vz] (km/s)
epoch = timestamp (UTC)
reference_frame = TEME
```
Orbital information is sourced via **Two-Line Element (TLE)** sets, which are a compact representation of orbital elements used by SGP4-compatible systems.

## 2. Distributed Candidate Filtering (Apache Spark)
To handle catalogs of 30,000+ objects, DietCode employs PySpark to distribute pairwise distance checks over simple Cartesian approximations, reducing billions of theoretical conjunctions down to a small set of high-probability candidate pairs before expensive propagation.

## 3. Deterministic Orbital Propagation (SGP4)
DietCode uses the mature, established **SGP4** analytical orbital propagator via the Python `sgp4` library to establish the baseline truth. 

**Important Limitation:** SGP4 is an analytical propagator designed for TLE-derived data in the TEME reference frame. It is NOT equivalent to a high-fidelity numerical operational force model.

## 4. Conjunction Analysis
The system calculates conjunction events between space objects deterministically:
* **Time of Closest Approach (TCA):** The time at which the predicted distance between two objects reaches its minimum.
* **Miss Distance:** The predicted minimum separation (in km) between the two objects at TCA.
* **Relative Velocity:** The magnitude of the difference between the two objects' velocity vectors at TCA.

## 5. Machine Learning (Decision Support)
The system employs two ML models **strictly for decision support**, distinct from physical reality:
- **PyTorch Physics-Informed Model**: Generates trajectory embeddings using LSTM networks.
- **TensorFlow Risk Classifier**: Categorizes the conjunction into LOW, MEDIUM, HIGH, or CRITICAL based on the embedded trajectory features.

## 6. Monte Carlo Uncertainty
To account for sensor inaccuracy, the system perturbs the state vectors around the TCA using a 3D Gaussian distribution. SGP4 is re-run for N samples (e.g., 100), yielding a probabilistic miss distance distribution (Mean, Median, P01, Standard Deviation).

## 7. Maneuver Optimization
To avoid collisions, candidate $\Delta V$ maneuvers are generated. A deterministic numerical optimizer selects the optimal maneuver by weighting safety improvement against $\Delta V$ fuel cost. 

## 8. Human-in-the-Loop Operator (Security Boundary)
All maneuver recommendations are explicitly queued for an operator. The operator's decision generates a **Simulated Command Package**. 
**SAFETY BOUNDARY**: NO FLIGHT UPLINK IS GENERATED. The system is SIMULATION ONLY.
