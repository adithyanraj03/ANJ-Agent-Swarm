from typing import Dict, Any
from ..core.agent import BaseAgent

class ResearcherAgent(BaseAgent):
    """Gathers information and context for tasks."""
    
    def __init__(self):
        super().__init__(
            name="Researcher",
            role="Information Gathering",
            model_slot="planner"
        )
        self.system_prompt = "You are a research agent that finds information."
        
    async def process(self, state: Dict[str, Any], context: Any) -> Dict[str, Any]:
        return {"research_results": "Mock research data."}
