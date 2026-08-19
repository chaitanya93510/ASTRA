# DietCode STM: Presentation Script
*Target Duration: 5–7 minutes*

## 0:00–0:45 | PROBLEM
"Good morning, judges. We are team DietCode. Space is becoming dangerously congested. With over 30,000 tracked objects in Low Earth Orbit, satellite operators face a daunting task. Currently, operators spend hours manually calculating physics to avoid collisions. If they fail, we risk the Kessler Syndrome—a catastrophic cascade of space debris. We need a faster, safer, and more automated way to manage Space Traffic."

## 0:45–1:30 | SOLUTION
"Our solution is DietCode STM. It is an end-to-end Space Traffic Management prototype that automatically detects collisions, predicts risks, and calculates safe evasive maneuvers. Instead of replacing human operators, it acts as a powerful decision-support dashboard—turning hours of astrodynamics into a single click."

## 1:30–2:30 | TECHNICAL PIPELINE
"Before we show you the dashboard, let's talk about how it works. 
1. We pull real Two-Line Element orbital data from Space-Track. 
2. Because checking 30,000 objects against each other is computationally massive, we use **Apache Spark** to distribute the workload and filter down to the highest-risk candidates. 
3. We then use **SGP4**, the industry-standard physics propagator, to calculate the exact Time of Closest Approach.
4. Finally, we use a dual ML stack—**PyTorch** for temporal trajectory embeddings and **TensorFlow** for risk classification."

## 2:30–3:30 | LIVE DEMO
*(Open the Dashboard Overview)*
"Here is the DietCode STM Dashboard. For this demonstration, we are using a deterministic, offline DEMO dataset to guarantee reproducible science, but the system natively supports live Space-Track integration. 
Notice the System Validation panel confirms all our backend engines—Spark, SGP4, PyTorch, and TensorFlow—are loaded and healthy.
Let's start a new assessment."
*(Click Start New Assessment)*
"The system has identified a high-risk candidate pair. On the left, we see the pure physical truth: The exact Time of Closest Approach, and a dangerously low miss distance. On the right, our ML models have classified this as a HIGH risk event."

## 3:30–4:30 | UNCERTAINTY + MANEUVER
*(Scroll down to Monte Carlo)*
"But sensors aren't perfect. We use a **Monte Carlo** simulation—sampling 100 perturbed trajectories—to determine the probability distribution of this collision. Our P01 metric shows the worst-case scenario is catastrophic.
To fix this, the system's maneuver engine simulates multiple $\Delta V$ burns using RK4 integration. A deterministic optimizer weighs the safety improvement against fuel cost and proposes the best maneuver."

## 4:30–5:15 | HUMAN-IN-THE-LOOP
*(Point to Approval section)*
"Crucially, DietCode does not fire thrusters automatically. This is a Human-in-the-Loop system. The operator reviews the AI's recommendation and makes the final call."
*(Click Approve)*
"When we approve the maneuver, the system generates a Simulated Command Package. Note the safety warning: This is Simulation Only, with NO flight uplink. This strict boundary protects satellite assets."

## 5:15–6:00 | IMPACT
"By combining Spark, SGP4, PyTorch, and TensorFlow, DietCode STM transforms a highly complex astrodynamics problem into a clear, actionable operator workflow. It scales to massive catalogs and provides statistically sound uncertainty analysis."

## 6:00–7:00 | LIMITATIONS + FUTURE
"We are completely transparent about our limitations: SGP4 is an analytical propagator, not a numerical one. Our ML models provide decision support, but physics remains the unyielding source of truth. In the future, we plan to implement continuous-thrust modeling and full Conjunction Data Message covariance parsing.
Thank you. We'd love to take your questions."
