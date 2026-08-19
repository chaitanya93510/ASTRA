# Scientific Architecture Documentation

This document describes the scientific pipeline for DietCode STM.

## Orbital State & TLE

An orbital object is represented by:
```text
position = [x, y, z] (km)
velocity = [vx, vy, vz] (km/s)
epoch = timestamp (UTC)
reference_frame = TEME
```

Orbital information is sourced via **Two-Line Element (TLE)** sets, which are a compact representation of orbital elements used by SGP4-compatible systems.

## Orbital Propagation (SGP4)

DietCode uses the mature, established **SGP4** analytical orbital propagator via the Python `sgp4` library. 

**Important Limitation:**
SGP4 is an analytical propagator designed for TLE-derived data. The output is inherently in the TEME (True Equator Mean Equinox) reference frame. SGP4 provides a fast, standardized approximation suitable for the conjunction-analysis foundation of this prototype. It is NOT equivalent to a high-fidelity numerical operational force model (which would include complex gravitational harmonics, drag, solar radiation pressure in a numerical integrator).

## Conjunction Analysis

The system calculates conjunction events between space objects by determining:
* **Time of Closest Approach (TCA):** The time at which the predicted distance between two objects reaches its minimum within the analysis window.
* **Miss Distance:** The predicted minimum separation (in km) between the two objects at TCA.
* **Relative Velocity:** The magnitude of the difference between the two objects' velocity vectors at TCA (in km/s).

### Search Methodology
A two-stage deterministic search over the propagation window:
1. **Coarse Search:** Temporal sampling (e.g., every 60 seconds) to identify the region of minimum distance.
2. **Fine Search:** Refinement around the minimum region (e.g., every 1 second) to accurately calculate TCA, miss distance, and relative velocity.

## Future Additions

Future phases will augment this foundation with:
* **Risk Prediction (ML):** Using TensorFlow/Keras to assist classification.
* **Maneuver Simulation:** Applying candidate ΔV and re-propagating.
* **Monte Carlo Methodology:** Simulating uncertain inputs to estimate outcome distribution robustly.
