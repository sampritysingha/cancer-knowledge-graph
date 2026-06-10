import json
import networkx as nx
from pyvis.network import Network
import os
 
COLOR_MAP = {
    "CancerType":     "#E74C3C",   # red
    "Study":          "#4A90D9",   # blue
    "DiseaseSubtype": "#2ECC71",   # green
    "Technology":     "#F39C12",   # orange
}
 
#only study gets logarithmic scaling based on cell size rest get set values fixe d
SIZE_MAP = {
    "CancerType":     40,
    "Study":          15,
    "DiseaseSubtype": 25,
    "Technology":     20,
}
 
 
def load_graph(filepath: str) -> nx.MultiDiGraph:
    
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)      #loading the graph back again
    return nx.node_link_graph(data, multigraph=True, directed=True)
 
 
def get_node_size(node_type: str, num_cells) -> int:
    if node_type == "Study" and num_cells:
        import math
        return max(10, int(math.log10(num_cells) * 3))
    return SIZE_MAP.get(node_type, 15)
 
 
def build_pyvis_network(G: nx.MultiDiGraph) -> Network:
    net = Network(
        height="900px",
        width="100%",
        bgcolor="#1a1a2e",
        font_color="white",
        directed=True,
    )
  #some set values for better readability
    net.set_options("""
    {
      "physics": {
        "barnesHut": {
          "gravitationalConstant": -8000,
          "centralGravity": 0.3,
          "springLength": 150,
          "springConstant": 0.04,
          "damping": 0.09
        },
        "stabilization": { "iterations": 200 }
      },
      "edges": {
        "smooth": { "type": "continuous" },
        "arrows": { "to": { "enabled": true, "scaleFactor": 0.5 } }
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 100
      }    
    }
    """)
 
    for node_id, data in G.nodes(data=True):
        node_type = data.get("node_type", "Study")
        num_cells = data.get("num_cells")
        color     = COLOR_MAP.get(node_type, "#888888")
        size      = get_node_size(node_type, num_cells)
 
        # The tooltip is used for hovering over some study node to show its full deets 
        if node_type == "Study":
            tooltip = (
                f"<b>{data.get('label', node_id)}</b><br>"
                f"Cancer: {data.get('cancer_type', 'N/A')}<br>"
                f"Disease: {data.get('disease_subtype', 'N/A')}<br>"
                f"Year: {data.get('year', 'N/A')}<br>"
                f"Cells: {data.get('num_cells', 'N/A')}<br>"
                f"Samples: {data.get('num_samples', 'N/A')}<br>"
                f"Tech: {', '.join(data.get('technologies', []))}<br>"
                f"Has CNAs: {data.get('has_cnas', False)}<br>"
                f"Has Meta Programs: {data.get('has_meta_programs', False)}"
            )
        
            label = data.get("label", node_id)[:25]
        else:
            tooltip = f"<b>{node_id}</b><br>Type: {node_type}"
            label   = node_id
 
        net.add_node(
            node_id,
            label   = label,
            color   = color,
            size    = size,
            title   = tooltip,    
            shape   = "dot",
        )
 
    SKIP_RELATIONS = {"SHARES_TECH"}
 
    edge_colors = {
        "BELONGS_TO":      "#E74C3C",   # red   — matches CancerType color
        "HAS_SUBTYPE":     "#2ECC71",   # green — matches DiseaseSubtype color
        "USES_TECHNOLOGY": "#F39C12",   # orange — matches Technology color
        "SHARES_SUBTYPE":  "#9B59B6",   # purple — cross-study connections
        "RELATED_TO":      "#1ABC9C",   # teal  — biological relationships
    }
 
    seen_edges = set() 
 
    for source, target, data in G.edges(data=True):
        relation = data.get("relation", "")
 
        if relation in SKIP_RELATIONS:
            continue
 
        edge_key = (min(source, target), max(source, target), relation)
        if edge_key in seen_edges:
            continue
        seen_edges.add(edge_key)
 
        color = edge_colors.get(relation, "#888888")
 
        net.add_edge(
            source,
            target,
            color  = color,
            title  = relation,     
            width  = 1.5,
        )
 
    return net
 
 
def main():
    print("=" * 55)
    print("  3CA Knowledge Graph — Visualization")
    print("=" * 55)
 
    graph_path  = "data/processed/graph.json"
    output_path = "graph_output.html"
 
    if not os.path.exists(graph_path):
        print(f"ERROR: {graph_path} not found. Run build_graph.py first.")
        return
 
    print("\n  Loading graph ...")
    G = load_graph(graph_path)
    print(f"  {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
 
    print("  Building visualization ...")
    net = build_pyvis_network(G)
 
    print(f"  Saving to {output_path} ...")
    net.save_graph(output_path)
 
    print(f"\n  Done! Open {output_path} in your browser.")
    print("\n  Legend:")
    print("    Red    = Cancer Type")
    print("    Blue   = Study")
    print("    Green  = Disease Subtype")
    print("    Orange = Technology")
    print("    Purple edges = SHARES_SUBTYPE (cross-study connections)")
    print("=" * 55)
 
 
if __name__ == "__main__":
    main()