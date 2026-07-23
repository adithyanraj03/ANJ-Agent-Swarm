import json
from pathlib import Path

class SessionExporter:
    """Exports session data to various formats."""
    
    def __init__(self, session_dir: str):
        self.session_dir = Path(session_dir)
        
    def export_json(self, output_path: str):
        """Export session as a single JSON file."""
        pass
        
    def export_html(self, output_path: str):
        """Export session as a self-contained HTML report."""
        pass
        
    def export_markdown(self, output_path: str):
        """Export session summary as Markdown."""
        pass
