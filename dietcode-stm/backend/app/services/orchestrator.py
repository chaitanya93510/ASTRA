import time
import uuid
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os
import json

from backend.app.schemas.assessment import STMAssessment, AssessmentStatus, OperatorDecision
from backend.app.schemas.orbital import SpaceObject, TLEModel
from backend.app.config import settings
from backend.app.services.propagation import propagate_tle
from simulation.schemas import UncertaintyModel, ManeuverEvaluation

# Import actual scientific modules
from spark.services.pipeline import OrbitalSparkPipeline
from backend.app.services.conjunction import analyze_conjunction
from ml.features import build_features
from ml.tensorflow.inference import TensorFlowRiskService
from simulation.monte_carlo import run_monte_carlo
from simulation.maneuvers import generate_candidate_maneuvers, evaluate_and_recommend
from backend.app.providers.orbital_data import SpaceTrackProvider, LocalDataProvider

logger = logging.getLogger(__name__)

# In-memory store for prototype
_ASSESSMENT_STORE: Dict[str, STMAssessment] = {}

class STMWorkflow:
    def __init__(self):
        self.tf_service = TensorFlowRiskService()
        self.pipeline = OrbitalSparkPipeline()

    def get_assessment(self, assessment_id: str) -> Optional[STMAssessment]:
        return _ASSESSMENT_STORE.get(assessment_id)

    def get_all_assessments(self) -> List[STMAssessment]:
        return sorted(list(_ASSESSMENT_STORE.values()), key=lambda x: x.generated_at, reverse=True)

    def create_assessment(self) -> STMAssessment:
        """
        Runs the end-to-end deterministic STM workflow.
        """
        assessment_id = str(uuid.uuid4())
        mode = settings.orbital_data_mode.upper()
        
        assessment = STMAssessment(
            assessment_id=assessment_id,
            data_source=mode,
            status=AssessmentStatus.INITIALIZING
        )
        _ASSESSMENT_STORE[assessment_id] = assessment
        
        from backend.app.schemas.assessment import ReproducibilitySnapshot
        assessment.reproducibility = ReproducibilitySnapshot(
            demo_run_id=f"DEMO-{assessment_id[:8].upper()}" if mode == "DEMO" else f"LIVE-{assessment_id[:8].upper()}",
            random_seed=42,
            mc_sample_count=20,
            coarse_timestep_sec=120.0,
            fine_timestep_sec=10.0
        )
        
        try:
            # 1. DATA LOADING
            t0 = time.time()
            assessment.status = AssessmentStatus.DATA_LOADING
            
            if mode == "LIVE":
                data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'live_orbitals.json'))
            else:
                data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'demo_orbitals.json'))
                
            if not os.path.exists(data_path):
                raise Exception("ORBITAL DATA UNAVAILABLE")
                
            assessment.status = AssessmentStatus.DATA_VALIDATED
            assessment.timing_metrics['data_ingestion'] = time.time() - t0

            # 2. FILTERING (Spark)
            t1 = time.time()
            assessment.status = AssessmentStatus.FILTERING
            candidates_df = self.pipeline.process(data_path, format="json")
            candidates = [row.asDict() for row in candidates_df.collect()]
            assessment.timing_metrics['spark_filtering'] = time.time() - t1
            
            if not candidates:
                raise Exception("NO CONJUNCTION CANDIDATES FOUND")
                
            # Take the highest risk pair for the assessment
            pair = candidates[0]
            obj_a_id = pair["object_a"]
            obj_b_id = pair["object_b"]
            
            # Load raw data to get names
            with open(data_path, "r") as f:
                raw_data = json.load(f)
                
            dict_data = {r["object_id"]: r for r in raw_data if "object_id" in r}
            
            a_data = dict_data.get(obj_a_id, {})
            b_data = dict_data.get(obj_b_id, {})
            
            tle_a = TLEModel(line1=a_data["tle_line_1"], line2=a_data["tle_line_2"], object_id=obj_a_id)
            tle_b = TLEModel(line1=b_data["tle_line_1"], line2=b_data["tle_line_2"], object_id=obj_b_id)
            
            assessment.primary_object = SpaceObject(object_id=obj_a_id, name=a_data.get("name", "Unknown"), metadata={"tle_line_1": a_data["tle_line_1"], "tle_line_2": a_data["tle_line_2"]})
            assessment.secondary_object = SpaceObject(object_id=obj_b_id, name=b_data.get("name", "Unknown"), metadata={"tle_line_1": b_data["tle_line_1"], "tle_line_2": b_data["tle_line_2"]})

            # 3. CONJUNCTION ANALYSIS
            t2 = time.time()
            assessment.status = AssessmentStatus.ANALYZING
            start_time = datetime.utcnow()
            end_time = start_time + timedelta(hours=24)
            result = analyze_conjunction(tle_a, tle_b, start_time, end_time, coarse_step_sec=120.0, fine_step_sec=10.0)
            assessment.conjunction = result
            assessment.timing_metrics['conjunction_analysis'] = time.time() - t2

            # 4. RISK ASSESSMENT (PyTorch + TensorFlow)
            t3 = time.time()
            assessment.status = AssessmentStatus.RISK_ASSESSMENT
            features = build_features(result)
            risk_info = self.tf_service.assess_risk(features)
            assessment.risk = risk_info
            assessment.timing_metrics['risk_assessment'] = time.time() - t3

            # 5. UNCERTAINTY ANALYSIS (Monte Carlo)
            t4 = time.time()
            assessment.status = AssessmentStatus.UNCERTAINTY_ANALYSIS
            exec_time = start_time
            nominal_state_a = propagate_tle(tle_a, exec_time)
            nominal_state_b = propagate_tle(tle_b, exec_time)
            
            uncertainty = UncertaintyModel(
                position_sigma_km=2.0,
                velocity_sigma_km_s=0.01
            )

            mc_result = run_monte_carlo(
                nominal_state_a=nominal_state_a,
                nominal_state_b=nominal_state_b,
                analysis_start=start_time,
                analysis_end=end_time,
                uncertainty=uncertainty,
                maneuver=None,
                sample_count=20, # reduced for test speed
                seed=42
            )
            assessment.uncertainty = mc_result.model_dump()
            assessment.timing_metrics['monte_carlo'] = time.time() - t4

            # 6. MANEUVER OPTIMIZATION
            t5 = time.time()
            assessment.status = AssessmentStatus.MANEUVER_ANALYSIS
            
            candidates = generate_candidate_maneuvers(
                object_id=nominal_state_a.object_id,
                execution_time=exec_time,
                current_velocity=nominal_state_a.velocity
            )
            
            evaluations = []
            for maneuver in candidates:
                m_mc_result = run_monte_carlo(
                    nominal_state_a=nominal_state_a,
                    nominal_state_b=nominal_state_b,
                    analysis_start=start_time,
                    analysis_end=end_time,
                    uncertainty=uncertainty,
                    maneuver=maneuver,
                    sample_count=20, # reduced for test speed
                    seed=42
                )
                evals = ManeuverEvaluation(
                    maneuver=maneuver,
                    post_maneuver_miss_distance_km=m_mc_result.median_miss_distance_km,
                    monte_carlo_stats=m_mc_result,
                    safety_score=0.0,
                    risk_reduction_proxy=0.0,
                    rejected=False
                )
                evaluations.append(evals)
                
            assessment.maneuvers = [e.model_dump() for e in evaluations]
            best = evaluate_and_recommend(mc_result, evaluations)
            if best:
                assessment.recommendation = best.model_dump()
            assessment.timing_metrics['maneuver_optimization'] = time.time() - t5
            assessment.timing_metrics['total_duration'] = time.time() - t0

            # 7. AWAITING OPERATOR
            assessment.status = AssessmentStatus.AWAITING_OPERATOR

        except Exception as e:
            logger.exception("Workflow failed")
            assessment.status = AssessmentStatus.FAILED
            assessment.error_message = str(e)

        return assessment

    def approve_maneuver(self, assessment_id: str, maneuver_id: str) -> STMAssessment:
        assessment = self.get_assessment(assessment_id)
        if not assessment:
            raise ValueError("Assessment not found")
        if assessment.status != AssessmentStatus.AWAITING_OPERATOR:
            raise ValueError(f"Invalid state transition: Cannot approve from {assessment.status}")
        
        # Verify maneuver exists
        maneuver_found = False
        if assessment.maneuvers:
            for m in assessment.maneuvers:
                if m["maneuver"]["maneuver_id"] == maneuver_id:
                    maneuver_found = True
                    break
                    
        if not maneuver_found:
            raise ValueError("Invalid maneuver selected")

        simulated_command = {
            "status": "APPROVED FOR SIMULATION",
            "assessment_id": assessment_id,
            "maneuver_id": maneuver_id,
            "execution_time": datetime.utcnow().isoformat(),
            "source": "DietCode STM Maneuver Optimizer",
            "warning": "SIMULATION ONLY — NOT FOR FLIGHT UPLINK"
        }
        
        assessment.operator_decision = OperatorDecision(
            decision="APPROVED",
            maneuver_id=maneuver_id,
            simulated_command_package=simulated_command
        )
        assessment.status = AssessmentStatus.APPROVED
        return assessment

    def reject_maneuver(self, assessment_id: str) -> STMAssessment:
        assessment = self.get_assessment(assessment_id)
        if not assessment:
            raise ValueError("Assessment not found")
        if assessment.status != AssessmentStatus.AWAITING_OPERATOR:
            raise ValueError(f"Invalid state transition: Cannot reject from {assessment.status}")
            
        assessment.operator_decision = OperatorDecision(
            decision="REJECTED"
        )
        assessment.status = AssessmentStatus.REJECTED
        return assessment
