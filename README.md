# Graph CLI Usage

This document provides a guide to the Command Line Interface (CLI) for graph manipulation within the SOIK_Project.

## Available CLI Commands

All commands start with `graphcli`.

-   `graphcli create-workspace --name <workspace_name>`: Creates a new graph workspace.
-   `graphcli set-active-workspace --name <workspace_name>`: Sets an existing workspace as the active one.
-   `graphcli delete-workspace --name <workspace_name>`: Deletes a specified workspace.
-   `graphcli list-workspaces`: Lists all available workspaces and indicates the active one.
-   `graphcli list-datasources`: Lists all available data source plugins.
-   `graphcli load-from-datasource --workspace <workspace_name> --source <plugin_identifier> --path <file_path>`: Loads a graph from a data source plugin (e.g., XML or JSON) into a new workspace, using the specified file.
-   `graphcli create-node --id <node_id> [--name <name>] [--type <type>] [--address <address>]`: Creates a new node.
-   `graphcli edit-node --id <node_id> [--name <new_name>] [--type <new_type>] [--address <new_address>]`: Edits an existing node.
-   `graphcli delete-node --id <node_id>`: Deletes a specified node.
-   `graphcli create-edge --id <edge_id> --source <source_node_id> --target <target_node_id> [--distance-km <distance>] [--travel-time-min <time>]`: Creates a new edge.
-   `graphcli edit-edge --id <edge_id> [--distance-km <new_distance>] [--travel-time-min <new_time>]`: Edits an existing edge.
-   `graphcli delete-edge --id <edge_id>`: Deletes a specified edge.
-   `graphcli filter-graph --query <query_string>`: Filters the graph based on a query. (Currently a placeholder, returns the entire graph).
-   `graphcli search-graph --query <query_string>`: Searches for nodes matching a query. (Currently a placeholder, returns the entire graph).
-   `graphcli clear-graph`: Clears all nodes and edges from the active workspace.
-   `graphcli show-graph`: Displays the nodes and edges of the active graph.

## Quick Example

Here's a quick example to get started with the CLI:

```bash
# 1. List available data sources
graphcli list-datasources

# 2. Load a graph from the XML data source into a new workspace
graphcli load-from-datasource --workspace my_xml_graph --source datasource_xml_graph --path soikproject_datasource_xml/test_graph.xml

# 3. Set the newly created workspace as active
graphcli set-active-workspace --name my_xml_graph

# 4. Show the loaded graph
graphcli show-graph

# 5. Create a new node
graphcli create-node --id N4 --name "New Node" --type "point"

# 6. Create an edge between an existing node (e.g., node '1' from test_graph.xml) and the new node 'N4'
graphcli create-edge --id E4 --source 1 --target N4 --distance-km 10 --travel-time-min 15

# 7. Show the updated graph
graphcli show-graph

# 8. Delete the new node
graphcli delete-node --id N4

# 9. Clear the active graph
graphcli clear-graph

# 10. Load a graph from the JSON data source into a new workspace
graphcli load-from-datasource --workspace my_json_graph --source datasource_json --path soikproject-datasource-json/datasource/json/data.json

# 11. Set the JSON graph as active
graphcli set-active-workspace --name my_json_graph

# 12. Show the JSON graph
graphcli show-graph
```
