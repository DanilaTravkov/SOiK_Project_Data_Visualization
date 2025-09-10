from django.shortcuts import render
from soikproject.platform.graph_manager import GraphManager
import json

graph_manager = GraphManager()

# Create your views here.
def main(request):
    graph_manager.load_workspaces() # Load latest state from file
    # Get active graph from GraphManager
    try:
        nodes_dict, edges_dict = graph_manager._get_active_graph()
    except ValueError:
        nodes_dict = {}
        edges_dict = {}

    # Convert Node objects to dictionaries
    nodes = []
    for node in nodes_dict.values():
        nodes.append(node.to_dict())

    # Convert Edge objects to dictionaries
    edges = []
    for edge in edges_dict.values():
        edges.append(edge.to_dict())

    # Create the graph data structure
    graph_data = {
        'nodes': nodes,
        'edges': edges,
        'active_workspace': graph_manager.get_active_workspace_name()
    }

    # Convert to JSON string
    graph_json = json.dumps(graph_data)
    return render(request, "main-layout.html", {"graph_json": graph_json})
