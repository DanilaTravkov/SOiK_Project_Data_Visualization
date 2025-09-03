from django.shortcuts import render
import json

# Create your views here.
def main(request):
    graph_data = {
            'nodes': [
                {'id': '1', 'label': 'Node 1'},
                {'id': '2', 'label': 'Node 2'},
                {'id': '3', 'label': 'Node 3'},
                {'id': '4', 'label': 'Node 4'},
                {'id': '5', 'label': 'Node 5'},
            ],
            'edges': [
                {'source': '1', 'target': '2'},
                {'source': '2', 'target': '3'},
                {'source': '3', 'target': '1'},
                {'source': '3', 'target': '4'},
                {'source': '4', 'target': '5'},
                {'source': '5', 'target': '2'},
            ],
        }
    graph_json = json.dumps(graph_data)
    return render(request, "main-layout.html", {"graph_json": graph_json})
