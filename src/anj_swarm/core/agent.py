from typing import Any, Callable, Dict, List, Optional
from abc import ABC, abstractmethod

class BaseAgent(ABC):
    """Abstract base class for all swarm agents."""
    
    def __init__(self, name: str, role: str, model_slot: str):
        self.name = name
        self.role = role
        self.model_slot = model_slot  # e.g., 'planner', 'coder', 'embedder'
        self.system_prompt: str = ""
        self.tools: List[Any] = []
        
    @abstractmethod
    async def process(self, state: Dict[str, Any], context: Any) -> Dict[str, Any]:
        """Process the current state and return an updated state."""
        pass

def agent(name: str, role: str, model_slot: str):
    """Decorator to easily create functional agents."""
    def decorator(func: Callable):
        class FunctionalAgent(BaseAgent):
            def __init__(self):
                super().__init__(name=name, role=role, model_slot=model_slot)
            
            async def process(self, state: Dict[str, Any], context: Any) -> Dict[str, Any]:
                return await func(state, context)
                
        return FunctionalAgent()
    return decorator
