import json
import logging
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class SwarmEvent:
    timestamp: str
    session_id: str
    event_type: str
    agent_id: Optional[str]
    agent_role: Optional[str]
    model_slot: Optional[str]
    data: Dict[str, Any]
    
    tokens_input: Optional[int] = None
    tokens_output: Optional[int] = None
    tokens_total: Optional[int] = None
    latency_ms: Optional[float] = None
    generation_ms: Optional[float] = None

class EventLogger:
    """Logs structured JSONL events to disk and optionally broadcasts them."""
    
    def __init__(self, log_dir: str):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_session_file = None
        
    def start_session(self, session_id: str):
        self.current_session_file = self.log_dir / f"{session_id}_events.jsonl"
        
    def log(self, event: SwarmEvent):
        if not self.current_session_file:
            return
            
        # Ensure timestamp is string for JSON serialization
        if isinstance(event.timestamp, datetime):
            event.timestamp = event.timestamp.isoformat()
            
        try:
            with open(self.current_session_file, "a") as f:
                f.write(json.dumps(asdict(event)) + "\n")
        except Exception as e:
            logger.error(f"Failed to log event: {e}")
