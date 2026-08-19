import logging

from fastapi import FastAPI

from .config import settings
from .api import orbits, conjunctions, pipeline, ml

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="DietCode STM",
    description="Space Traffic Management decision-support system prototype.",
    version="0.1.0"
)

app.include_router(orbits.router, prefix="/api/orbits", tags=["orbits"])
app.include_router(conjunctions.router, prefix="/api/conjunctions", tags=["conjunctions"])
app.include_router(pipeline.router, prefix="/api/pipeline", tags=["pipeline"])
app.include_router(ml.router, prefix="/api/ml", tags=["ml"])

@app.get("/")
def read_root():
    return {"message": "DietCode STM API is running", "env": settings.app_env}
