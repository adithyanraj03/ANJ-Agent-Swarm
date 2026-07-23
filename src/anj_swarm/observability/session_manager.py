import uuid
import os
import json
from datetime import datetime
from pathlib import Path

class SessionManager:
    """Manages session lifecycle and persistent storage of artifacts."""
    
    def __init__(self, base_dir: str = "~/.anj_swarm/sessions"):
        self.base_dir = Path(os.path.expanduser(base_dir))
        self.current_session_id = None
        self.session_dir = None
        
    def start_session(self, metadata: dict) -> str:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.current_session_id = f"{timestamp}_{uuid.uuid4().hex[:6]}"
        self.session_dir = self.base_dir / self.current_session_id
        
        # Create directory structure
        self.session_dir.mkdir(parents=True, exist_ok=True)
        (self.session_dir / "agent_outputs").mkdir(exist_ok=True)
        (self.session_dir / "tool_results").mkdir(exist_ok=True)
        (self.session_dir / "state_snapshots").mkdir(exist_ok=True)
        
        # Save metadata
        with open(self.session_dir / "meta.json", "w") as f:
            json.dump(metadata, f, indent=2)
            
        return self.current_session_id
        
    def save_agent_output(self, agent_id: str, content: str, extension: str = "md"):
        if not self.session_dir:
            return
        filename = f"{agent_id}_{uuid.uuid4().hex[:4]}.{extension}"
        with open(self.session_dir / "agent_outputs" / filename, "w") as f:
            f.write(content)
