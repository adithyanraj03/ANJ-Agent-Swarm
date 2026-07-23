from typing import Dict, Any

class TokenTracker:
    """Tracks per-agent, per-model, and per-session token accounting."""
    
    def __init__(self):
        self.usage = {}
        # Simple cost assumptions for local inference vs GPT-4o (per 1M tokens)
        self.R1_32B_COST_SAVINGS = {"input": 5.0, "output": 15.0} 
        self.GEMMA_12B_COST_SAVINGS = {"input": 2.5, "output": 10.0}
        
    def record(self, agent_id: str, model_slot: str, input_tokens: int, output_tokens: int):
        if agent_id not in self.usage:
            self.usage[agent_id] = {"input": 0, "output": 0, "total": 0, "slot": model_slot}
            
        self.usage[agent_id]["input"] += input_tokens
        self.usage[agent_id]["output"] += output_tokens
        self.usage[agent_id]["total"] += (input_tokens + output_tokens)
        
    def get_agent_usage(self, agent_id: str) -> Dict[str, Any]:
        return self.usage.get(agent_id, {"input": 0, "output": 0, "total": 0})
        
    def get_session_usage(self) -> Dict[str, Any]:
        total_input = sum(v["input"] for v in self.usage.values())
        total_output = sum(v["output"] for v in self.usage.values())
        return {
            "total_input": total_input,
            "total_output": total_output,
            "total": total_input + total_output,
            "agents": self.usage
        }
