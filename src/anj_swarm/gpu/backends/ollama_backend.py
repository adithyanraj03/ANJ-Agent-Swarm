import asyncio
import logging
from .base import InferenceBackend
from typing import AsyncGenerator

logger = logging.getLogger(__name__)

class OllamaBackend(InferenceBackend):
    """Ollama REST API implementation."""
    
    def __init__(self):
        self.model = None
        
    async def load_model(self, model_id: str, vram_budget_gb: float) -> bool:
        logger.info(f"Loading {model_id} via Ollama...")
        await asyncio.sleep(0.5)
        self.model = model_id
        return True
        
    async def unload_model(self) -> bool:
        logger.info("Unloading Ollama model...")
        self.model = None
        return True
        
    async def generate(self, prompt: str, **kwargs) -> str:
        return "This is a response from Ollama."
        
    async def generate_stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        tokens = ["This ", "is ", "a ", "streaming ", "response ", "from ", "Ollama."]
        for t in tokens:
            await asyncio.sleep(0.1)
            yield t
