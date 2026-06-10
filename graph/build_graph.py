import json
import networkx as nx
import os
 

SUBTYPE_ALIASES = {
    "lung adenocarcinoma":              "Lung Adenocarcinoma",
    "luad":                             "Lung Adenocarcinoma",
    "sclc":                             "SCLC",
    "small cell lung cancer":           "SCLC",
    "nsclc":                            "NSCLC",
    "non-small cell lung cancer":       "NSCLC",
    "breast cancer":                    "Breast Cancer",
    "tnbc":                             "Triple-Negative Breast Cancer",
    "triple negative breast cancer":    "Triple-Negative Breast Cancer",
    "glioblastoma":                     "Glioblastoma",
    "gbm":                              "Glioblastoma",
    "melanoma":                         "Melanoma",
    "colorectal cancer":                "Colorectal Cancer",
    "crc":                              "Colorectal Cancer",
    "ovarian cancer":                   "Ovarian Cancer",
    "hcc":                              "Hepatocellular Carcinoma",
    "hepatocellular carcinoma":         "Hepatocellular Carcinoma",
    "pancreatic cancer":                "Pancreatic Cancer",
    "pdac":                             "Pancreatic Ductal Adenocarcinoma",
    "pancreatic ductal adenocarcinoma": "Pancreatic Ductal Adenocarcinoma",
    "renal cell carcinoma":             "Renal Cell Carcinoma",
    "rcc":                              "Renal Cell Carcinoma",
    "prostate cancer":                  "Prostate Cancer",
    "aml":                              "AML",
    "acute myeloid leukemia":           "AML",
    "all":                              "ALL",
    "acute lymphoblastic leukemia":     "ALL",
    "multiple myeloma":                 "Multiple Myeloma",
    "head and neck squamous cell":      "Head and Neck SCC",
    "hnscc":                            "Head and Neck SCC",
}
 
# BIOLOGICAL RELATIONSHIPS BETWEEN SUBTYPES

SUBTYPE_RELATIONS = [
    ("SCLC",                             "NSCLC",                           "both_lung_origin"),
    ("SCLC",                             "Lung Adenocarcinoma",              "both_lung_origin"),
    ("NSCLC",                            "Lung Adenocarcinoma",              "nsclc_includes_luad"),
    ("Triple-Negative Breast Cancer",    "Breast Cancer",                    "subtype_of"),
    ("Pancreatic Ductal Adenocarcinoma", "Pancreatic Cancer",                "subtype_of"),
    ("Hepatocellular Carcinoma",         "Colorectal Cancer",                "both_gi_tract"),
    ("AML",                              "ALL",                              "both_hematologic"),
    ("AML",                              "Multiple Myeloma",                 "both_hematologic"),
    ("ALL",                              "Multiple Myeloma",                 "both_hematologic"),
    ("Head and Neck SCC",                "Lung Adenocarcinoma",              "both_epithelial_origin"),
]
 
 
def normalize_subtype(raw: str) -> str:
    
    if not raw:
        return "Unknown"
    cleaned = raw.strip().lower()
    if cleaned in SUBTYPE_ALIASES:
        return SUBTYPE_ALIASES[cleaned]
    for key, val in SUBTYPE_ALIASES.items():
        if key in cleaned:
            return val
    return raw.strip().title()
 
 
