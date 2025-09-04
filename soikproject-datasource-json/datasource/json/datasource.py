import json

from soikproject.api.services.plugin import DataSourcePlugin

from .mappers import convert_json_to_entity
import os

class JsonDatasource(DataSourcePlugin):

    @property
    def filepath(self):
        return os.path.join(os.path.dirname(__file__), 'data.json')

    def name(self):
        return "Json datasource"

    def identifier(self):
        return "datasource_json"

    def load(self):
        with open(self.filepath, 'r') as f:
            json_data = json.load(f)
            print(json_data)
            nodes, edges = convert_json_to_entity(json_data)
            return nodes, edges
