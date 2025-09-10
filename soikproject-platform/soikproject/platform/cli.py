import click
from soikproject.api.model.node import Node
from soikproject.api.model.edge import Edge
from soikproject.platform.graph_manager import GraphManager
from soikproject.platform.plugin_service import PluginService

graph_manager = GraphManager()
plugin_service = PluginService()

@click.group()
def cli():
    """CLI for graph manipulation."""
    pass

@cli.command()
@click.option('--name', required=True, help='Name of the new workspace.')
def create_workspace(name):
    """Creates a new workspace."""
    try:
        graph_manager.add_workspace(name)
        click.echo(f"Workspace '{name}' created and set as active.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--name', required=True, help='Name of the workspace to set as active.')
def set_active_workspace(name):
    """Sets an existing workspace as active."""
    try:
        graph_manager.set_active_workspace(name)
        click.echo(f"Workspace '{name}' set as active.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--name', required=True, help='Name of the workspace to delete.')
def delete_workspace(name):
    """Deletes a workspace."""
    try:
        graph_manager.remove_workspace(name)
        click.echo(f"Workspace '{name}' deleted.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
def list_workspaces():
    """Lists all available workspaces and the active one."""
    workspaces = graph_manager.get_all_workspace_names()
    active = graph_manager.get_active_workspace_name()
    click.echo("Available Workspaces:")
    if not workspaces:
        click.echo("  No workspaces found.")
    for ws in workspaces:
        status = " (active)" if ws == active else ""
        click.echo(f"  - {ws}{status}")

@cli.command()
def show_graph():
    """Displays nodes and edges of the active graph."""
    try:
        nodes, edges = graph_manager._get_active_graph()
        click.echo("\n--- Active Graph ---")
        click.echo("Nodes:")
        if not nodes:
            click.echo("  No nodes in active workspace.")
        for node_id, node in nodes.items():
            click.echo(f"  - ID: {node.id}, Name: {node.name}, Type: {node.type}, Address: {node.address}")
        
        click.echo("\nEdges:")
        if not edges:
            click.echo("  No edges in active workspace.")
        for edge_id, edge in edges.items():
            click.echo(f"  - ID: {edge.id}, Source: {edge.source.id}, Target: {edge.target.id}, Distance: {edge.distance_km}km, Travel Time: {edge.travel_time_min}min")
        click.echo("--------------------")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
def list_datasources():
    """Lists all available data source plugins."""
    plugin_service.load_plugins("soikproject.datasource") # Ensure plugins are loaded
    datasources = [p.identifier() for p in plugin_service.plugins.get("soikproject.datasource", [])]
    click.echo("Available Data Sources:")
    if not datasources:
        click.echo("  No data sources found.")
    for ds in datasources:
        click.echo(f"  - {ds}")

@cli.command()
@click.option('--workspace', required=True, help='Name of the workspace to load into.')
@click.option('--source', required=True, help='Identifier of the data source plugin.')
@click.option('--path', required=True, help='Path to the data source file (e.g., XML or JSON file).')
def load_from_datasource(workspace, source, path):
    """Loads a graph from a data source plugin into a new workspace."""
    if graph_manager.get_active_workspace_name() == workspace:
        click.echo(f"Error: Cannot load into active workspace '{workspace}'. Please create a new workspace or set another as active.")
    try:
        plugin_service.load_plugins("soikproject.datasource") # Reload plugins to be safe
        plugin = plugin_service.get_plugin("soikproject.datasource", source)
        if not plugin:
            raise ValueError(f"Data source plugin '{source}' not found.")
        
        nodes_list, edges_list = plugin.load(path) # Assuming plugin.load() returns (nodes, edges)
        
        graph_manager.add_workspace(workspace) # Create workspace
        graph_manager.set_active_workspace(workspace) # Set as active

        for node in nodes_list:
            graph_manager.add_node(node) # Add nodes to the active workspace
        for edge in edges_list:
            graph_manager.add_edge(edge) # Add edges to the active workspace

        click.echo(f"Graph loaded from '{source}' into workspace '{workspace}'.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
    except Exception as e:
        click.echo(f"An unexpected error occurred: {e}", err=True)


@cli.command()
@click.option('--id', required=True, help='Node ID.')
@click.option('--name', help='Node name.')
@click.option('--type', help='Node type.')
@click.option('--address', help='Node address.')
def create_node(id, name, type, address):
    """Creates a new node."""
    try:
        node = Node(id=id, name=name, type=type, address=address)
        graph_manager.add_node(node)
        click.echo(f"Node created: ID={id} in active workspace.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--id', required=True, help='ID of the node to edit.')
@click.option('--name', help='New name for the node.')
@click.option('--type', help='New type for the node.')
@click.option('--address', help='New address for the node.')
def edit_node(id, name, type, address):
    """Edits an existing node."""
    try:
        kwargs = {k: v for k, v in locals().items() if v is not None and k != 'id'}
        graph_manager.update_node(node_id=id, **kwargs)
        click.echo(f"Node {id} updated in active workspace.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--id', required=True, help='ID of the node to delete.')
def delete_node(id):
    """Deletes a node."""
    try:
        graph_manager.delete_node(node_id=id)
        click.echo(f"Node {id} deleted from active workspace.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--id', required=True, help='ID of the edge.')
@click.option('--source', required=True, help='ID of the source node.')
@click.option('--target', required=True, help='ID of the target node.')
@click.option('--distance-km', type=int, help='Distance in kilometers.')
@click.option('--travel-time-min', type=int, help='Travel time in minutes.')
def create_edge(id, source, target, distance_km, travel_time_min):
    """Creates a new edge."""
    try:
        nodes, edges = graph_manager._get_active_graph()
        source_node = nodes.get(source)
        target_node = nodes.get(target)

        if not source_node:
            click.echo(f"Error: Source node with ID {source} not found in active workspace.")
            return
        if not target_node:
            click.echo(f"Error: Target node with ID {target} not found in active workspace.")
            return

        new_edge = Edge(
            id=str(id),
            source=source_node,
            target=target_node,
            distance_km=distance_km,
            travel_time_min=travel_time_min
        )
        graph_manager.add_edge(new_edge)
        click.echo(f"Edge '{id}' created successfully.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--id', required=True, help='ID of the edge to edit.')
@click.option('--distance-km', type=int, help='New distance in kilometers.')
@click.option('--travel-time-min', type=int, help='New travel time in minutes.')
def edit_edge(id, distance_km, travel_time_min):
    """Edits an existing edge."""
    try:
        kwargs = {k: v for k, v in locals().items() if v is not None and k != 'id'}
        graph_manager.update_edge(edge_id=id, **kwargs)
        click.echo(f"Edge {id} updated in active workspace.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--id', required=True, help='ID of the edge to delete.')
def delete_edge(id):
    """Deletes an edge."""
    try:
        graph_manager.delete_edge(edge_id=id)
        click.echo(f"Edge {id} deleted from active workspace.")
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--query', required=True, help='Filter query string.')
def filter_graph(query):
    """Filters the graph based on a query."""
    try:
        nodes, edges = graph_manager.filter_graph(query)
        click.echo(f"Graph filtered by query: '{query}'. Nodes: {len(nodes)}, Edges: {len(edges)} in active workspace.")
        # TODO: Display filtered graph in a meaningful way (e.g., list node/edge IDs)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.option('--query', required=True, help='Search query string.')
def search_graph(query):
    """Searches the graph for nodes matching a query."""
    try:
        nodes, edges = graph_manager.search_graph(query)
        click.echo(f"Graph searched for query: '{query}'. Nodes: {len(nodes)}, Edges: {len(edges)} in active workspace.")
        # TODO: Display search results in a meaningful way
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
def clear_graph():
    """Clears all nodes and edges from the active workspace."""
    try:
        graph_manager.clear_graph()
        click.echo("Active workspace cleared.")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

if __name__ == '__main__':
    cli()
