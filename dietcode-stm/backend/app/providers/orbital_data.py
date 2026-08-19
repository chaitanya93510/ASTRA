import os
import json
import logging
from abc import ABC, abstractmethod
from typing import List, Any
import httpx
from backend.app.schemas.orbital import TLEModel

logger = logging.getLogger(__name__)

class OrbitalDataProvider(ABC):
    """
    Abstract base class for orbital data providers.
    Ensures future data sources can be added without rewriting the application.
    """
    
    @abstractmethod
    def fetch_data(self) -> List[Any]:
        """Fetch orbital data."""
        pass


class LocalDataProvider(OrbitalDataProvider):
    """
    Local/Synthetic provider implementation.
    Reads from the demo dataset.
    """
    
    def fetch_data(self) -> List[Any]:
        data_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'demo_orbitals.json')
        data_path = os.path.abspath(data_path)
        if not os.path.exists(data_path):
            return []
        with open(data_path, "r") as f:
            return json.load(f)


class SpaceTrackProvider(OrbitalDataProvider):
    """
    Space-Track API provider implementation.
    Handles auth, fetching JSON GP data, validation, and local caching.
    """
    
    def __init__(self, username: str, password: str, limit: int = 1000):
        self.username = username
        self.password = password
        self.limit = limit
        self.base_url = "https://www.space-track.org"
        self.client = httpx.Client(timeout=30.0)
        self.cache_path = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'data', 'live_orbitals.json')
        self.cache_path = os.path.abspath(self.cache_path)
        
    def authenticate(self):
        logger.info("Authenticating with Space-Track...")
        if not self.username or not self.password:
            raise ValueError("Space-Track credentials are not configured.")
            
        login_url = f"{self.base_url}/ajaxauth/login"
        data = {"identity": self.username, "password": self.password}
        resp = self.client.post(login_url, data=data)
        
        if resp.status_code != 200 or "Login Failed" in resp.text:
            raise Exception("SPACE-TRACK AUTHENTICATION FAILED")
            
        logger.info("Space-Track authenticated successfully.")

    def fetch_data(self) -> List[Any]:
        """Fetches live data from Space-Track GP endpoint."""
        self.authenticate()
        
        logger.info(f"Fetching up to {self.limit} records from Space-Track...")
        # Get active payloads (simpler slice for demo/prototype limit)
        query_url = f"{self.base_url}/basicspacedata/query/class/gp/EPOCH/%3Enow-7/orderby/NORAD_CAT_ID,EPOCH/format/json/limit/{self.limit}/emptyresult/show"
        
        resp = self.client.get(query_url)
        if resp.status_code == 429:
            raise Exception("SPACE-TRACK REQUEST LIMIT REACHED")
        if resp.status_code != 200:
            raise Exception("ORBITAL DATA SOURCE UNAVAILABLE")
            
        records = resp.json()
        logger.info(f"Received {len(records)} records. Validating...")
        
        valid_records = []
        invalid_count = 0
        
        for r in records:
            try:
                # Structural normalization and validation
                tle = TLEModel(line1=r["TLE_LINE1"], line2=r["TLE_LINE2"], object_id=r["NORAD_CAT_ID"])
                
                normalized = {
                    "object_id": tle.object_id,
                    "name": r.get("OBJECT_NAME", "UNKNOWN"),
                    "object_type": r.get("OBJECT_TYPE", "UNKNOWN"),
                    "tle_line_1": tle.line1,
                    "tle_line_2": tle.line2,
                    "epoch": r.get("EPOCH"),
                    "source": "Space-Track",
                    "retrieved_at": r.get("CREATION_DATE")
                }
                valid_records.append(normalized)
            except Exception as e:
                invalid_count += 1
                
        logger.info(f"Validation complete. Valid: {len(valid_records)}, Invalid: {invalid_count}")
        
        # Cache to live_orbitals.json
        os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
        with open(self.cache_path, "w") as f:
            json.dump(valid_records, f, indent=2)
            
        return valid_records

