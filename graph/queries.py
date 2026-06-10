import json
import networkx as nx
from collections import defaultdict

 
def load_graph(filepath: str) -> nx.MultiDiGraph:
  
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return nx.node_link_graph(data, multigraph=True, directed=True)
 

# QUERY 1: Get all studies for a given cancer type
def get_studies_by_cancer(G: nx.MultiDiGraph, cancer_type: str) -> list[dict]:
    results = []
 
    for source, target, data in G.edges(data=True):
        if data.get("relation") == "BELONGS_TO" and target == cancer_type:
            node_data = G.nodes[source]
            results.append({
                "id":           source,
                "title":        node_data.get("label", source),
                "year":         node_data.get("year"),
                "disease":      node_data.get("disease_subtype"),
                "technologies": node_data.get("technologies"),
                "num_cells":    node_data.get("num_cells"),
            })
 
    results.sort(key=lambda x: x["year"] or 0, reverse=True)
    return results
 
 
# QUERY 2: Get all studies for a specific disease subtype

def get_studies_by_subtype(G: nx.MultiDiGraph, subtype: str) -> list[dict]:
    results = []
 
    for source, target, data in G.edges(data=True):
        if data.get("relation") == "HAS_SUBTYPE" and target == subtype:
            node_data = G.nodes[source]
            results.append({
                "id":          source,
                "title":       node_data.get("label", source),
                "cancer_type": node_data.get("cancer_type"),
                "year":        node_data.get("year"),
                "num_cells":   node_data.get("num_cells"),
            })
 
    results.sort(key=lambda x: x["year"] or 0, reverse=True)
    return results
 
# QUERY 3: Find disease subtypes that appear across MORE than one cancer type

def find_cross_cancer_subtypes(G: nx.MultiDiGraph) -> list[dict]:
    subtype_to_cancers = defaultdict(set)
    subtype_to_studies = defaultdict(list)
 
    for node, data in G.nodes(data=True):
        if data.get("node_type") == "Study":
            subtype = data.get("disease_subtype", "Unknown") #unknown is the default value heer 
            cancer  = data.get("cancer_type", "Unknown")
            if subtype and subtype != "Unknown":
                subtype_to_cancers[subtype].add(cancer)
                subtype_to_studies[subtype].append(node) #if unknown then add to list and set
 
    results = []
    for subtype, cancers in subtype_to_cancers.items():
        if len(cancers) > 1:   #more than one cancer type
            results.append({
                "subtype":        subtype,
                "cancer_types":   list(cancers),
                "num_cancers":    len(cancers),
                "num_studies":    len(subtype_to_studies[subtype]),
            })
 
    results.sort(key=lambda x: x["num_cancers"], reverse=True)
    return results
 
 

# QUERY 4: Technology distribution — which tech is used most and where
def technology_distribution(G: nx.MultiDiGraph) -> list[dict]:
    tech_counts  = defaultdict(int)
    tech_cancers = defaultdict(set)
 
    for source, target, data in G.edges(data=True):
        if data.get("relation") == "USES_TECHNOLOGY":
            tech_counts[target] += 1
            cancer = G.nodes[source].get("cancer_type", "Unknown")
            tech_cancers[target].add(cancer)
 
    results = []
    for tech, count in tech_counts.items():
        results.append({
            "technology":    tech,
            "num_studies":   count,
            "cancer_types":  list(tech_cancers[tech]),
            "num_cancers":   len(tech_cancers[tech]),
        })
 
    results.sort(key=lambda x: x["num_studies"], reverse=True)
    return results
 
 

# QUERY 5: Given a study, find all related studies and why related

def get_related_studies(G: nx.MultiDiGraph, study_id: str) -> list[dict]:
    if not G.has_node(study_id):
        return [{"error": f"Study '{study_id}' not found in graph"}]
 
    related = defaultdict(list)
    for source, target, data in G.edges(study_id, data=True):
        relation = data.get("relation")
        target_data = G.nodes.get(target, {})
        if target_data.get("node_type") == "Study":
            related[relation].append({
                "id":          target,
                "title":       target_data.get("label", target),
                "cancer_type": target_data.get("cancer_type"),
                "year":        target_data.get("year"),
                "relation":    relation,
            })
    results = []
    for relation, studies in related.items():
        for s in studies:
            results.append(s)
 
    return results
 
