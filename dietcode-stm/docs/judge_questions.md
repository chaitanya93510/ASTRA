# DietCode STM: Judge Q&A

This document provides concise technical answers to potential judge questions during the Hackathon presentation.

**What problem does DietCode solve?**
Space is becoming increasingly congested, making manual collision avoidance unsustainable. DietCode automates the detection of conjunctions, evaluates the physical risks, and calculates safe evasive maneuvers, saving operators hours of manual calculation.

**What is Kessler Syndrome?**
A theoretical scenario where the density of objects in LEO is high enough that collisions between objects could cause a cascade—each collision generating space debris that increases the likelihood of further collisions.

**What does Space-Track provide?**
Space-Track.org is maintained by the US Space Command and provides the public orbital catalog, offering Two-Line Element (TLE) sets representing the trajectories of tracked objects in orbit.

**Why TLEs?**
Two-Line Elements are the universally accepted standard for distributing unclassified orbital data. They are compact and natively compatible with the SGP4 propagation model.

**What does SGP4 do?**
SGP4 (Simplified General Perturbations 4) is a mathematical algorithm that calculates the position and velocity of an Earth-orbiting satellite given its TLE. It accounts for Earth's oblateness and atmospheric drag analytically.

**Why Spark?**
With over 30,000 tracked objects, comparing every object against every other object yields nearly half a billion combinations. Apache Spark is a distributed computing framework that allows us to rapidly filter these pairs down to a few high-risk candidates before running expensive physics simulations.

**Why PyTorch?**
PyTorch is used for our Physics-Informed LSTM model because of its flexibility in handling sequential trajectory data (time-series) and its ease of integration into research pipelines.

**Why TensorFlow?**
TensorFlow/Keras is used for our final risk classifier because of its robust production deployment capabilities and mature ecosystem for categorization models.

**Why both ML frameworks?**
Using PyTorch for temporal feature extraction and TensorFlow for categorical risk classification demonstrates interoperability across the modern AI stack, utilizing the strengths of each.

**What is Monte Carlo?**
A computational algorithm that relies on repeated random sampling to obtain numerical results. In our case, it simulates thousands of slightly different trajectories to see how often a collision actually occurs given sensor inaccuracy.

**Why Monte Carlo?**
Because sensors on Earth aren't perfect. A satellite might actually be a few kilometers away from its predicted position. Monte Carlo helps us understand the probability distribution of a collision (the "uncertainty"), not just the single best guess.

**How is conjunction detected?**
By propagating the orbits of two objects forward in time and calculating the Euclidean distance between them at each time step to find if they cross a safety threshold (e.g., 5 km).

**What is TCA?**
Time of Closest Approach. The exact UTC timestamp when two objects are at their minimum distance from one another.

**What is miss distance?**
The physical separation (in kilometers) between two objects at TCA.

**What is relative velocity?**
The speed at which the two objects are passing each other (in km/s) at TCA. High relative velocity means less time to react and higher impact energy.

**How is risk calculated?**
Risk is a combination of the deterministic miss distance, relative velocity, and the ML classifier's evaluation of the trajectory embeddings, binned into LOW, MEDIUM, HIGH, or CRITICAL.

**How does maneuver optimization work?**
The system generates several candidate thrust maneuvers ($\Delta V$). It simulates each one, calculates the new post-maneuver miss distance, and selects the maneuver that maximizes safety while minimizing the fuel ($\Delta V$) required.

**Why human-in-the-loop?**
Satellites are multi-million dollar assets. Automated systems are prone to edge-case failures. DietCode acts as decision support—the human operator holds the ultimate authority to approve or reject a maneuver.

**Can the system fire thrusters?**
No.

**Can it guarantee collision avoidance?**
No. It provides a recommended simulated maneuver that statistically reduces the probability of collision based on the provided data.

**What are the limitations?**
It uses an analytical propagator (SGP4) rather than a high-fidelity numerical integrator, and assumes a simplified, symmetric uncertainty model. See `scientific_limitations.md` for details.

**Why DEMO mode?**
Live data changes every hour. DEMO mode uses a frozen, deterministic dataset so the presentation is perfectly reproducible, safe, and avoids live networking failures during a pitch.

**What happens when Space-Track is unavailable?**
The system gracefully degrades, alerting the user that the data source is unavailable, rather than crashing the application.

**Why isn't AWS required?**
The prototype focuses on algorithmic correctness and UX. We opted to run Spark locally to prove the pipeline works without incurring cloud costs or complexity during the hackathon.

**How are secrets protected?**
API keys and passwords are read exclusively from local `.env` files which are heavily ignored by Git, ensuring they are never committed to version control.

**How is reproducibility handled?**
The system records a `ReproducibilitySnapshot` (random seed, sample counts, timesteps) alongside every assessment, allowing any scientist to recreate the exact Monte Carlo distribution.

**What happens when ML disagrees with physics?**
Physics wins. The SGP4 physical conjunction analysis remains the unyielding source of truth. ML is strictly labeled as decision support.
