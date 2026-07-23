import time
from typing import Dict, Any, Callable
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ToolTrace:
    tool_name: str
    agent_id: str
    arguments: Dict[str, Any]
    result: Any
    result_size_bytes: int
    success: bool
    error: str | None
    duration_ms: float
    timestamp: str

class ToolTracer:
    """Traces tool executions for observability."""
    
    def __init__(self):
        self.traces = []
        
    async def trace(self, tool_func: Callable, agent_id: str, **kwargs) -> Any:
        start_time = time.time()
        success = True
        error_msg = None
        result = None
        
        try:
            result = await tool_func(**kwargs)
            return result
        except Exception as e:
            success = False
            error_msg = str(e)
            raise e
        finally:
            duration = (time.time() - start_time) * 1000
            
            # Truncate result if too large for logging
            result_size = len(str(result).encode('utf-8')) if result else 0
            safe_result = result if result_size < 5000 else f"<Result too large: {result_size} bytes>"
            
            trace = ToolTrace(
                tool_name=tool_func.__name__,
                agent_id=agent_id,
                arguments=kwargs,
                result=safe_result,
                result_size_bytes=result_size,
                success=success,
                error=error_msg,
                duration_ms=duration,
                timestamp=datetime.utcnow().isoformat()
            )
            self.traces.append(trace)
