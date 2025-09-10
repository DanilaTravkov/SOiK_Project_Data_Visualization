from dataclasses import dataclass
from typing import Optional, Dict


@dataclass
class Node:
    id: str  # Ensure ID is always a string
    type: str
    name: str
    address: Optional[str]

    def to_dict(self):
        return {
            "id": self.id,
            "type": self.type,
            "name": self.name,
            "address": self.address
        }

    @classmethod
    def from_dict(cls, data: dict):
        # Ensure ID is converted to string when deserializing
        data["id"] = str(data["id"])
        return cls(**data)