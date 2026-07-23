from pydantic import BaseModel, Field
from typing import Dict

class ModelSlot(BaseModel):
    """Configuration for a specific model slot in the GPU."""
    name: str
    repo_id: str
    filename: str
    vram_budget_gb: float
    backend: str
    max_batch_size: int = 1
    max_context_length: int = 8192

class GPUConfig(BaseModel):
    """Global GPU configuration for the swarm."""
    total_vram_gb: float = 32.0  # Target RTX 5090
    max_power_limit_w: float = 575.0
    temperature_target_c: int = 75
    
    slots: Dict[str, ModelSlot] = Field(default_factory=dict)
    
    @classmethod
    def rtx5090_default(cls) -> "GPUConfig":
        """Returns the default optimal configuration for an RTX 5090 32GB."""
        config = cls()
        config.slots = {
            "planner": ModelSlot(
                name="planner",
                repo_id="lmstudio-community/DeepSeek-R1-Distill-Qwen-32B-GGUF",
                filename="DeepSeek-R1-Distill-Qwen-32B-Q4_K_M.gguf",
                vram_budget_gb=20.0,
                backend="llamacpp"
            ),
            "coder": ModelSlot(
                name="coder",
                repo_id="bartowski/gemma-2-9b-it-GGUF",
                filename="gemma-2-9b-it-Q4_K_M.gguf",
                vram_budget_gb=8.0,
                backend="llamacpp"
            ),
            "embedder": ModelSlot(
                name="embedder",
                repo_id="nomic-ai/nomic-embed-text-v1.5-GGUF",
                filename="nomic-embed-text-v1.5.Q4_K_M.gguf",
                vram_budget_gb=0.2,
                backend="llamacpp"
            )
        }
        return config
