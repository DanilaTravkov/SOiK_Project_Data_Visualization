from dataclasses import dataclass
from typing import Dict, Optional
from .node import Node


@dataclass
class Edge:
    id: str  # Ensure ID is always a string
    source: Node
    target: Node
    distance_km: Optional[int]
    travel_time_min: Optional[int]

    def to_dict(self):
        return {
            "id": self.id,
            "source": self.source.id,
            "target": self.target.id,
            "distance_km": self.distance_km,
            "travel_time_min": self.travel_time_min
        }

    @classmethod
    def from_dict(cls, data: dict, nodes: Dict[str, Node]):
        # Ensure ID is converted to string when deserializing
        edge_id = str(data["id"])
        # Ensure source/target IDs are strings for lookup
        source_node_id = str(data["source"])
        target_node_id = str(data["target"])

        source_node = nodes.get(source_node_id)
        target_node = nodes.get(target_node_id)

        if not source_node or not target_node:
            raise ValueError("Source or target node not found during edge deserialization.")

        return cls(
            id=edge_id,
            source=source_node,
            target=target_node,
            distance_km=data.get("distance_km"),
            travel_time_min=data.get("travel_time_min")
        )