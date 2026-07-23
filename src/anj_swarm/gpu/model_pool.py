import logging
from typing import Dict, Optional
from .config import GPUConfig
from .vram_manager import VRAMManager
from .backends.base import InferenceBackend
from .backends.vllm_backend import VLLMBackend

logger = logging.getLogger(__name__)

class ModelPool:
    """Manages lifecycle of multiple loaded models."""
    
    def __init__(self, config: GPUConfig, vram_manager: VRAMManager):
        self.config = config
        self.vram_manager = vram_manager
        self.active_backends: Dict[str, InferenceBackend] = {}
        
    def _get_backend_instance(self, backend_type: str) -> InferenceBackend:
        if backend_type == "vllm":
            return VLLMBackend()
        # Add others as needed
        from .backends.llamacpp_backend import LlamaCPPBackend
        from .backends.ollama_backend import OllamaBackend
        if backend_type == "llamacpp":
            return LlamaCPPBackend()
        if backend_type == "ollama":
            return OllamaBackend()
        raise ValueError(f"Unknown backend: {backend_type}")

    async def load_slot(self, slot_name: str) -> bool:
        """Load the model for a specific slot into memory."""
        if slot_name not in self.config.slots:
            return False
            
        slot = self.config.slots[slot_name]
        
        # Check VRAM
        if not self.vram_manager.request_allocation(slot_name):
            logger.error(f"Failed to allocate VRAM for {slot_name}")
            return False
            
        try:
            backend = self._get_backend_instance(slot.backend)
            success = await backend.load_model(slot.model_id, slot.vram_budget_gb)
            if success:
                self.active_backends[slot_name] = backend
                return True
        except Exception as e:
            logger.error(f"Error loading model for {slot_name}: {e}")
            
        # Rollback allocation on failure
        self.vram_manager.release_allocation(slot_name)
        return False
        
    async def unload_slot(self, slot_name: str):
        """Unload a model and free VRAM."""
        if slot_name in self.active_backends:
            await self.active_backends[slot_name].unload_model()
            del self.active_backends[slot_name]
            self.vram_manager.release_allocation(slot_name)
            
    def get_backend(self, slot_name: str) -> Optional[InferenceBackend]:
        return self.active_backends.get(slot_name)
