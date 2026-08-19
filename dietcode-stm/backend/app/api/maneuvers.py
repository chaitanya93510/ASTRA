from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta

from backend.app.schemas.orbital import TLEModel
from backend.app.services.propagation import propagate_tle
from simulation.schemas import UncertaintyModel, ManeuverEvaluation, MonteCarloResult
from simulation.maneuvers import generate_candidate_maneuvers, evaluate_and_recommend
from simulation.monte_carlo import run_monte_carlo

router = APIRouter()

class ManeuverAnalysisRequest(BaseModel):
    tle_a: TLEModel
    tle_b: TLEModel
    start_time: datetime
    end_time: datetime
    uncertainty: UncertaintyModel
    sample_count: int = 100
    random_seed: int = 42

class ManeuverAnalysisResponse(BaseModel):
    baseline: MonteCarloResult
    maneuvers: List[ManeuverEvaluation]
    recommendation: Optional[ManeuverEvaluation]

@router.post("/analyze", response_model=ManeuverAnalysisResponse)
def analyze_conjunction_with_maneuvers(request: ManeuverAnalysisRequest):
    """
    End-to-End Maneuver Analysis simulation.
    """
    # 1. Baseline propagation
    try:
        # We assume the execution time of the maneuver is the start_time of the analysis window
        exec_time = request.start_time
        nominal_state_a = propagate_tle(request.tle_a, exec_time)
        nominal_state_b = propagate_tle(request.tle_b, exec_time)
        
        # Run baseline Monte Carlo (no maneuver)
        baseline_mc = run_monte_carlo(
            nominal_state_a=nominal_state_a,
            nominal_state_b=nominal_state_b,
            analysis_start=request.start_time,
            analysis_end=request.end_time,
            uncertainty=request.uncertainty,
            maneuver=None,
            sample_count=request.sample_count,
            seed=request.random_seed
        )
        
        # 2. Generate candidate maneuvers
        candidates = generate_candidate_maneuvers(
            object_id=nominal_state_a.object_id,
            execution_time=exec_time,
            current_velocity=nominal_state_a.velocity
        )
        
        # 3. Evaluate maneuvers using Monte Carlo
        evaluations = []
        for maneuver in candidates:
            mc_result = run_monte_carlo(
                nominal_state_a=nominal_state_a,
                nominal_state_b=nominal_state_b,
                analysis_start=request.start_time,
                analysis_end=request.end_time,
                uncertainty=request.uncertainty,
                maneuver=maneuver,
                sample_count=request.sample_count,
                seed=request.random_seed
            )
            
            # Post-maneuver nominal (if sample_count was 0, but here it's mc_result.nominal_miss_distance_km)
            evals = ManeuverEvaluation(
                maneuver=maneuver,
                post_maneuver_miss_distance_km=mc_result.median_miss_distance_km,
                monte_carlo_stats=mc_result,
                safety_score=0.0,
                risk_reduction_proxy=0.0,
                rejected=False
            )
            evaluations.append(evals)
            
        # 4. Rank and recommend
        recommendation = evaluate_and_recommend(baseline_mc, evaluations)
        
        return ManeuverAnalysisResponse(
            baseline=baseline_mc,
            maneuvers=evaluations,
            recommendation=recommendation
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
