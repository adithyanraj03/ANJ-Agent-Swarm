from typing import Dict, Any
from ..core.agent import BaseAgent

class CoderAgent(BaseAgent):
    """Writes code based on requirements."""
    
    def __init__(self):
        super().__init__(
            name="Coder",
            role="Code Generation",
            model_slot="coder" # Uses Gemma-4 12B
        )
        self.system_prompt = "You are an expert programmer."
        
    async def process(self, state: Dict[str, Any], context: Any) -> Dict[str, Any]:
        return {"code": "def hello(): print('Hello World')"}
