import pytest
from backend.app.services.orchestrator import STMWorkflow
from backend.app.schemas.assessment import AssessmentStatus

@pytest.fixture
def workflow():
    return STMWorkflow()

def test_workflow_end_to_end_demo(workflow):
    # This will use the demo dataset, run spark, run SGP4, TF, PyTorch, MC, Maneuvers.
    assessment = workflow.create_assessment()
    
    # Check that it reached AWAITING_OPERATOR
    assert assessment.status == AssessmentStatus.AWAITING_OPERATOR, assessment.error_message
    assert assessment.conjunction is not None
    assert assessment.risk is not None
    assert assessment.uncertainty is not None
    assert assessment.maneuvers is not None
    assert len(assessment.maneuvers) > 0
    assert assessment.recommendation is not None
    
    assert "conjunction_analysis" in assessment.timing_metrics
    assert "total_duration" in assessment.timing_metrics

def test_operator_approval(workflow):
    assessment = workflow.create_assessment()
    assert assessment.status == AssessmentStatus.AWAITING_OPERATOR
    
    maneuver_id = assessment.recommendation["maneuver"]["maneuver_id"]
    
    # Approve
    approved = workflow.approve_maneuver(assessment.assessment_id, maneuver_id)
    assert approved.status == AssessmentStatus.APPROVED
    assert approved.operator_decision.decision == "APPROVED"
    assert approved.operator_decision.simulated_command_package is not None
    
    # Try to approve again
    with pytest.raises(ValueError, match="Invalid state transition"):
        workflow.approve_maneuver(assessment.assessment_id, maneuver_id)

def test_operator_rejection(workflow):
    assessment = workflow.create_assessment()
    
    # Reject
    rejected = workflow.reject_maneuver(assessment.assessment_id)
    assert rejected.status == AssessmentStatus.REJECTED
    assert rejected.operator_decision.decision == "REJECTED"
    assert rejected.operator_decision.simulated_command_package is None
