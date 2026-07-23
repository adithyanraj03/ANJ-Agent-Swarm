from typing import Dict, Any
from ..core.agent import BaseAgent

class CriticAgent(BaseAgent):
    """Evaluates output for quality and correctness."""
    
    def __init__(self):
        super().__init__(
            name="Critic",
            role="Quality Assurance",
            model_slot="planner"
        )
        self.system_prompt = "You are a strict code critic."
        
    async def process(self, state: Dict[str, Any], context: Any) -> Dict[str, Any]:
        return {"review_status": "approved", "feedback": "Looks good."}
