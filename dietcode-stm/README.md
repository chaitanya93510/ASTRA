# DietCode STM
Prototype Version: 1.0.0

DietCode STM is an end-to-end Space Traffic Management decision-support system prototype designed for the Smart India Hackathon 2026.

## TECHNOLOGY STACK
- **Backend:** Python 3.12, FastAPI
- **Frontend:** React, TypeScript, Vite, Recharts
- **Data Processing:** Apache Spark (PySpark)
- **Scientific:** SGP4 (Python `sgp4`)
- **Machine Learning:** PyTorch (LSTM), TensorFlow/Keras (Classifier)

## ARCHITECTURE
The system operates as a unified pipeline:
Space-Track Data $\rightarrow$ Spark Filtering $\rightarrow$ SGP4 Conjunction Analysis $\rightarrow$ ML Risk Classification $\rightarrow$ Monte Carlo Uncertainty $\rightarrow$ Maneuver Optimization $\rightarrow$ Human-in-the-Loop Dashboard.

## SETUP
The system requires a Python 3.12 environment and Node.js.
```powershell
# 1. Setup Python Environment
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Setup Frontend Environment
cd frontend
npm install
```

## DEMO MODE
By default, the system runs in DEMO mode (`ORBITAL_DATA_MODE=demo`). 
This mode requires no external credentials. It uses deterministic, seeded synthetic orbital data to guarantee reproducible scientific evaluation during demonstrations. 

## LIVE MODE
To enable LIVE mode, edit `.env`:
```env
ORBITAL_DATA_MODE=live
SPACE_TRACK_USERNAME=your_username
SPACE_TRACK_PASSWORD=your_password
```
The system will dynamically pull the latest orbital catalog from Space-Track.

## TESTING
The repository contains 31 automated tests encompassing unit logic and scientific bounds checking.
```powershell
.\venv\Scripts\Activate.ps1
pytest backend\tests spark\tests ml\tests simulation\tests
```

## FRONTEND
The React dashboard (`frontend/`) visualizes system health, conjunction metrics, and ML outputs.
```powershell
cd frontend
npm run dev
npm run build
```

## BACKEND
The FastAPI backend orchestrates the workflow and provides REST endpoints.
```powershell
.\venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --reload
```

## SCIENTIFIC PIPELINE
Please refer to `docs/scientific_architecture.md` for a comprehensive breakdown of the deterministic SGP4 propagation, Monte Carlo methodology, and maneuver optimization algorithms.

## SAFETY BOUNDARY
**SIMULATION ONLY. NO FLIGHT UPLINK.**
The operator approval workflow generates a simulated command package for auditing and logging purposes only. DietCode is a decision-support prototype and is physically incapable of transmitting commands to spacecraft.

## KNOWN LIMITATIONS
- System scales to thousands of objects using Spark, but production deployment would require cluster provisioning.
- SGP4 is an analytical propagator (TEME frame). Deep-space precision would require a numerical force model integration.
- ML outputs are strictly for decision support and do not override physical reality.

## DEMO INSTRUCTIONS
To start the system quickly on Windows:
```powershell
cd scripts
.\start_demo.ps1
```
For detailed, step-by-step presentation instructions, see `docs/demo_runbook.md`.
