from typing import Callable, Dict, Any, List

class ToolRegistry:
    """Manages all available tools for agents (built-in and remote)."""
    
    def __init__(self):
        self.local_tools: Dict[str, Callable] = {}
        self.remote_clients = []
        
    def register(self, name: str, func: Callable):
        """Register a local python function as a tool."""
        self.local_tools[name] = func
        
    def add_mcp_client(self, client: Any):
        """Add an external MCP client to provide remote tools."""
        self.remote_clients.append(client)
        
    async def get_all_tool_schemas(self) -> List[Dict[str, Any]]:
        """Get JSON schemas for all available tools."""
        schemas = []
        # Generate schemas for local tools using inspect/pydantic
        # Fetch schemas from remote clients
        return schemas
        
    async def execute(self, name: str, kwargs: Dict[str, Any]) -> Any:
        """Execute a tool by name."""
        if name in self.local_tools:
            return await self.local_tools[name](**kwargs)
            
        # Check remote clients...
        raise ValueError(f"Tool {name} not found.")
