from importlib.metadata import entry_points
from typing import Dict, List, Optional

from soikproject.api.services.plugin import Plugin

DATASOURCE_GROUP = "soikproject.datasource"
VISUALIZER_GROUP = "soikproject.visualizer"

class PluginService:
    def __init__(self):
        self.plugins: Dict[str, List[Plugin]] = {}

    def load_plugins(self, group: str):
        """Load installed entry-points for `group` and instantiate them."""
        self.plugins[group] = []
        try:
            eps = entry_points()
            if hasattr(eps, "select"):
                entries = eps.select(group=group)
            else:
                entries = entry_points(group=group)
        except Exception:
            entries = []

        for ep in entries:
            cls = ep.load()     
            instance: Plugin = cls() 
            self.plugins[group].append(instance)

    def get_plugin(self, group: str, identifier: str) -> Optional[Plugin]:
        for p in self.plugins.get(group, []):
            if p.identifier() == identifier:
                return p
        return None