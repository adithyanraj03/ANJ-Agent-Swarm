from typing import Dict, Any

class ModelRegistry:
    """Registry of tested and supported HuggingFace GGUF models."""
    
    SUPPORTED_MODELS = {
        "lmstudio-community/DeepSeek-R1-Distill-Qwen-32B-GGUF": {
            "name": "DeepSeek-R1 32B Distill",
            "type": "planner",
            "recommended_quant": "Q4_K_M",
            "vram_gb": 20.0
        },
        "google/gemma-4-12B-it-qat-q4_0-gguf": {
            "name": "Gemma-4 12B IT",
            "type": "coder",
            "recommended_quant": "Q4_0",
            "vram_gb": 8.0
        },
        "nomic-ai/nomic-embed-text-v1.5-GGUF": {
            "name": "Nomic Embed Text v1.5",
            "type": "embedder",
            "recommended_quant": "Q4_K_M",
            "vram_gb": 0.2
        }
    }
    
    @classmethod
    def get_info(cls, model_id: str) -> Dict[str, Any]:
        return cls.SUPPORTED_MODELS.get(model_id, {})
