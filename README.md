# Data and code for: Does Fractional Order Improve Fault Tolerance? A Systematic Review of Fractional-Order Fault-Tolerant Control and Its Evidence Against Integer-Order Counterparts

Author: Claudio Urrea (ORCID 0000-0001-7197-8928), Department of Electrical Engineering, Faculty of Engineering, University of Santiago of Chile, Las Sophoras 165, Estación Central, Santiago 9170020, Chile.

This repository holds the coded data, the frozen codebook and the scripts of a PRISMA 2020 systematic review of fractional-order fault-tolerant control. The review protocol (v1.0) was registered on OSF before the search: https://doi.org/10.17605/OSF.IO/RBF6H.

## Contents
- `data/`: codebook, coded mapping layer and full-text layer (identifiers, codes and verbatim quotes of at most 40 words), records of the single search update, known-item recall set, search strings, PRISMA counts, reporting checklist and benchmark scenario templates, validation agreement.
- `code/`: numbered scripts and the figure font (`code/fonts/`); `code/00_regenerate_all.py` rebuilds the result tables and figures from `data/`.
- `results/` and `figures/`: outputs used in the article, including an interactive evidence gap map (`figures/evidence_gap_map.html`).

## Data files
| File | Content |
|---|---|
| `data/CODEBOOK_FO.csv` | Frozen codebook (154 codes: field, value, definition, inclusions, exclusions, pilot cases), identical to the registered file |
| `data/SCREEN_FO_M_public.csv` | Layer M: the 473 records screened on title, abstract and keywords, with identifiers, decisions and codes |
| `data/EXTRACTION_FO_P_public.csv` | Layer P: the 200 full texts sought (censuses and stratified sample), with design weights, codes, dependency clusters and verbatim quotes |
| `data/UPDATE_records_public.csv` | The 2 new records of the single search update of 29 November 2026 (layer M rows and one layer P row) |
| `data/SEARCH_STRINGS.txt` | Strings of the main search and of the single update, each with its SHA-256 prefix, and known-item set A |
| `data/RECALL_B.csv` | Known-item set B (75 studies) with the scoping recall in each database, identical to the registered file |
| `data/PILOTO_FO1_codificado.csv` | Calibration pilot coded before the search (55 records: a random sample of 40 and the 18 studies of set A), identical to the registered file |
| `data/PRISMA_COUNTS.json` | Counts of the search, of the PRISMA 2020 flow, of the sampling design and of the single update |
| `data/CHECKLIST_FO_FTC.csv` | Proposed reporting checklist (21 items, Table 9), as a scoring template |
| `data/BENCHMARK_SCENARIOS.csv` | Fair-comparison protocol (Table 10): criteria (Part A) and benchmark fault scenarios by system type (Part B) |
| `data/VALIDATION_AGREEMENT.csv` | Agreement of the blind re-extraction per field and label: layer M and both rounds of layer P |

Columns outside the codebook: `id` (record identifier), `doi`, `eid` (Scopus), `ut` (Web of Science), `year`, `first_author`, `title`, `doctype` and `language` (export metadata); `source` (DATABASE, SNOWBALL or UPDATE); `auto` (proposal of the automatic pre-classification rules, empty when the record was screened manually); `rule` and `ft_rule` (codebook rules, by `code_id`, behind the decision at title-abstract and at full text); `meta_noabs` and `meta_retract` (record without abstract; retracted record); `snowball_class` (reading class of the snowball records added to screening); `cue_source` (FO2: cue flags set by the pre-classification of the database export; FO3: snowball records, flagged at screening); `link_id` (related record: duplicate or another version); in layer M, the `ft_` columns and `final_decision` (full-text eligibility of undecided records and the resulting decision); `census`, `census_a`, `census_b`, `census_c` and `layer_p` (censuses (a) comparison, (b) robot and (c) hardware, and sample (d)); `design_stratum`, `frame_N_h`, `n_h_drawn` and `weight` (stratum, frame size, units drawn and design weight N_h/n_h over the retrieved units; 1 in the censuses); `ft_quote` (verbatim quote behind the full-text decision); `layer` (M or P row of an update record). Verbatim quotes keep at most 40 words per fragment, with their location in the source.

## Results and figures
| File | In the article |
|---|---|
| `results/confirmatory_tests.csv` | H1 and H2, with and without the author's own studies |
| `results/table_2_search.csv` to `results/table_8_robots.csv` | Tables 2 to 8 |
| `results/table_10B_benchmark_scenarios.csv` | Table 10, Part B |
| `results/table_S1_sensitivity.csv` and `results/s13_update.csv` | Table S1 (sensitivity analyses S1a to S16; S13 with the single update) |
| `results/rq2_rq4_layer_M.csv` and `results/rq2_rq5_layer_P.csv` | Shares of RQ2 to RQ5 in layers M and P (Wilson and design-weighted bootstrap intervals) |
| `results/studies_shared_related_review.csv` | Studies shared with the related manipulator review (S11) |
| `results/figure_2_data.csv` to `results/figure_5_data.csv` | Data of Figures 2 to 5 |
| `results/numbers_*.csv` | Every number computed by each step (key and value) |
| `figures/figure_1_prisma_flow` to `figures/figure_6_author_groups` | Figures 1 to 6 (PDF, and PNG at 600 dpi) |
| `figures/evidence_gap_map.html` | Interactive evidence gap map: fault class by FO location, with the included studies of each cell |

## Reproduce
Python 3.10 or later.

    pip install -r requirements.txt
    python code/00_regenerate_all.py

The script writes the result tables to `results/` and the figures to `figures/` and prints the SHA-256 of every file. With the versions pinned in `requirements.txt`, it reproduces the published files byte for byte (checked in new environments with Python 3.10, 3.12 and 3.13).

## Notes
- Database records, abstracts and full texts of the included studies are not redistributed; studies are identified by DOI, Scopus EID or Web of Science accession number.
- Screening and extraction were assisted by generative AI; a blind automatic re-extraction measured agreement and the author verified a sample of the extraction (see the article).

## License
Code: MIT (`LICENSE`). Data: CC BY 4.0 (`LICENSE-DATA`). Font in `code/fonts/`: GUST Font License (`code/fonts/GUST-FONT-LICENSE.txt`).

## Citation
See `CITATION.cff`. Dataset DOI: 10.6084/m9.figshare.35152912. Repository: https://github.com/ClaudioUrrea/fo-ftc-systematic-review.
