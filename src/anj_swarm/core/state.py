import uuid
from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

class Checkpoint(BaseModel):
    """A snapshot of the swarm state at a point in time."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    state_data: Dict[str, Any]
    metadata: Dict[str, Any] = Field(default_factory=dict)

class SwarmState:
    """Manages the global state of the swarm execution."""
    def __init__(self, session_id: Optional[str] = None):
        self.session_id = session_id or str(uuid.uuid4())
        self.data: Dict[str, Any] = {}
        self.checkpoints: List[Checkpoint] = []
        
    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)
        
    def set(self, key: str, value: Any):
        self.data[key] = value
        
    def update(self, new_data: Dict[str, Any]):
        self.data.update(new_data)
        
    def create_checkpoint(self, metadata: Optional[Dict[str, Any]] = None) -> Checkpoint:
        """Create a snapshot of current state."""
        cp = Checkpoint(
            state_data=self.data.copy(),
            metadata=metadata or {}
        )
        self.checkpoints.append(cp)
        return cp
        
    def restore_checkpoint(self, checkpoint_id: str) -> bool:
        """Restore state to a previous checkpoint."""
        for cp in self.checkpoints:
            if cp.id == checkpoint_id:
                self.data = cp.state_data.copy()
                return True
        return False
