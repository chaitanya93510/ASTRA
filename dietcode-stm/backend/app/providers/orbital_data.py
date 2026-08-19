from abc import ABC, abstractmethod
from typing import List, Any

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
    Local/Synthetic provider implementation (unimplemented for Phase 0).
    """
    
    def fetch_data(self) -> List[Any]:
        raise NotImplementedError("LocalDataProvider is not yet implemented.")


class SpaceTrackProvider(OrbitalDataProvider):
    """
    Space-Track API provider implementation (unimplemented for Phase 0).
    """
    
    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        
    def fetch_data(self) -> List[Any]:
        raise NotImplementedError("SpaceTrackProvider is not yet implemented.")
