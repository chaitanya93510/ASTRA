import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .api import orbits, conjunctions, pipeline, ml, maneuvers, dashboard, data_source, assessments, system

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="DietCode STM",
    description="Space Traffic Management decision-support system prototype.",
    version="0.1.0"
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "SYSTEM_ERROR",
                "message": "An internal system error occurred.",
                "recoverable": True
            }
        }
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(orbits.router, prefix="/api/orbits", tags=["orbits"])
app.include_router(conjunctions.router, prefix="/api/conjunctions", tags=["conjunctions"])
app.include_router(pipeline.router, prefix="/api/pipeline", tags=["pipeline"])
app.include_router(ml.router, prefix="/api/ml", tags=["ml"])
app.include_router(maneuvers.router, prefix="/api/maneuvers", tags=["maneuvers"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(data_source.router, prefix="/api/data-source", tags=["data-source"])
app.include_router(assessments.router, prefix="/api/assessments", tags=["assessments"])
app.include_router(system.router, prefix="/api/system", tags=["system"])

@app.get("/")
def read_root():
    return {"message": "DietCode STM API is running", "env": settings.app_env}
