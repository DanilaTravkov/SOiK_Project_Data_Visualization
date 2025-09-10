import xml.etree.ElementTree as ET
from typing import List, Tuple

from soikproject.api.model.node import Node
from soikproject.api.model.edge import Edge
from soikproject.api.services.plugin import DataSourcePlugin



class XmlGraphDataSource(DataSourcePlugin):
    def name(self) -> str:
        return "XML Graph DataSource"

    def identifier(self) -> str:
        return "datasource_xml_graph"

    def load(self, path: str) -> Tuple[List[Node], List[Edge]]:
        tree = ET.parse(path)
        root = tree.getroot()

        # namespace from xml
        ns = {"ns": "urn:example:supply-graph"}

        nodes: List[Node] = []
        edges: List[Edge] = []

        # reading nodes
        node_map = {}
        for node_elem in root.find("ns:nodes", ns).findall("ns:node", ns):
            node_id_str = node_elem.attrib["id"] # Read as string
            node_type = node_elem.attrib["type"]
            node_name = node_elem.attrib["name"]
            node_address = node_elem.attrib["address"] 

            node = Node(
                id=node_id_str, # Use string ID
                type=node_type,
                name=node_name,
                address=node_address
            )
            node_map[node_id_str] = node # Store with string key
            nodes.append(node)

        # reading edges
        edge_id_counter = 0 # Use a counter for programmatic IDs
        for edge_elem in root.find("ns:edges", ns).findall("ns:edge", ns):
            source_id_str = edge_elem.attrib["source"] # Read as string
            target_id_str = edge_elem.attrib["target"] # Read as string
            distance_km = int(edge_elem.attrib.get("distance_km", 0))
            travel_time_min = int(edge_elem.attrib.get("travel_time_min", 0))

            source = node_map[source_id_str] # Lookup with string key
            target = node_map[target_id_str] # Lookup with string key

            edge = Edge(
                id=str(edge_id_counter), # Programmatic ID as string
                source=source,
                target=target,
                distance_km=distance_km,
                travel_time_min=travel_time_min
            )
            edges.append(edge)
            edge_id_counter += 1

        return nodes, edges