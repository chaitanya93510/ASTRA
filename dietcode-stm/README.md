# DietCode STM

## Project Overview
DietCode is a Space Traffic Management (STM) decision-support system prototype designed for Smart India Hackathon 2026. This system is intended to process orbital data, compute physics-based propagation, calculate conjunction risks, and propose evasive maneuvers using a combination of physics, ML, and agentic AI. 

**Important Limitation:**
DietCode is a research/prototype decision-support system and is not certified for autonomous spacecraft operation or real spacecraft command execution.

## Problem Statement
Space is becoming increasingly congested. DietCode aims to streamline conjunction assessment, evaluate uncertainties through Monte Carlo methods, and assist operators by optimizing maneuver plans based on safety and fuel trade-offs.

## Architecture
The system architecture includes:
- **Data Ingestion:** Space-Track and Local/Synthetic providers.
- **Physics Engine:** Deterministic C++ orbital propagation (the single source of truth).
- **ML/AI:** PyTorch/TensorFlow for risk classification, and LLM Agents for maneuver explanation and operator orchestration.
- **Processing:** Apache Spark for large-scale filtering.
- **Simulation:** Monte Carlo methodology for risk assessment.
- **UI:** A serious, statistics-heavy operator dashboard built with React/TypeScript.

## Technology Stack
- **Backend:** Python, FastAPI
- **Scientific:** C++, Python
- **Data Processing:** Apache Spark
- **ML:** PyTorch, TensorFlow / Keras
- **AI Layer:** LLM Provider Abstraction (Initial: Gemini)
- **Database:** PostgreSQL
- **Frontend:** React, TypeScript

## Development Phases
- **Phase 0:** Project Foundation & Architecture (Completed)
- **Phase 1:** Real Orbital Data & Astrodynamics Foundation (Current Phase)
- **Future Phases:** Iterative implementation of ML, UI, and agent layers.

## Development Setup
This project currently provides the foundation (Phase 0).
To run the backend tests:
```bash
pip install -r requirements.txt
pytest backend/tests/
```
To run the FastAPI server:
```bash
uvicorn backend.app.main:app --reload
```
To run the frontend:
```bash
cd frontend
npm install
npm run dev
```

## Environment Variables
See `.env.example` for the required environment variables. Never commit actual secrets or credentials to this repository.

## Scientific Architecture Overview
See `docs/scientific_architecture.md` for details on orbital state representation, propagation methods, conjunction analysis, maneuver workflows, and the Monte Carlo methodology.
