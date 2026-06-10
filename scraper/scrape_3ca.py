import requests
from bs4 import BeautifulSoup
import json
import time
import re
import os
 
CANCER_PAGES = {
    "Lung":           "https://www.weizmann.ac.il/sites/3CA/lung",
    "Brain":          "https://www.weizmann.ac.il/sites/3CA/brain",
    "Breast":         "https://www.weizmann.ac.il/sites/3CA/breast",
    "Colorectal":     "https://www.weizmann.ac.il/sites/3CA/colorectal",
    "Ovarian":        "https://www.weizmann.ac.il/sites/3CA/ovarian",
    "Skin":           "https://www.weizmann.ac.il/sites/3CA/skin",
    "Pancreas":       "https://www.weizmann.ac.il/sites/3CA/pancreas",
    "Kidney":         "https://www.weizmann.ac.il/sites/3CA/kidney",
    "Liver_Biliary":  "https://www.weizmann.ac.il/sites/3CA/liverbiliary",
    "Prostate":       "https://www.weizmann.ac.il/sites/3CA/prostate",
    "Hematologic":    "https://www.weizmann.ac.il/sites/3CA/hematologic",
    "Head_and_Neck":  "https://www.weizmann.ac.il/sites/3CA/head-and-neck",
    "Neuroendocrine": "https://www.weizmann.ac.il/sites/3CA/neuroendocrine",
    "Sarcoma":        "https://www.weizmann.ac.il/sites/3CA/sarcoma",
    "Other_Models":   "https://www.weizmann.ac.il/sites/3CA/othermodels",
}
 
COL_TITLE        = 0
COL_DATA         = 1
COL_METADATA     = 2
COL_CELL_TYPES   = 3
COL_SUMMARY      = 4
COL_DISEASE      = 5
COL_TECHNOLOGY   = 6
COL_SAMPLES      = 7
COL_CELLS        = 8
COL_META_PROG    = 9
COL_CNAS         = 10
COL_UMAP         = 11
COL_CELL_CYCLE   = 12
 
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}
 
 
def extract_year(title: str) -> int | None:
    match = re.search(r"\b(19|20)\d{2}\b", title)
    return int(match.group()) if match else None
 
 
def extract_study_id_from_url(url: str) -> str | None:
    match = re.search(r"/(\d+)$", url)
    return match.group(1) if match else None
 
 
def parse_technologies(tech_str: str) -> list[str]:
    if not tech_str:
        return []
    return [t.strip() for t in tech_str.split(",") if t.strip()]
 
 
def safe_int(value: str) -> int | None:
    try:
        return int(value.replace(",", "").strip())
    except (ValueError, AttributeError):
        return None
 
 
def has_link(cell) -> bool:
    """Return True if a table cell contains an <a> tag"""
    return cell.find("a") is not None
 
 
def scrape_cancer_page(cancer_type: str, url: str) -> list[dict]:
    print(f"  Fetching {cancer_type} ... ", end="", flush=True)
 
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"FAILED ({e})")
        return []
 
    soup = BeautifulSoup(response.text, "html.parser")
    table = soup.find("table")
 
    if not table:
        print("no table found")
        return []
 
    rows = table.find_all("tr")
    studies = []
 
    
    for row in rows[1:]:
        cells = row.find_all("td")
        if len(cells) < 9:          
            continue
 
        
        title_cell = cells[COL_TITLE]
        title_link = title_cell.find("a")
        title      = title_link.get_text(strip=True) if title_link else title_cell.get_text(strip=True)
        paper_url  = title_link["href"] if title_link else None
 
        study_id_num = None
        for col_idx in [COL_CELL_TYPES, COL_SUMMARY, COL_META_PROG, COL_CNAS, COL_UMAP, COL_CELL_CYCLE]:
            if col_idx < len(cells):
                link = cells[col_idx].find("a")
                if link and link.get("href"):
                    study_id_num = extract_study_id_from_url(link["href"])
                    if study_id_num:
                        break
 
        #Author and year 
        year        = extract_year(title)
        author_part = title.split(" et al")[0].split()[0] if "et al" in title else title.split()[0]
        unique_id   = f"{author_part}{year}_{cancer_type}" if year else f"{author_part}_{cancer_type}"
 
        #Disease subtype
        disease = cells[COL_DISEASE].get_text(strip=True) if len(cells) > COL_DISEASE else ""
 
        #Technology 
        tech_raw     = cells[COL_TECHNOLOGY].get_text(strip=True) if len(cells) > COL_TECHNOLOGY else ""
        technologies = parse_technologies(tech_raw)
 
        #Counts
        num_samples = safe_int(cells[COL_SAMPLES].get_text()) if len(cells) > COL_SAMPLES else None
        num_cells   = safe_int(cells[COL_CELLS].get_text())   if len(cells) > COL_CELLS   else None
 
        #check if a subpage link exists
        has_meta_programs = has_link(cells[COL_META_PROG])   if len(cells) > COL_META_PROG   else False
        has_cnas          = has_link(cells[COL_CNAS])        if len(cells) > COL_CNAS        else False
        has_umap          = has_link(cells[COL_UMAP])        if len(cells) > COL_UMAP        else False
        has_cell_cycle    = has_link(cells[COL_CELL_CYCLE])  if len(cells) > COL_CELL_CYCLE  else False
        has_cell_types    = has_link(cells[COL_CELL_TYPES])  if len(cells) > COL_CELL_TYPES  else False
 
        data_link = cells[COL_DATA].find("a")
        meta_link = cells[COL_METADATA].find("a")
 
        study = {
            "id":               unique_id,
            "study_id_num":     study_id_num,
            "title":            title,
            "cancer_type":      cancer_type,
            "disease_subtype":  disease,
            "technologies":     technologies,
            "year":             year,
            "num_samples":      num_samples,
            "num_cells":        num_cells,
            "paper_url":        paper_url,
            "data_url":         data_link["href"] if data_link else None,
            "metadata_url":     meta_link["href"] if meta_link else None,
            "has_cell_types":   has_cell_types,
            "has_meta_programs":has_meta_programs,
            "has_cnas":         has_cnas,
            "has_umap":         has_umap,
            "has_cell_cycle":   has_cell_cycle,
        }
 
        studies.append(study)
 
    print(f"{len(studies)} studies found")
    return studies
 
 #saving everything
def save_json(data, filepath: str) -> None:
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  Saved → {filepath}")
 
 
def main():
    print("=" * 55)
    print("  3CA Knowledge Graph — Scraper")
    print("=" * 55)
 
    all_studies = []
 
    for cancer_type, url in CANCER_PAGES.items():
        studies = scrape_cancer_page(cancer_type, url)
        save_json(studies, f"data/raw/{cancer_type.lower()}.json")
 
        all_studies.extend(studies)
 
        
        time.sleep(1.5)
 
    #combined file
    save_json(all_studies, "data/processed/all_studies.json")
 
    # Printing summary
    print()
    print("=" * 55)
    print(f"  Done! {len(all_studies)} total studies scraped")
    print(f"  across {len(CANCER_PAGES)} cancer types")
    print("=" * 55)
 
    #cancer type print line
    print("\nStudies per cancer type:")
    by_type = {}
    for s in all_studies:
        by_type[s["cancer_type"]] = by_type.get(s["cancer_type"], 0) + 1
    for ct, count in sorted(by_type.items(), key=lambda x: -x[1]):
        print(f"  {ct:<20} {count}")
 
 
if __name__ == "__main__":
    main()
 