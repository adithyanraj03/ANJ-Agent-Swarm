import asyncio
import logging
import time
from typing import AsyncGenerator
from .base import InferenceBackend

logger = logging.getLogger(__name__)

class LlamaCPPBackend(InferenceBackend):
    """llama.cpp implementation for GGUF native inference."""
    
    def __init__(self):
        self.model_id = None
        self.llm = None
        
    async def load_model(self, model_id: str, vram_budget_gb: float) -> bool:
        logger.info(f"Loading {model_id} via llama.cpp with {vram_budget_gb}GB budget...")
        try:
            from llama_cpp import Llama
            
            # Note: For this to work, model_id must be a local file path
            # The model_pool should have called the downloader and passed the local path here.
            # In anj_swarm context, model_id is actually the path to the downloaded GGUF.
            self.model_id = model_id
            
            # Using asyncio.to_thread because loading the model blocks the event loop
            self.llm = await asyncio.to_thread(
                Llama,
                model_path=model_id,
                n_gpu_layers=-1, # -1 loads all layers to GPU
                n_ctx=8192,
                verbose=False
            )
            return True
        except ImportError:
            logger.error("llama-cpp-python is not installed. Please install it with: pip install llama-cpp-python")
            return False
        except Exception as e:
            logger.error(f"Failed to load model {model_id}: {e}")
            return False
        
    async def unload_model(self) -> bool:
        logger.info(f"Unloading llama.cpp model: {self.model_id}")
        self.llm = None
        self.model_id = None
        return True
        
    async def generate(self, prompt: str, **kwargs) -> str:
        if not self.llm:
            raise RuntimeError("Model is not loaded.")
            
        def _generate():
            return self.llm(
                prompt,
                max_tokens=kwargs.get("max_tokens", 512),
                temperature=kwargs.get("temperature", 0.7),
                echo=False
            )
            
        response = await asyncio.to_thread(_generate)
        return response["choices"][0]["text"].strip()
        
    async def generate_stream(self, prompt: str, **kwargs) -> AsyncGenerator[str, None]:
        if not self.llm:
            raise RuntimeError("Model is not loaded.")
            
        def _stream():
            return self.llm(
                prompt,
                max_tokens=kwargs.get("max_tokens", 512),
                temperature=kwargs.get("temperature", 0.7),
                stream=True,
                echo=False
            )
            
        stream_gen = await asyncio.to_thread(_stream)
        for chunk in stream_gen:
            text = chunk["choices"][0].get("text", "")
            if text:
                yield text
