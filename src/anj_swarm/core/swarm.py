import asyncio
from typing import Any, Dict, Optional
from .graph import SwarmGraph
from .state import SwarmState
from .message import MessageBus

class Swarm:
    """Orchestrator that executes the swarm graph."""
    
    def __init__(self, graph: SwarmGraph):
        self.graph = graph
        self.bus = MessageBus()
        self.state = SwarmState()
        
    async def run(self, initial_inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the swarm workflow."""
        self.graph.validate()
        
        # Initialize state
        self.state.update(initial_inputs)
        
        current_node = self.graph.entry_point
        
        while current_node:
            node = self.graph.nodes[current_node]
            
            # Execute node handler (could be an Agent or a regular function)
            if hasattr(node.handler, "process"):
                # It's an agent
                result = await node.handler.process(self.state.data, context=self.bus)
            else:
                # It's a standard callable
                result = await node.handler(self.state.data, context=self.bus)
                
            self.state.update(result)
            
            # Determine next node based on edges and conditions
            next_node = None
            edges = self.graph.edges.get(current_node, [])
            
            if not edges:
                break # End of workflow
                
            for target, condition in edges:
                if condition is None or condition(self.state.data):
                    next_node = target
                    break
                    
            if next_node is None and edges:
                # Fallback to first unconditional edge if exists, else break
                unconditional_edges = [t for t, c in edges if c is None]
                if unconditional_edges:
                    next_node = unconditional_edges[0]
                else:
                    break
                    
            current_node = next_node
            
        return self.state.data
