import json
import os
from typing import Dict, List, Optional, Tuple
from soikproject.api.model.node import Node
from soikproject.api.model.edge import Edge

# Get the base directory of the project, assuming graph_manager.py is within soikproject-platform/soikproject/platform/
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", "..", "..")) # Navigate up to SOiK_Project/
WORKSPACES_FILE = os.path.join(PROJECT_ROOT, "workspaces.json")

class GraphManager:
    _instance: Optional['GraphManager'] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GraphManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.workspaces: Dict[str, Dict[str, Node]] = {}
        self.workspaces_edges: Dict[str, Dict[str, Edge]] = {}
        self.active_workspace_name: Optional[str] = None
        print(f"GraphManager: Loading workspaces from {WORKSPACES_FILE}") # Debug print
        self.load_workspaces()
        print(f"GraphManager: Active workspace after load: {self.active_workspace_name}") # Debug print
        self._initialized = True

    def _get_active_graph(self) -> Tuple[Dict[str, Node], Dict[str, Edge]]:
        """Helper to get the current active graph nodes and edges."""
        if not self.active_workspace_name or self.active_workspace_name not in self.workspaces:
            # If no active workspace, but there are workspaces, try to set the first one as active
            if not self.active_workspace_name and self.workspaces:
                first_workspace = next(iter(self.workspaces.keys()))
                self.set_active_workspace(first_workspace)
                print(f"GraphManager: Automatically set active workspace to {first_workspace}")
                return (self.workspaces[first_workspace], self.workspaces_edges[first_workspace])
            raise ValueError("No active workspace selected or active workspace not found.")
        return (
            self.workspaces[self.active_workspace_name],
            self.workspaces_edges[self.active_workspace_name]
        )
    
    def get_active_workspace_name(self) -> Optional[str]:
        return self.active_workspace_name

    def get_all_workspace_names(self) -> List[str]:
        return list(self.workspaces.keys())

    def set_active_workspace(self, workspace_name: str):
        if workspace_name not in self.workspaces:
            raise ValueError(f"Workspace '{workspace_name}' not found.")
        self.active_workspace_name = workspace_name
        self.save_workspaces()
        print(f"GraphManager: Active workspace set to {workspace_name}") # Debug print

    def add_workspace(self, workspace_name: str):
        if workspace_name in self.workspaces:
            raise ValueError(f"Workspace '{workspace_name}' already exists.")
        self.workspaces[workspace_name] = {}
        self.workspaces_edges[workspace_name] = {}
        if not self.active_workspace_name: # Set as active if it's the first one
            self.active_workspace_name = workspace_name
        self.save_workspaces()
        print(f"GraphManager: Workspace '{workspace_name}' added. Active: {self.active_workspace_name}") # Debug print

    def remove_workspace(self, workspace_name: str):
        if workspace_name not in self.workspaces:
            raise ValueError(f"Workspace '{workspace_name}' not found.")
        if self.active_workspace_name == workspace_name:
            remaining_workspaces = [ws for ws in self.workspaces.keys() if ws != workspace_name]
            self.active_workspace_name = remaining_workspaces[0] if remaining_workspaces else None

        del self.workspaces[workspace_name]
        del self.workspaces_edges[workspace_name]
        self.save_workspaces()
        print(f"GraphManager: Workspace '{workspace_name}' removed. New active: {self.active_workspace_name}") # Debug print

    def save_workspaces(self):
        all_workspaces_data = {}
        for ws_name, nodes_dict in self.workspaces.items():
            edges_dict = self.workspaces_edges.get(ws_name, {})
            all_workspaces_data[ws_name] = {
                "nodes": [node.to_dict() for node in nodes_dict.values()],
                "edges": [edge.to_dict() for edge in edges_dict.values()]
            }
        
        saved_data = {
            "active_workspace": self.active_workspace_name,
            "workspaces": all_workspaces_data
        }
        print(f"GraphManager: Saving workspaces to {WORKSPACES_FILE}") # Debug print
        with open(WORKSPACES_FILE, 'w') as f:
            json.dump(saved_data, f, indent=4)

    def load_workspaces(self):
        try:
            with open(WORKSPACES_FILE, 'r') as f:
                saved_data = json.load(f)
            
            self.active_workspace_name = saved_data.get("active_workspace")
            all_workspaces_data = saved_data.get("workspaces", {})

            self.workspaces.clear()
            self.workspaces_edges.clear()

            for ws_name, graph_data in all_workspaces_data.items():
                self.workspaces[ws_name] = {}
                self.workspaces_edges[ws_name] = {}

                for node_data in graph_data.get("nodes", []):
                    node = Node.from_dict(node_data)
                    self.workspaces[ws_name][node.id] = node
                
                for edge_data in graph_data.get("edges", []):
                    # Ensure edge ID is cast to string during deserialization
                    edge_data["id"] = str(edge_data["id"])
                    edge = Edge.from_dict(edge_data, self.workspaces[ws_name])
                    self.workspaces_edges[ws_name][edge.id] = edge
            print(f"GraphManager: Workspaces loaded successfully. Active: {self.active_workspace_name}") # Debug print

        except FileNotFoundError:
            print(f"GraphManager: {WORKSPACES_FILE} not found. Starting with empty workspaces.") # Debug print
            pass # Start with empty workspaces
        except Exception as e:
            print(f"GraphManager: Error loading workspaces from {WORKSPACES_FILE}: {e}") # Debug print
            self.workspaces.clear()
            self.workspaces_edges.clear()
            self.active_workspace_name = None


    def add_node(self, node: Node):
        # Ensure node.id is a string when adding
        if not isinstance(node.id, str):
            node.id = str(node.id)

        nodes, _ = self._get_active_graph()
        if node.id in nodes:
            raise ValueError(f"Node with ID {node.id} already exists in active workspace.")
        nodes[node.id] = node
        self.save_workspaces()

    def get_node(self, node_id: str) -> Optional[Node]:
        # Ensure node_id is a string for lookup
        node_id = str(node_id)
        try:
            nodes, _ = self._get_active_graph()
            return nodes.get(node_id)
        except ValueError: # No active workspace
            return None

    def update_node(self, node_id: str, **kwargs):
        # Ensure node_id is a string for lookup
        node_id = str(node_id)
        nodes, _ = self._get_active_graph()
        node = nodes.get(node_id)
        if not node:
            raise ValueError(f"Node with ID {node_id} not found in active workspace.")

        for key, value in kwargs.items():
            if hasattr(node, key):
                setattr(node, key, value)
        self.save_workspaces()

    def delete_node(self, node_id: str):
        # Ensure node_id is a string for lookup
        node_id = str(node_id)
        nodes, edges = self._get_active_graph()
        if node_id not in nodes:
            raise ValueError(f"Node with ID {node_id} not found in active workspace.")

        for edge in edges.values():
            if edge.source.id == node_id or edge.target.id == node_id:
                raise ValueError(f"Node {node_id} is connected to edge {edge.id} and cannot be deleted.")

        del nodes[node_id]
        self.save_workspaces()

    def add_edge(self, edge: Edge):
        # Ensure edge.id is a string when adding
        if not isinstance(edge.id, str):
            edge.id = str(edge.id)

        nodes, edges = self._get_active_graph()
        if edge.id in edges:
            raise ValueError(f"Edge with ID {edge.id} already exists in active workspace.")
    
        # Ensure source and target node IDs are strings for lookup
        source_node_id = str(edge.source.id)
        target_node_id = str(edge.target.id)

        if source_node_id not in nodes or target_node_id not in nodes: # Check if source/target nodes exist
            raise ValueError("Source or target node for edge not found in active workspace.")
        edges[edge.id] = edge
        self.save_workspaces()

    def get_edge(self, edge_id: str) -> Optional[Edge]:
        # Ensure edge_id is a string for lookup
        edge_id = str(edge_id)
        try:
            _, edges = self._get_active_graph()
            return edges.get(edge_id)
        except ValueError: # No active workspace
            return None

    def update_edge(self, edge_id: str, **kwargs):
        # Ensure edge_id is a string for lookup
        edge_id = str(edge_id)
        _, edges = self._get_active_graph()
        edge = edges.get(edge_id)
        if not edge:
            raise ValueError(f"Edge with ID {edge_id} not found in active workspace.")

        for key, value in kwargs.items():
            if hasattr(edge, key):
                setattr(edge, key, value)
        self.save_workspaces()

    def delete_edge(self, edge_id: str):
        # Ensure edge_id is a string for lookup
        edge_id = str(edge_id)
        _, edges = self._get_active_graph()
        if edge_id not in edges:
            raise ValueError(f"Edge with ID {edge_id} not found in active workspace.")
        del edges[edge_id]
        self.save_workspaces()

    def filter_graph(self, query: str) -> Tuple[Dict[str, Node], Dict[str, Edge]]:
        nodes, edges = self._get_active_graph()
        # TODO: Implement graph filtering logic based on the query.
        return nodes, edges

    def search_graph(self, query: str) -> Tuple[Dict[str, Node], Dict[str, Edge]]:
        nodes, edges = self._get_active_graph()
        # TODO: Implement graph searching logic based on the query.
        return nodes, edges

    def clear_graph(self):
        if self.active_workspace_name and self.active_workspace_name in self.workspaces:
            self.workspaces[self.active_workspace_name].clear()
            self.workspaces_edges[self.active_workspace_name].clear()
            self.save_workspaces()
        else:
            raise ValueError("No active workspace to clear.")