# QUERY 6: Studies that have ALL major data types available
def get_most_complete_studies(G: nx.MultiDiGraph) -> list[dict]:
    results = []
 
    for node, data in G.nodes(data=True):
        if data.get("node_type") == "Study":
            score = sum([
                bool(data.get("has_cell_types")),
                bool(data.get("has_meta_programs")),
                bool(data.get("has_cnas")),
                bool(data.get("has_umap")),
                bool(data.get("has_cell_cycle")),
            ])
 
            results.append({
                "id":                 node,
                "title":              data.get("label", node),
                "cancer_type":        data.get("cancer_type"),
                "completeness_score": score,
                "has_cell_types":     data.get("has_cell_types"),
                "has_meta_programs":  data.get("has_meta_programs"),
                "has_cnas":           data.get("has_cnas"),
                "has_umap":           data.get("has_umap"),
                "has_cell_cycle":     data.get("has_cell_cycle"),
            })
 
    results.sort(key=lambda x: x["completeness_score"], reverse=True)
    return results
 
 
#running all the queries 
def main():
    print("=" * 60)
    print("  3CA Knowledge Graph — Queries")
    print("=" * 60)
 
    G = load_graph("data/processed/graph.json")
    print(f"\n  Graph loaded: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges\n")
 
    #1
    print("─" * 60)
    print("QUERY 1: Studies in Lung cancer")
    print("─" * 60)
    lung_studies = get_studies_by_cancer(G, "Lung")
    for s in lung_studies:
        print(f"  [{s['year']}] {s['title']}")
        print(f"         Disease: {s['disease']} | Cells: {s['num_cells']:,}" if s['num_cells'] else f"         Disease: {s['disease']}")
 
    #2
    print("\n" + "─" * 60)
    print("QUERY 2: Studies about Melanoma (across all cancer folders)")
    print("─" * 60)
    melanoma = get_studies_by_subtype(G, "Melanoma")
    if melanoma:
        for s in melanoma:
            print(f"  [{s['year']}] {s['title']} — filed under: {s['cancer_type']}")
    else:
        print("  No studies found for Melanoma")
 
    #3
    print("\n" + "─" * 60)
    print("QUERY 3: Disease subtypes appearing in more than one cancer type folder")
    print("  (These are the cross-cutting diseases the graph reveals)")
    print("─" * 60)
    cross = find_cross_cancer_subtypes(G)
    if cross:
        for item in cross:
            print(f"  {item['subtype']}")
            print(f"    → appears in: {', '.join(item['cancer_types'])}")
            print(f"    → {item['num_studies']} studies total")
    else:
        print("  No cross-cancer subtypes found")
 
    #4
    print("\n" + "─" * 60)
    print("QUERY 4: Technology usage across the atlas")
    print("─" * 60)
    techs = technology_distribution(G)
    for t in techs[:8]:   # top 8
        print(f"  {t['technology']:<20} {t['num_studies']} studies across {t['num_cancers']} cancer types")
 
    #5
    print("\n" + "─" * 60)
    print("QUERY 5: Studies related to the first Lung study")
    print("─" * 60)
    lung_studies_list = get_studies_by_cancer(G, "Lung")
    if lung_studies_list:
        example_id = lung_studies_list[0]["id"]
        print(f"  Seed study: {lung_studies_list[0]['title']}")
        related = get_related_studies(G, example_id)
        for r in related[:5]:   # show top 5
            print(f"  → [{r['relation']}] {r['title']} ({r['cancer_type']})")
 
    #6  
    print("\n" + "─" * 60)
    print("QUERY 6: Most complete studies (have all data types available)")
    print("─" * 60)
    complete = get_most_complete_studies(G)
    for s in complete[:5]:
        print(f"  Score {s['completeness_score']}/5 — {s['title']} ({s['cancer_type']})")
 

if __name__ == "__main__":
    main()
 