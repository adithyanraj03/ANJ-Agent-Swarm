from abc import ABC, abstractmethod
from typing import Dict, Any, AsyncGenerator

class BackendConfig(ABC):
    pass

class InferenceBackend(ABC):
    """Abstract base class for inference backends (vLLM, llama.cpp, Ollama)."""
    
    @abstractmethod
    async def load_model(self, model_id: str, vram_budget_gb: float) -> bool:
        pass
        
    @abstractmethod
    async def unload_model(self) -> bool:
        pass
        
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        pass
        
    @abstractmethod
    async def generate_stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        pass
