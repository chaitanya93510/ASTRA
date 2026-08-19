# Scientific Limitations of DietCode STM

DietCode STM is a decision-support prototype. It demonstrates the technical feasibility of integrating deterministic astrodynamics, large-scale data filtering, machine learning, and Monte Carlo uncertainty analysis. However, it is not an operationally certified collision avoidance system.

## 1. SGP4 and TLE Limitations
The system currently uses the SGP4 (Simplified General Perturbations 4) analytical propagation model fed by Two-Line Elements (TLE).
- **Analytical vs. Numerical**: SGP4 provides rapid, analytical approximations of orbits. It does not integrate a high-fidelity numerical force model (which would include higher-order Earth gravity harmonics, precise atmospheric drag, solar radiation pressure, and third-body perturbations).
- **Accuracy**: TLE/SGP4 accuracy degrades over time. It is suitable for coarse conjunction screening (days out) but is insufficient for precise conjunction TCA maneuvers without augmenting with Special Perturbations (SP) numerical ephemeris.

## 2. TEME Reference Frame
SGP4 outputs state vectors in the TEME (True Equator, Mean Equinox) reference frame. While sufficient for relative distance calculations (miss distance) over short intervals, precision operational systems strictly utilize J2000/ICRF frames.

## 3. Simplified Monte Carlo Uncertainty Model
The Monte Carlo sampling injects a generic, symmetric 3D Gaussian perturbation (`position_sigma_km`, `velocity_sigma_km_s`) into the nominal state vectors to simulate sensor and propagation uncertainty. 
- Real-world uncertainty is highly asymmetric (along-track error is typically orders of magnitude larger than cross-track or radial error).
- DietCode does not ingest full Covariance Matrices (which Space-Track provides via the CDM - Conjunction Data Message format).

## 4. Prototype-Scale Spark Execution
Apache Spark is currently run in `local[*]` mode. Processing a 30,000+ object catalog across millions of pairwise comparisons necessitates a distributed cloud cluster (e.g., AWS EMR, Databricks) for operational real-time guarantees.

## 5. Simplified Maneuver Dynamics
Maneuver candidate generation relies on impulsive $\Delta V$ burns integrated via a localized Runge-Kutta 4 (RK4) or simple Keplerian update scheme. Real spacecraft maneuvers require detailed modeling of continuous thrust, finite burn times, and specific spacecraft mass/propulsion properties.

## 6. Machine Learning Limitations
The PyTorch LSTM and TensorFlow classification models act strictly as **decision support**. 
- ML predictions are subject to out-of-distribution drift and "hallucination". 
- In all operational cases, the deterministic physical propagation (SGP4) remains the unyielding source of truth. ML risk assessments cannot override physics.

## 7. Synthetic DEMO Data
In DEMO mode, the system uses a localized, synthetic orbital dataset (`demo_orbitals.json`). This ensures reproducible, deterministic presentations but does not represent actual live space objects.

## 8. No Operational Certification
The prototype has not undergone verification and validation (V&V) against certified astrodynamics engines (e.g., AGI STK, FreeFlyer, or OREKIT).

## 9. No Spacecraft Telemetry or Control
The system assumes simplified inputs and does not ingest live spacecraft telemetry (health, attitude, fuel reserves).

## 10. NO FLIGHT UPLINK
**CRITICAL SAFETY BOUNDARY**: The system is completely disconnected from any flight hardware. Operator approval of a maneuver generates a *Simulated Command Package* purely for logging and audit purposes. The system is physically incapable of transmitting a thruster command to an actual satellite.
