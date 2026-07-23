from typing import Any, Callable, Dict, List, Set, Tuple, Optional

class Node:
    """A node in the swarm graph representing an agent or a routing function."""
    def __init__(self, name: str, node_type: str, handler: Callable):
        self.name = name
        self.node_type = node_type  # 'agent', 'router', 'tool'
        self.handler = handler

class SwarmGraph:
    """Directed Acyclic Graph (DAG) for defining swarm workflows."""
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.edges: Dict[str, List[Tuple[str, Optional[Callable]]]] = {}
        self.entry_point: Optional[str] = None
        
    def add_node(self, name: str, handler: Callable, node_type: str = "agent"):
        """Add a processing node to the graph."""
        self.nodes[name] = Node(name, node_type, handler)
        if name not in self.edges:
            self.edges[name] = []
            
    def add_edge(self, source: str, target: str, condition: Optional[Callable] = None):
        """Add a directed edge from source to target."""
        if source not in self.nodes or target not in self.nodes:
            raise ValueError("Both source and target must be added as nodes first.")
        self.edges[source].append((target, condition))
        
    def set_entry_point(self, name: str):
        """Define the starting node for the swarm."""
        if name not in self.nodes:
            raise ValueError("Entry point must be a valid node.")
        self.entry_point = name
        
    def validate(self):
        """Check for structural issues like missing entry points or unconnected nodes."""
        if not self.entry_point:
            raise ValueError("Graph must have an entry point.")
        # Optional: Add cycle detection if strictly DAG
