from django.shortcuts import render
from datasource.json.datasource import JsonDatasource
from soikproject.datasource_xml.xml_graph_datasource import XmlGraphDataSource
import json

# Create your views here.
def main(request):
    # Load data from datasource (returns tuple of nodes, edges)
    raw_data = JsonDatasource().load()
    nodes_list, edges_list = raw_data

    # Convert Node objects to dictionaries
    nodes = []
    for node in nodes_list:
        node_dict = {'id': str(getattr(node, 'id', str(node)))}

        # Add optional properties if they exist, ensuring they're primitive values
        if hasattr(node, 'name'):
            value = getattr(node, 'name')
            node_dict['name'] = str(value) if value is not None else None
        if hasattr(node, 'type'):
            value = getattr(node, 'type')
            node_dict['type'] = str(value) if value is not None else None
        if hasattr(node, 'address'):
            value = getattr(node, 'address')
            node_dict['address'] = str(value) if value is not None else None
        if hasattr(node, 'label'):
            value = getattr(node, 'label')
            node_dict['label'] = str(value) if value is not None else None

        nodes.append(node_dict)

    # Convert Edge objects to dictionaries
    edges = []
    for edge in edges_list:
        # Ensure source and target are string IDs, not object references
        source = getattr(edge, 'source', '')
        target = getattr(edge, 'target', '')

        edge_dict = {
            'source': str(source.id if hasattr(source, 'id') else source),
            'target': str(target.id if hasattr(target, 'id') else target)
        }

        # Add optional properties if they exist, ensuring they're primitive values
        if hasattr(edge, 'id'):
            value = getattr(edge, 'id')
            edge_dict['id'] = str(value) if value is not None else None
        if hasattr(edge, 'distance_km'):
            value = getattr(edge, 'distance_km')
            edge_dict['distance_km'] = float(value) if value is not None else None
        if hasattr(edge, 'travel_time_min'):
            value = getattr(edge, 'travel_time_min')
            edge_dict['travel_time_min'] = float(value) if value is not None else None

        edges.append(edge_dict)

    # Create the graph data structure
    graph_data = {
        'nodes': nodes,
        'edges': edges
    }

    # Convert to JSON string
    graph_json = json.dumps(graph_data)
    return render(request, "main-layout.html", {"graph_json": graph_json})