def load_studies(filepath: str) -> list[dict]:
   
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
 
 
def build_graph(studies: list[dict]) -> nx.MultiDiGraph:
    G = nx.MultiDiGraph()
 
    #PASS 1: adding the unique values to the set 
    
    cancer_types = set()
    subtypes     = set()
    technologies = set()
 
    for s in studies:
        cancer_types.add(s["cancer_type"])
        normalized = normalize_subtype(s.get("disease_subtype", ""))
        s["_normalized_subtype"] = normalized
        subtypes.add(normalized)
 
        for tech in s.get("technologies", []):
            if tech:
                technologies.add(tech.strip())
 
    for ct in cancer_types:
        G.add_node(ct, node_type="CancerType", label=ct)
 
    for st in subtypes:
        G.add_node(st, node_type="DiseaseSubtype", label=st)
 
    for tech in technologies:
        G.add_node(tech, node_type="Technology", label=tech)
 
    #PASS 2: 
    for s in studies:
        study_id = s["id"]
        subtype  = s["_normalized_subtype"]
        techs    = [t.strip() for t in s.get("technologies", []) if t]
        G.add_node(
            study_id,
            node_type         = "Study",
            label             = s.get("title", study_id),
            cancer_type       = s["cancer_type"],
            disease_subtype   = subtype,
            technologies      = techs,
            year              = s.get("year"),
            num_samples       = s.get("num_samples"),
            num_cells         = s.get("num_cells"),
            paper_url         = s.get("paper_url", ""),
            has_meta_programs = s.get("has_meta_programs", False),
            has_cnas          = s.get("has_cnas", False),
            has_umap          = s.get("has_umap", False),
            has_cell_cycle    = s.get("has_cell_cycle", False),
            has_cell_types    = s.get("has_cell_types", False),
        )
 
        #now adding the edges 
        G.add_edge(study_id, s["cancer_type"],
                   relation="BELONGS_TO", weight=1.0)
        if subtype and subtype != "Unknown":
            G.add_edge(study_id, subtype,
                       relation="HAS_SUBTYPE", weight=1.0)
        for tech in techs:
            G.add_edge(study_id, tech,
                       relation="USES_TECHNOLOGY", weight=1.0)
 
    #RELATED_TO some manually derived realtions bw studies 
    for subtype1, subtype2, relationship in SUBTYPE_RELATIONS:
        if G.has_node(subtype1) and G.has_node(subtype2):
            G.add_edge(subtype1, subtype2,
                       relation="RELATED_TO",
                       relationship_type=relationship,
                       weight=1.5)
 
    #PASS 3:
    for i, s1 in enumerate(studies):
        for s2 in studies[i + 1:]:
            id1 = s1["id"]
            id2 = s2["id"]
 
            if (s1["_normalized_subtype"] == s2["_normalized_subtype"]
                    and s1["_normalized_subtype"] != "Unknown"):
                G.add_edge(id1, id2,
                           relation="SHARES_SUBTYPE",
                           subtype=s1["_normalized_subtype"],
                           weight=2.0)
 
            shared_tech = set(s1.get("technologies", [])) & set(s2.get("technologies", []))
            if shared_tech:
                G.add_edge(id1, id2,
                           relation="SHARES_TECH",
                           technologies=list(shared_tech),
                           weight=0.5)
 
    return G
 
 
def print_graph_summary(G: nx.MultiDiGraph) -> None:

    print("\n" + "=" * 55)
    print("  Graph Summary")
    print("=" * 55)
    print(f"  Total nodes : {G.number_of_nodes()}")
    print(f"  Total edges : {G.number_of_edges()}")
 
    node_type_counts: dict[str, int] = {}
    for _, data in G.nodes(data=True):
        t = data.get("node_type", "Unknown")
        node_type_counts[t] = node_type_counts.get(t, 0) + 1
 
    print("\n  Nodes by type:")
    for t, count in sorted(node_type_counts.items()):
        print(f"    {t:<20} {count}")
 
    edge_rel_counts: dict[str, int] = {}
    for _, _, data in G.edges(data=True):
        r = data.get("relation", "Unknown")
        edge_rel_counts[r] = edge_rel_counts.get(r, 0) + 1
 
    print("\n  Edges by relation:")
    for r, count in sorted(edge_rel_counts.items()):
        print(f"    {r:<25} {count}")
 
    print("=" * 55)
 
 
def save_graph(G: nx.MultiDiGraph, filepath: str) -> None:
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    data = nx.node_link_data(G)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"\n  Graph saved → {filepath}")
 
 
def main():
    print("=" * 55)
    print("  3CA Knowledge Graph — Builder")
    print("=" * 55)
 
    studies_path = "data/processed/all_studies.json"
    if not os.path.exists(studies_path):
        print(f"ERROR: {studies_path} not found. Run the scraper first.")
        return
 
    studies = load_studies(studies_path)
    print(f"\n  Loaded {len(studies)} studies")
    G = build_graph(studies)
 
    print_graph_summary(G)
    save_graph(G, "data/processed/graph.json")
 
    return G
 
 
if __name__ == "__main__":
    main()