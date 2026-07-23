from typing import Dict, Any
from ..core.agent import BaseAgent

class PlannerAgent(BaseAgent):
    """Breaks down complex tasks into subtasks."""
    
    def __init__(self):
        super().__init__(
            name="Planner",
            role="Strategic Task Decomposition",
            model_slot="planner" # Uses DeepSeek-R1 32B
        )
        self.system_prompt = (
            "You are the master planner for an autonomous swarm of AI agents. "
            "Your job is to analyze the user's request and break it down into "
            "a sequence of discrete subtasks."
        )
        
    async def process(self, state: Dict[str, Any], context: Any) -> Dict[str, Any]:
        """Generate a plan and update the swarm state."""
        # This would call the LLM using self.model_slot backend
        task = state.get("task", "")
        plan = [f"Subtask 1 for {task}", f"Subtask 2 for {task}"]
        
        return {"plan": plan, "current_step": 0}
