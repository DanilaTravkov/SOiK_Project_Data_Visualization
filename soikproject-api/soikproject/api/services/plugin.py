from abc import abstractmethod, ABC
from typing import List
from soikproject.api.model.node import Node

class Plugin(ABC):
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def identifier(self) -> str:
        pass

class DataSourcePlugin(Plugin):
    @abstractmethod
    def load(self, **kwargs) -> List[Node]:
        pass

class VisualizerPlugin(Plugin):
    @abstractmethod
    def render(self, **kwargs):
        pass