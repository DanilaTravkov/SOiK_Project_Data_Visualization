from soikproject.api.model.edge import Edge
from soikproject.api.model.node import Node

def convert_json_to_entity(json_data):
    node_map = {}
    for node_dict in json_data['nodes']:
        node = Node(
            id=node_dict['id'],
            type=node_dict['type'],
            name=node_dict['name']
            address=node_dict['address']
        )
        node_map[node_dict['id']] = node
    
    edges = []
    for edge_dict in json_data['edges']:
        edge = Edge(
            id=edge_dict['id'],
            source=node_map[edge_dict['source']],
            target=node_map[edge_dict['target']],
            distance_km=edge_dict['distance_km'],
            travel_time_min=edge_dict['travel_time_min']
        )
        edges.append(edge)
    
    return list(node_map.values()), edges
