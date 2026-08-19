from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from backend.app.schemas.orbital import ConjunctionResult, SpaceObject

class AssessmentStatus(str, Enum):
    INITIALIZING = "INITIALIZING"
    DATA_LOADING = "DATA_LOADING"
    DATA_VALIDATED = "DATA_VALIDATED"
    FILTERING = "FILTERING"
    ANALYZING = "ANALYZING"
    RISK_ASSESSMENT = "RISK_ASSESSMENT"
    UNCERTAINTY_ANALYSIS = "UNCERTAINTY_ANALYSIS"
    MANEUVER_ANALYSIS = "MANEUVER_ANALYSIS"
    AWAITING_OPERATOR = "AWAITING_OPERATOR"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class OperatorDecision(BaseModel):
    decision: str = Field(..., description="APPROVED or REJECTED")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    maneuver_id: Optional[str] = None
    simulated_command_package: Optional[Dict[str, Any]] = None

class ReproducibilitySnapshot(BaseModel):
    demo_run_id: str
    random_seed: Optional[int] = None
    mc_sample_count: Optional[int] = None
    coarse_timestep_sec: float
    fine_timestep_sec: float

class STMAssessment(BaseModel):
    assessment_id: str
    data_source: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    status: AssessmentStatus = AssessmentStatus.INITIALIZING
    
    primary_object: Optional[SpaceObject] = None
    secondary_object: Optional[SpaceObject] = None
    
    conjunction: Optional[ConjunctionResult] = None
    risk: Optional[Dict[str, Any]] = None
    uncertainty: Optional[Dict[str, Any]] = None
    maneuvers: Optional[List[Dict[str, Any]]] = None
    recommendation: Optional[Dict[str, Any]] = None
    operator_decision: Optional[OperatorDecision] = None
    
    reproducibility: Optional[ReproducibilitySnapshot] = None
    timing_metrics: Dict[str, float] = Field(default_factory=dict)
    error_message: Optional[str] = None

class AssessmentCreateResponse(BaseModel):
    assessment_id: str
    status: AssessmentStatus
    message: str

class AssessmentSummary(BaseModel):
    assessment_id: str
    generated_at: datetime
    status: AssessmentStatus
    data_source: str
    primary_object: Optional[str]
    secondary_object: Optional[str]
    risk_class: Optional[str]
