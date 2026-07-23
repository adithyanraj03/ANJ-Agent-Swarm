import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SwarmMessage(BaseModel):
    """A message passed between agents in the swarm."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str
    receiver_id: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Traceability
    session_id: Optional[str] = None
    step_id: Optional[str] = None

class MessageBus:
    """In-memory bus for routing messages between agents."""
    def __init__(self):
        self.history: List[SwarmMessage] = []
        self.subscribers: Dict[str, List[Any]] = {}

    def subscribe(self, agent_id: str, callback: Any):
        if agent_id not in self.subscribers:
            self.subscribers[agent_id] = []
        self.subscribers[agent_id].append(callback)

    async def publish(self, message: SwarmMessage):
        self.history.append(message)
        
        # Route to specific receiver
        if message.receiver_id in self.subscribers:
            for callback in self.subscribers[message.receiver_id]:
                await callback(message)
                
        # Broadcast to global observers (e.g., dashboard)
        if "*" in self.subscribers:
            for callback in self.subscribers["*"]:
                await callback(message)
