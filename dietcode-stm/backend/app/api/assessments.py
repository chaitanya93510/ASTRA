from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from backend.app.schemas.assessment import STMAssessment, AssessmentCreateResponse, AssessmentSummary
from backend.app.services.orchestrator import STMWorkflow

router = APIRouter()
workflow = STMWorkflow()

@router.post("/", response_model=AssessmentCreateResponse)
def create_assessment():
    """Triggers a new end-to-end STM assessment."""
    assessment = workflow.create_assessment()
    return AssessmentCreateResponse(
        assessment_id=assessment.assessment_id,
        status=assessment.status,
        message="Assessment generated" if assessment.status != "FAILED" else f"Failed: {assessment.error_message}"
    )

@router.get("/", response_model=List[AssessmentSummary])
def get_assessments():
    """Retrieves the history of all assessments."""
    assessments = workflow.get_all_assessments()
    summaries = []
    for a in assessments:
        primary_name = a.primary_object.name if a.primary_object else None
        secondary_name = a.secondary_object.name if a.secondary_object else None
        risk_class = a.risk.get("risk_class") if a.risk else None
        
        summaries.append(AssessmentSummary(
            assessment_id=a.assessment_id,
            generated_at=a.generated_at,
            status=a.status,
            data_source=a.data_source,
            primary_object=primary_name,
            secondary_object=secondary_name,
            risk_class=risk_class
        ))
    return summaries

@router.get("/{assessment_id}", response_model=STMAssessment)
def get_assessment(assessment_id: str):
    """Retrieves the full details of a specific assessment."""
    assessment = workflow.get_assessment(assessment_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment

@router.get("/{assessment_id}/visualization")
def get_assessment_visualization(assessment_id: str):
    """
    Returns the trajectory sequence for the primary and secondary objects
    around the TCA for visualization purposes.
    """
    assessment = workflow.get_assessment(assessment_id)
    if not assessment or not assessment.conjunction:
        raise HTTPException(status_code=404, detail="Assessment or conjunction not found")
        
    try:
        from backend.app.schemas.orbital import TLEModel
        from backend.app.services.propagation import propagate_sequence
        
        # Reconstruct TLEs from metadata
        tle_a = TLEModel(
            line1=assessment.primary_object.metadata["tle_line_1"],
            line2=assessment.primary_object.metadata["tle_line_2"],
            object_id=assessment.primary_object.object_id
        )
        tle_b = TLEModel(
            line1=assessment.secondary_object.metadata["tle_line_1"],
            line2=assessment.secondary_object.metadata["tle_line_2"],
            object_id=assessment.secondary_object.object_id
        )
        
        start_time = assessment.conjunction.analysis_window_start
        end_time = assessment.conjunction.analysis_window_end
        
        # Propagate every 10 minutes (600 seconds) for visualization
        step = 600.0
        
        traj_a = propagate_sequence(tle_a, start_time, end_time, step)
        traj_b = propagate_sequence(tle_b, start_time, end_time, step)
        
        return {
            "primary_trajectory": [s.model_dump() for s in traj_a],
            "secondary_trajectory": [s.model_dump() for s in traj_b]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Visualization data generation failed: {e}")

@router.post("/{assessment_id}/approve", response_model=STMAssessment)
def approve_maneuver(assessment_id: str, payload: Dict[str, str]):
    """Records operator approval for a recommended maneuver."""
    maneuver_id = payload.get("maneuver_id")
    if not maneuver_id:
        raise HTTPException(status_code=400, detail="maneuver_id is required")
        
    try:
        return workflow.approve_maneuver(assessment_id, maneuver_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{assessment_id}/reject", response_model=STMAssessment)
def reject_assessment(assessment_id: str):
    """
    Operator explicitly rejects the maneuver.
    """
    try:
        return workflow.reject_maneuver(assessment_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/reset")
def reset_assessments():
    """
    Resets the in-memory DEMO assessment state for recovery.
    """
    from backend.app.services.orchestrator import _ASSESSMENT_STORE
    _ASSESSMENT_STORE.clear()
    return {"message": "Transient DEMO state cleared."}
