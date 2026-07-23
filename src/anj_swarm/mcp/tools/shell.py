import asyncio
from typing import Dict, Any

async def run_shell(command: str) -> Dict[str, Any]:
    """Execute shell command."""
    # Use asyncio.create_subprocess_shell
    return {
        "stdout": "Mock command output",
        "stderr": "",
        "exit_code": 0
    }
