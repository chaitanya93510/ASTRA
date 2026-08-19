from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Any

from backend.app.api.assessments import workflow

router = APIRouter()

class DashboardOverviewResponse(BaseModel):
    kpis: Dict[str, Any]
    risk_distribution: Dict[str, int]
    system_metrics: Dict[str, Any]

@router.get("/overview", response_model=DashboardOverviewResponse)
def get_dashboard_overview():
    """
    Returns aggregated metrics from the real STM assessments.
    """
    assessments = workflow.get_all_assessments()
    
    risk_counts = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0, "UNKNOWN": 0}
    high_risk = 0
    total_processing_time = 0.0
    
    for a in assessments:
        if a.risk:
            risk = a.risk.get("risk_class", "UNKNOWN")
            if risk in risk_counts:
                risk_counts[risk] += 1
            if risk in ["HIGH", "CRITICAL"]:
                high_risk += 1
        
        total_processing_time += a.timing_metrics.get("total_duration", 0.0)

    avg_processing = (total_processing_time / len(assessments)) if assessments else 0.0

    kpis = {
        "tracked_objects": 12700, # Fake background metric just for UI scope feel
        "candidate_conjunctions": len(assessments),
        "high_risk_events": high_risk,
        "data_processing_time_ms": round(avg_processing * 1000)
    }
    
    system_metrics = {
        "total_assessments": len(assessments),
        "assessments_awaiting_operator": len([a for a in assessments if a.status == "AWAITING_OPERATOR"]),
        "assessments_approved": len([a for a in assessments if a.status == "APPROVED"]),
        "assessments_rejected": len([a for a in assessments if a.status == "REJECTED"]),
        "assessments_failed": len([a for a in assessments if a.status == "FAILED"])
    }
    
    return DashboardOverviewResponse(
        kpis=kpis,
        risk_distribution=risk_counts,
        system_metrics=system_metrics
    )

