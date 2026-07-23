from typing import Dict, Any
from ..core.agent import BaseAgent

class SummarizerAgent(BaseAgent):
    """Produces the final report and synthesis."""
    
    def __init__(self):
        super().__init__(
            name="Summarizer",
            role="Synthesis and Reporting",
            model_slot="planner"
        )
        self.system_prompt = "You summarize the work done by the swarm."
        
    async def process(self, state: Dict[str, Any], context: Any) -> Dict[str, Any]:
        return {"summary": "The swarm successfully completed the task."}
