import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_system_health():
    """Verify system health endpoint returns correct schema without crashing."""
    response = client.get("/api/system/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "components" in data

def test_invalid_maneuver_approval():
    """Verify that approving a non-existent maneuver for a non-existent assessment fails safely."""
    response = client.post("/api/assessments/invalid_id/approve", json={"maneuver_id": "fake_maneuver"})
    # Since invalid_id doesn't exist, it should return a 404 or 400 safely, not a 500
    assert response.status_code in [400, 404, 422]
    data = response.json()
    # Ensure it's not a traceback leak
    assert "error" in data or "detail" in data

def test_invalid_assessment_rejection():
    """Verify that rejecting a non-existent assessment fails safely."""
    response = client.post("/api/assessments/invalid_id/reject")
    assert response.status_code in [400, 404, 422]
    data = response.json()
    assert "error" in data or "detail" in data

def test_malformed_maneuver_payload():
    """Verify that malformed maneuver inputs to the /analyze endpoint fail safely."""
    payload = {
        # Missing required fields like assessment_id, thrust_vector, etc.
        "invalid_key": "bad_data"
    }
    response = client.post("/api/maneuvers/analyze", json=payload)
    # FastAPI should catch this with 422 Unprocessable Entity
    assert response.status_code == 422

def test_assessments_reset_returns_200():
    """Verify that the reset endpoint successfully clears the state and doesn't crash."""
    response = client.post("/api/assessments/reset")
    assert response.status_code == 200
    data = response.json()
    assert data.get("message") == "Transient DEMO state cleared."
