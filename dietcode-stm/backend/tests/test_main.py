from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.config import settings

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "DietCode STM API is running", "env": settings.app_env}

def test_config_loads():
    # Ensures configuration object initializes correctly
    assert hasattr(settings, "app_env")
    assert isinstance(settings.app_env, str)
