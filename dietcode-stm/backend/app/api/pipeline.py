from fastapi import APIRouter, HTTPException
import os
from backend.app.config import settings

from spark.services.pipeline import OrbitalSparkPipeline

router = APIRouter()

# Instantiate the pipeline (this might take a second to initialize Spark context locally)
# In a real environment this might be submitted as a job rather than blocking an API,
# but for the prototype it's sufficient to run locally.
pipeline_instance = None
latest_candidates = []

def get_pipeline():
    global pipeline_instance
    if pipeline_instance is None:
        pipeline_instance = OrbitalSparkPipeline()
    return pipeline_instance

@router.post("/process")
def process_pipeline():
    """Executes the Spark processing pipeline on the demo dataset."""
    global latest_candidates
    pipeline = get_pipeline()
    if settings.orbital_data_mode == "live":
        data_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'live_orbitals.json')
    else:
        data_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'demo_orbitals.json')
        
    data_path = os.path.abspath(data_path)
    
    if not os.path.exists(data_path):
        raise HTTPException(status_code=400, detail=f"Data file not found at {data_path}. Please refresh data source.")
    
    try:
        candidates_df = pipeline.process(data_path, format="json")
        # Collect candidates to return via API
        latest_candidates = [row.asDict() for row in candidates_df.collect()]
        return {"message": "Pipeline processed successfully", "statistics": pipeline.get_statistics()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/statistics")
def get_statistics():
    """Retrieves the latest statistics from the pipeline."""
    pipeline = get_pipeline()
    stats = pipeline.get_statistics()
    if not stats:
        return {"message": "Pipeline has not been run yet. Call /process first."}
    return stats

@router.get("/candidates")
def get_candidates():
    """Retrieves the generated candidate pairs."""
    return {"candidates": latest_candidates}
