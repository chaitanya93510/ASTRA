# DietCode STM: 30-Second Pitch

**Problem:** Space is dangerously congested. With over 30,000 tracked objects in orbit, manual collision avoidance is no longer sustainable, risking the Kessler Syndrome.

**Solution:** We built DietCode STM, an automated Space Traffic Management prototype that detects collisions, predicts risks, and calculates safe evasive maneuvers.

**Technology:** We ingest Space-Track data, use Apache Spark to filter millions of object pairs, calculate deterministic physics with SGP4, and use PyTorch and TensorFlow for intelligent risk classification and Monte Carlo uncertainty analysis.

**Human Oversight:** The system doesn't fire thrusters automatically; it acts as a decision-support tool, allowing human operators to approve optimal, fuel-efficient maneuvers.

**Impact:** DietCode protects multi-million dollar space assets by turning hours of manual astrodynamics into a single, actionable dashboard.
