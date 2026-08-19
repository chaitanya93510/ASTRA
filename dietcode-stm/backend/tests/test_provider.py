import pytest
from unittest.mock import patch, MagicMock
from backend.app.providers.orbital_data import SpaceTrackProvider
import os
import json

@pytest.fixture
def provider():
    return SpaceTrackProvider(username="test_user", password="test_password", limit=5)

def test_missing_credentials():
    p = SpaceTrackProvider(username="", password="")
    with pytest.raises(ValueError, match="credentials are not configured"):
        p.authenticate()

@patch('httpx.Client.post')
def test_authentication_failure(mock_post, provider):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.text = "Login Failed"
    mock_post.return_value = mock_resp
    
    with pytest.raises(Exception, match="SPACE-TRACK AUTHENTICATION FAILED"):
        provider.authenticate()

@patch('httpx.Client.get')
@patch('httpx.Client.post')
def test_fetch_data_success(mock_post, mock_get, provider, tmpdir):
    # Mock auth
    mock_post_resp = MagicMock()
    mock_post_resp.status_code = 200
    mock_post_resp.text = "Success"
    mock_post.return_value = mock_post_resp
    
    # Mock GP data
    mock_get_resp = MagicMock()
    mock_get_resp.status_code = 200
    mock_get_resp.json.return_value = [
        {
            "NORAD_CAT_ID": "25544",
            "OBJECT_NAME": "ISS (ZARYA)",
            "OBJECT_TYPE": "PAYLOAD",
            "EPOCH": "2023-01-01T00:00:00",
            "TLE_LINE1": "1 25544U 98067A   23272.56942130  .00017122  00000-0  30472-3 0  9990",
            "TLE_LINE2": "2 25544  51.6416 288.7505 0005705 329.1352 143.1537 15.50209772418045",
            "CREATION_DATE": "2023-01-01T01:00:00"
        },
        {
            "NORAD_CAT_ID": "99999",
            # Invalid TLE
            "TLE_LINE1": "BAD TLE",
            "TLE_LINE2": "BAD TLE"
        }
    ]
    mock_get.return_value = mock_get_resp
    
    # Override cache path to tmpdir
    provider.cache_path = os.path.join(tmpdir, "test_cache.json")
    
    results = provider.fetch_data()
    
    # 1 valid, 1 invalid
    assert len(results) == 1
    assert results[0]["object_id"] == "25544"
    assert results[0]["name"] == "ISS (ZARYA)"
    
    # Check cache file
    assert os.path.exists(provider.cache_path)
    with open(provider.cache_path, "r") as f:
        cached = json.load(f)
        assert len(cached) == 1
        assert cached[0]["object_id"] == "25544"
