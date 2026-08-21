# DietCode STM: System Architecture

DietCode STM is structured as a linear, scientifically explainable pipeline. The architecture cleanly separates deterministic physics from machine learning and places a strict boundary before the final human operator.

## Architecture Flow Diagram

```mermaid
graph TD
    %% Data Sources
    subgraph Data Layer
        A1[Space-Track LIVE API] --> A[Data Provider Abstraction]
        A2[Synthetic DEMO Cache] --> A
    end

    %% Distributed Filtering
    subgraph Big Data Filtering
        A --> B[Apache Spark]
        B --> C[Candidate Conjunction Pairs]
    end

    %% Core Physics
    subgraph Deterministic Physics
        C --> D[SGP4 Orbital Propagator]
        D --> E[Conjunction Analysis]
        E --> F1[Time of Closest Approach]
        E --> F2[Miss Distance]
        E --> F3[Relative Velocity]
    end

    %% Machine Learning
    subgraph ML Decision Support
        F1 --> G1[PyTorch LSTM Extractor]
        G1 --> G2[TensorFlow Risk Classifier]
        F2 --> G2
        F3 --> G2
        G2 --> H[ML Risk Category]
    end

    %% Simulation & Uncertainty
    subgraph Simulation Engine
        F1 --> I[Monte Carlo Perturbation]
        F2 --> I
        I --> J[Probabilistic Uncertainty Distribution]
        
        J --> K[Maneuver Candidate Generation]
        K --> L[RK4 Maneuver Simulation]
        L --> M[Safety vs Fuel Optimizer]
        M --> N[Recommended Maneuver]
    end

    %% Security & UX
    subgraph Human-in-the-Loop
        H -.-> O[Operator Dashboard]
        F1 -.-> O
        J -.-> O
        N -.-> O
        
        O --> P{Operator Decision}
        P -->|REJECT| Q[No Action]
        P -->|APPROVE| R[Simulated Command Package]
    end

    %% Safety Boundary
    R -.- S((NO FLIGHT UPLINK))

    style S fill:#ff4d4f,stroke:#fff,stroke-width:2px,color:#fff
```

## Layer Explanations

1. **Data Layer**: Standardizes TLE strings from Space-Track (LIVE) or a static JSON file (DEMO).
2. **Big Data Filtering**: PySpark executes parallel spatial comparisons to reduce $O(N^2)$ checks against the entire catalog to a manageable subset of candidates.
3. **Deterministic Physics**: The core of the system. Python `sgp4` establishes the physical truth. All downstream decisions originate from these Cartesian state vectors.
4. **ML Decision Support**: PyTorch and TensorFlow evaluate the orbits to flag complex nonlinear risks. **Crucially**, these models do not alter the calculated physical miss distance. They act strictly as decision-support indicators.
5. **Simulation Engine**: Re-runs SGP4 over perturbed initial states to find the statistical worst-case bounds. An optimizer then iteratively searches for the cheapest safe $\Delta V$ thrust.
6. **Human-in-the-Loop**: A strict air-gap boundary. Automated systems propose; humans dispose.
7. **NO FLIGHT UPLINK**: Approval creates a simulated terminal output. No API endpoint exists to transmit telemetry.
