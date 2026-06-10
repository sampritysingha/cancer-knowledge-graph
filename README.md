3CA Cancer Dataset Knowledge Graph





This project explores the Weizmann Institute's 3CA (Curated Cancer Cell Atlas) and turns its collection of cancer studies into a connected knowledge graph.



The 3CA website contains about 130 research papers across 15 different folders of cancer types. While the datasets are well curated, they are organized as separate pages and are difficult to explore collectively. I wanted to see whether these studies could be connected through shared characteristics such as disease subtype, sequencing technology and cancer category.



To do this, I scraped the study metadata from all cancer pages, standardized the information, and build a knowledge graph connecting them through shared diseases, technologies and cancer types, and also provides a set of query functions that surface insights from the data. 



The final graph contains:



\* 130 studies

\* 15 cancer categories

\* 63 disease subtypes

\* 20 sequencing technologies

\* 214 nodes

\* 4,462 relationships



The goal of the project was to make the dataset collection easier to explore and navigate.



Project Structure:



&#x20;webscrapingcancer/

│

├── data/

│   ├── raw/              # one JSON file per cancer type (15 files)

│   └── processed/        # all\_studies.json (all 130 combined), graph.json

│

├── scraper/

│   └── scrape\_3ca.py     # scrapes all 15 cancer type pages

│

├── graph/

│   ├── build\_graph.py    # builds the NetworkX knowledge graph

│   └── queries.py        # query functions for insight generation

│

├── visualize/

│   └── render\_graph.py   # generates interactive HTML visualization

│

├── graph\_output.html     # interactive visualization (open in browser)

└── REPORT/

&#x20;   └── readme.md         #this report



Tech Stack



scraping: Python, requests, BeautifulSoup4

Data storage: JSON

Graph: NetworkX

Visualization: PyVis

Language: Python 3.13



Approach



1.Scrape metadata from all cancer pages

2.Standardize diseases and technologies

3.Build a graph connecting studies through shared entities

4.Generate insights using graph queries

5.Visualize the knowledge graph in html file on browser



WORKFLOW:



1.install dependencies 

pip install requests beautifulsoup4 networkx pyvis pandas jupyter



2.scrape the data using the scaper 

python scraper/scrape\_3ca.py



3.Build the graph. saves the graph to data/processed/graph.json.

python graph/build\_graph.py



4.Run queries

python graph/queries.py



5.View the visualization

python visualize/render\_graph.py

Then open graph\_output.html in your browser.



Graph Schema>>





Node Types:

Node Type	     Description	                           Count

Study	        A single research paper and its dataset	    130

CancerType	    The 15 organ-level cancer categories on 3CA	13\*

DiseaseSubtype	Specific disease diagnoses (normalized)	    51

Technology	    Sequencing platforms used to collect data	20



\*Some cancer type names were merged during normalization.





Edge Types

Edge	            Meaning	                                        Count

BELONGS\_TO	        Study → CancerType	                            130

HAS\_SUBTYPE	        Study → DiseaseSubtype	                        130

USES\_TECHNOLOGY	    Study → Technology	                            134

SHARES\_SUBTYPE	    Study → Study (same disease)	                267

SHARES\_TECH	Study → Study (same platform)	                        3,792

RELATED\_TO	        DiseaseSubtype → DiseaseSubtype (biological)	9

Total: 214 nodes, 4,462 edges





KEY OUTPUTS:





graph summary 

o/p:

=======================================================

&#x20; Total nodes : 214

&#x20; Total edges : 4462

&#x20; Nodes by type:

&#x20;   CancerType           13

&#x20;   DiseaseSubtype       51

&#x20;   Study                130

&#x20;   Technology           20

&#x20; Edges by relation:

&#x20;   BELONGS\_TO                130

&#x20;   HAS\_SUBTYPE               130

&#x20;   RELATED\_TO                9

&#x20;   SHARES\_SUBTYPE            267

&#x20;   SHARES\_TECH               3792

&#x20;   USES\_TECHNOLOGY           134

=======================================================





queries

o/p: (only 3 rows shown in the report)

&#x20;3CA Knowledge Graph — Queries

============================================================



&#x20; Graph loaded: 214 nodes, 4462 edges



────────────────────────────────────────────────────────────

QUERY 1: Studies in Lung cancer

────────────────────────────────────────────────────────────

&#x20; \[2021] Bischoff et al. 2021

&#x20;        Disease: Lung Adenocarcinoma | Cells: 120,961

&#x20; \[2021] Chan et al. 2021

&#x20;        Disease: Lung Adenocarcinoma | Cells: 86,662

&#x20; \[2021] Xing et al. 2021

&#x20;        Disease: Lung Cancer | Cells: 118,293



────────────────────────────────────────────────────────────

QUERY 2: Studies about Melanoma (across all cancer folders)

────────────────────────────────────────────────────────────

&#x20; \[2022] Biermann et al. 2022 — filed under: Skin

&#x20; \[2020] Mahuron et al. 2020 — filed under: Skin

&#x20; \[2020] Durante et al. 2020 — filed under: Other\_Models



────────────────────────────────────────────────────────────

QUERY 3: Disease subtypes appearing in more than one cancer type folder

&#x20; (These are the cross-cutting diseases the graph reveals)

────────────────────────────────────────────────────────────

&#x20; Colorectal Cancer

&#x20;   → appears in: Colorectal, Kidney, Other\_Models

&#x20;   → 6 studies total

&#x20; ALL

&#x20;   → appears in: Neuroendocrine, Hematologic, Other\_Models

&#x20;   → 3 studies total

&#x20; Lung Cancer

&#x20;   → appears in: Lung, Other\_Models

&#x20;   → 5 studies total



────────────────────────────────────────────────────────────

QUERY 4: Technology usage across the atlas

────────────────────────────────────────────────────────────

&#x20; 10x                  84 studies across 15 cancer types

&#x20; SmartSeq2            25 studies across 12 cancer types

&#x20; MARS-seq             4 studies across 3 cancer types

&#x20; Microwell array-based platform 1 studies across 1 cancer types



────────────────────────────────────────────────────────────

QUERY 5: Studies related to the first Lung study

────────────────────────────────────────────────────────────

&#x20; Seed study: Bischoff et al. 2021

&#x20; → \[SHARES\_SUBTYPE] Chan et al. 2021 (Lung)

&#x20; → \[SHARES\_SUBTYPE] Kim et al. 2020 (Lung)

&#x20; → \[SHARES\_TECH] Chan et al. 2021 (Lung)



────────────────────────────────────────────────────────────

QUERY 6: Most complete studies (have all data types available)

────────────────────────────────────────────────────────────

&#x20; Score 5/5 — Bischoff et al. 2021 (Lung)

&#x20; Score 5/5 — Chan et al. 2021 (Lung)

&#x20; Score 5/5 — Kim et al. 2020 (Lung)





\*check EDA notebook and the word doc for a detailed report





