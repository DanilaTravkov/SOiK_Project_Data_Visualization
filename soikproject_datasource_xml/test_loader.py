
import sys, os
sys.path.append(os.path.abspath("../soikproject-api"))
sys.path.append(os.path.abspath("."))  

from soikproject.api.model.node import Node
from soikproject.api.model.edge import Edge
from soikproject.api.services.plugin import DataSourcePlugin
from soikproject.datasource_xml.xml_graph_datasource import XmlGraphDataSource
ds = XmlGraphDataSource()
nodes, edges = ds.load("test_graph.xml")

print("Узлы:")
for n in nodes:
    print(n.id, n.name, n.type, n.address)

print("\nРёбра:")
for e in edges:
    print(
        f"{e.id}: {e.source.name} -> {e.target.name}, "
        f"Distance: {e.distance_km} km, "
        f"Travel time: {e.travel_time_min} min"
    )