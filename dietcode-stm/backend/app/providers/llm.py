from abc import ABC, abstractmethod

class LLMProvider(ABC):
    """
    Abstract base class for LLM providers.
    Ensures the agent layer does not depend directly on a specific LLM implementation.
    """
    
    @abstractmethod
    def generate_response(self, prompt: str) -> str:
        """Generate a response given a prompt."""
        pass


class GeminiProvider(LLMProvider):
    """
    Gemini provider implementation (unimplemented for Phase 0).
    Initial LLM provider for the project.
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        
    def generate_response(self, prompt: str) -> str:
        raise NotImplementedError("GeminiProvider is not yet implemented.")


class OpenAIProvider(LLMProvider):
    """
    OpenAI provider implementation (unimplemented for Phase 0).
    Included for future flexibility.
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        
    def generate_response(self, prompt: str) -> str:
        raise NotImplementedError("OpenAIProvider is not yet implemented.")
