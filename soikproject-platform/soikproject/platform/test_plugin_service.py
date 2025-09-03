
from soikproject.platform.plugin_service import PluginService
ps = PluginService()
ps.load_plugins("soikproject.datasource")
print([p.identifier() for p in ps.plugins.get("soikproject.datasource", [])])
# p = ps.get_plugin("soikproject.datasource", "datasource_xml_graph")
# print(p, p.name())