import pyarrow.parquet as pq
import networkx as nx
import os
from pyvis.network import Network
import math
import matplotlib.pyplot as plt
from subprocess import run

def create_graph(filename):
    G = nx.Graph()

    p_file = pq.ParquetFile(filename)

    for batch in p_file.iter_batches(columns=['Page', 'Relations']):
        pages = batch.column('Page').to_pylist()
        relations = batch.column('Relations').to_pylist()
        for page_name, links in zip(pages, relations):
            edges = [(page_name, link) for link in links]
            print(f"added {len(edges)} edges")
            G.add_edges_from(edges)
    
    # pos = nx.spring_layout(G, k=2.0, iterations=100, seed=42)

    net = Network(notebook=True, height='750px', width='100%')

    degrees = dict(G.degree())
    colormap = plt.cm.get_cmap('tab20', len(G.nodes))
    
    # This will store connections for each node
    node_connections = {node: list(G.neighbors(node)) for node in G.nodes}

    num_nodes = 0
    for idx, node in enumerate(G.nodes):
        num_nodes += 1
        print("Total nodes: " + str(num_nodes))
        degree = degrees[node]
        size = math.log(degree + 1) * 10
        rgba_color = colormap(idx)
        hex_color = "#{:02x}{:02x}{:02x}".format(
            int(rgba_color[0] * 255),
            int(rgba_color[1] * 255),
            int(rgba_color[2] * 255)
        )
        net.add_node(node, size=size, color=hex_color, label=node)

    print(len(G.edges))
    exit()
    n = 0
    for edge in G.edges:
        n += 1
        print("added edge... " + str(n))
        net.add_edge(edge[0], edge[1])

    # Add custom HTML and JavaScript
    net.set_options('''
    var options = {
        "configure": {
            "enabled": true,
            "filter": "nodes, physics"
        },
        "interaction": {
            "hover": true
        },
        "nodes": {
            "font": {
                "size": 0
            }
        },
        "physics": {
            "enabled": false,
            "barnesHut": {
                "gravitationalConstant": -2000,
                "centralGravity": 0.3,
                "springLength": 250,
                "springConstant": 0.04,
                "damping": 0.09
            }
        }
    }
    ''')
    try:
        os.remove('network.html')
    except FileNotFoundError:
        pass
    net.save_graph('network.html')  # Save the network with the interaction logic

    # Append JavaScript for sidebar functionality
    with open('network.html', 'r') as file:
        content = file.read()

    # Add JavaScript for interaction
    js_code = f'''
    <script type="text/javascript">
    document.addEventListener("DOMContentLoaded", function() {{
        const container = document.getElementById("mynetwork");
        const connections = {node_connections};
        const sidebar = document.createElement('div');
        sidebar.id = 'sidebar';
        sidebar.style.position = 'absolute';
        sidebar.style.top = '10px';
        sidebar.style.right = '10px';
        sidebar.style.width = '200px';
        sidebar.style.backgroundColor = '#f9f9f9';
        sidebar.style.border = '1px solid #ccc';
        sidebar.style.padding = '10px';
        document.body.appendChild(sidebar);
        
        network.on("click", function (params) {{
            const nodeId = params.nodes[0];
            if (nodeId) {{
                const connectionsList = connections[nodeId].join(", ");
                sidebar.innerHTML = `<strong>{['${nodeId}']}</strong>`;
            }}
        }});
    }});
    </script>
    '''

    content = content.replace("</body>", f"{js_code}\n</body>")

    with open('network.html', 'w') as file:
        file.write(content)

    run(['open', 'network.html'])

if __name__ == '__main__':
    create_graph("wikipedia_map_stream.parquet")