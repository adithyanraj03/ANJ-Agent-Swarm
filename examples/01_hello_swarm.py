import asyncio
import logging
from anj_swarm.core.graph import SwarmGraph
from anj_swarm.core.swarm import Swarm
from anj_swarm.agents.planner import PlannerAgent
from anj_swarm.agents.coder import CoderAgent
from anj_swarm.models.downloader import ModelDownloader
from anj_swarm.gpu.backends.llamacpp_backend import LlamaCPPBackend

logging.basicConfig(level=logging.INFO)

class RealCoderAgent(CoderAgent):
    def __init__(self, backend):
        super().__init__()
        self.backend = backend
        
    async def process(self, state: dict, context) -> dict:
        task = state.get("task", "")
        prompt = f"<|im_start|>system\n{self.system_prompt}<|im_end|>\n<|im_start|>user\n{task}<|im_end|>\n<|im_start|>assistant\n"
        print(f"\n[CoderAgent] Thinking...")
        code = await self.backend.generate(prompt, max_tokens=100)
        return {"code": code}

async def main():
    # 1. Download a tiny model for quick testing (Qwen2.5 0.5B is ~350MB)
    downloader = ModelDownloader()
    model_path = await downloader.download(
        model_id="Qwen/Qwen2.5-0.5B-Instruct-GGUF", 
        filename="qwen2.5-0.5b-instruct-q4_k_m.gguf"
    )
    
    if not model_path:
        print("Failed to download model.")
        return

    # 2. Load the model into the backend
    backend = LlamaCPPBackend()
    success = await backend.load_model(model_path, vram_budget_gb=1.0)
    
    if not success:
        print("Failed to load model into backend.")
        return

    # 3. Setup the Swarm
    graph = SwarmGraph()
    graph.add_node("planner", PlannerAgent())
    graph.add_node("coder", RealCoderAgent(backend))
    graph.add_edge("planner", "coder")
    graph.set_entry_point("planner")
    
    swarm = Swarm(graph)
    
    print("\nRunning ANJ Swarm Test...")
    result = await swarm.run({"task": "Write a python function that adds two numbers together."})
    
    print("\n--- Final Result ---")
    print(result.get("code"))
    
    # Unload
    await backend.unload_model()

if __name__ == "__main__":
    asyncio.run(main())
