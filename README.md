# Data and code for: Does Fractional Order Improve Fault Tolerance? A Systematic Review of Fractional-Order Fault-Tolerant Control and Its Evidence Against Integer-Order Counterparts

Author: Claudio Urrea (ORCID 0000-0001-7197-8928), Department of Electrical Engineering, Faculty of Engineering, University of Santiago of Chile, Las Sophoras 165, Estación Central, Santiago 9170020, Chile.

This repository holds the coded data, the frozen codebook and the scripts of a PRISMA 2020 systematic review of fractional-order fault-tolerant control. The review protocol (v1.0) was registered on OSF before the search: https://doi.org/10.17605/OSF.IO/RBF6H. The review is published in *Fractal and Fractional*: https://doi.org/10.3390/fractalfract10120900.

Version 1.1.0 adds the data and scripts of the peer-review revision and a continuous-integration workflow; every file of version 1.0.0 is unchanged (see `CHANGELOG.md`).

## Contents
- `data/`: codebook, coded mapping layer and full-text layer (identifiers, codes and verbatim quotes of at most 40 words), records of the single search update, known-item recall set, search strings, PRISMA counts, reporting checklist and benchmark scenario templates, validation agreement.
- `code/`: numbered scripts and the figure font (`code/fonts/`); `code/00_regenerate_all.py` rebuilds the result tables and figures from `data/`; `code/revision/` holds the steps added at peer review.
- `results/` and `figures/`: outputs of version 1.0.0, including an interactive evidence gap map (`figures/evidence_gap_map.html`).
- `results_revision/` and `figures_revision/`: outputs of the steps added at peer review.
- `run_all.py`: regenerates every result of the article; `.github/workflows/reproduce.yml` repeats it on a clean machine at every push.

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
| `data/BLIND_HUMAN_CODING.csv` | Data S4: the author's blind coding of the comparison type of 111 studies (the 99 studies of the 86 comparison clusters and 12 control studies), in the random order of coding, with the minutes per study |
| `data/OWN_S3b_coded.csv` | The author's own study within scope, coded with the codebook for sensitivity analysis S3b |
| `data/AUTHOR_GROUPS_ONE_SHARED.csv` | Groups of included studies linked by at least one shared author (alternative dependency rules S18d and S18e); author lists are not redistributed |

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

Outputs added at peer review (the revised article has seven figures: Figures 1 to 3 as above, the revised Figure 4, the new Figure 5, and Figures 6 and 7, which are `figures/figure_5_fault_location_matrix` and `figures/figure_6_author_groups`):

| File | In the revised article |
|---|---|
| `results_revision/table_6_robustness_fair_count.csv` | Table 6: fair-pair count under every analysis (S7, S14, S17a to S17c, S18a to S18e, S19, S3b) |
| `results_revision/table_S8_reasons_iii.csv` | Table S8: reason why equivalent tuning is not met in each integer pair |
| `results_revision/table_S9c_agreement.csv` and `results_revision/table_S9c_confusion_matrix.csv` | Table S9, panel (c): agreement of the blind human coding with the automatic codes and confusion matrix |
| `results_revision/blind_human_coding_by_unit.csv` | Automatic and human codes of each of the 111 studies |
| `results_revision/table_S10_descriptive_robustness.csv` | Table S10: descriptive estimates against the sampling design and the unretrieved texts |
| `results_revision/table_S11_metrics_S21.csv` | Table S11: direction on every reported metric (S21) |
| `results_revision/table_S12_finite_time.csv` | Table S12: finite-time claims by type |
| `results_revision/summary_*.txt` and `results_revision/numbers_*.csv` | Printed summary and every number computed by each step |
| `figures_revision/figure_4_effect_direction_R1` | Figure 4 of the revised article (fair and partial pairs in two panels) |
| `figures_revision/figure_5_robustness_fair_count` | Figure 5 of the revised article (fair-pair count under every analysis) |

## Reproduce
Python 3.10 or later.

    pip install -r requirements.txt
    python run_all.py

`run_all.py` runs `code/00_regenerate_all.py` (tables and figures of version 1.0.0, in `results/` and `figures/`) and then the steps in `code/revision/` (in `results_revision/` and `figures_revision/`), and prints the SHA-256 of every file. `python code/compare_outputs.py <copy>` compares the outputs with a copy kept before the run: tables, number files, summaries and the gap map must be byte-identical, and figures identical after decoding (PNG pixels; PDF objects with decompressed streams), because the bytes of compressed streams depend on the zlib build. The workflow in `.github/workflows/reproduce.yml` does this at every push on a clean machine with Python 3.10, 3.12 and 3.13 and the versions pinned in `requirements.txt`.

## Notes
- Database records, abstracts and full texts of the included studies are not redistributed; studies are identified by DOI, Scopus EID or Web of Science accession number.
- Screening and extraction were assisted by generative AI; a blind automatic re-extraction measured agreement, the author verified a sample of the extraction and, at peer review, coded the comparison type of every study in the comparison clusters blind to the automatic codes (see the article).
- The steps in `code/revision/` were added at peer review; they do not change the registered confirmatory tests.

## License
Code: MIT (`LICENSE`). Data: CC BY 4.0 (`LICENSE-DATA`). Font in `code/fonts/`: GUST Font License (`code/fonts/GUST-FONT-LICENSE.txt`).

## Citation
If you use these data or code, please cite the article:

Urrea, C. Does Fractional Order Improve Fault Tolerance? A Systematic Review of Fractional-Order Fault-Tolerant Control and Its Evidence Against Integer-Order Counterparts. *Fractal Fract.* **2026**, *10*, 900. https://doi.org/10.3390/fractalfract10120900

Dataset DOI: 10.6084/m9.figshare.35152912. Repository: https://github.com/ClaudioUrrea/fo-ftc-systematic-review. See also `CITATION.cff`.
# Data and code for: Does Fractional Order Improve Fault Tolerance? A Systematic Review of Fractional-Order Fault-Tolerant Control and Its Evidence Against Integer-Order Counterparts

Author: Claudio Urrea (ORCID 0000-0001-7197-8928), Department of Electrical Engineering, Faculty of Engineering, University of Santiago of Chile, Las Sophoras 165, Estación Central, Santiago 9170020, Chile.

This repository holds the coded data, the frozen codebook and the scripts of a PRISMA 2020 systematic review of fractional-order fault-tolerant control. The review protocol (v1.0) was registered on OSF before the search: https://doi.org/10.17605/OSF.IO/RBF6H.

Version 1.1.0 adds the data and scripts of the peer-review revision and a continuous-integration workflow; every file of version 1.0.0 is unchanged (see `CHANGELOG.md`).

## Contents
- `data/`: codebook, coded mapping layer and full-text layer (identifiers, codes and verbatim quotes of at most 40 words), records of the single search update, known-item recall set, search strings, PRISMA counts, reporting checklist and benchmark scenario templates, validation agreement.
- `code/`: numbered scripts and the figure font (`code/fonts/`); `code/00_regenerate_all.py` rebuilds the result tables and figures from `data/`; `code/revision/` holds the steps added at peer review.
- `results/` and `figures/`: outputs of version 1.0.0, including an interactive evidence gap map (`figures/evidence_gap_map.html`).
- `results_revision/` and `figures_revision/`: outputs of the steps added at peer review.
- `run_all.py`: regenerates every result of the article; `.github/workflows/reproduce.yml` repeats it on a clean machine at every push.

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
| `data/BLIND_HUMAN_CODING.csv` | Data S4: the author's blind coding of the comparison type of 111 studies (the 99 studies of the 86 comparison clusters and 12 control studies), in the random order of coding, with the minutes per study |
| `data/OWN_S3b_coded.csv` | The author's own study within scope, coded with the codebook for sensitivity analysis S3b |
| `data/AUTHOR_GROUPS_ONE_SHARED.csv` | Groups of included studies linked by at least one shared author (alternative dependency rules S18d and S18e); author lists are not redistributed |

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

Outputs added at peer review (the revised article has seven figures: Figures 1 to 3 as above, the revised Figure 4, the new Figure 5, and Figures 6 and 7, which are `figures/figure_5_fault_location_matrix` and `figures/figure_6_author_groups`):

| File | In the revised article |
|---|---|
| `results_revision/table_6_robustness_fair_count.csv` | Table 6: fair-pair count under every analysis (S7, S14, S17a to S17c, S18a to S18e, S19, S3b) |
| `results_revision/table_S8_reasons_iii.csv` | Table S8: reason why equivalent tuning is not met in each integer pair |
| `results_revision/table_S9c_agreement.csv` and `results_revision/table_S9c_confusion_matrix.csv` | Table S9, panel (c): agreement of the blind human coding with the automatic codes and confusion matrix |
| `results_revision/blind_human_coding_by_unit.csv` | Automatic and human codes of each of the 111 studies |
| `results_revision/table_S10_descriptive_robustness.csv` | Table S10: descriptive estimates against the sampling design and the unretrieved texts |
| `results_revision/table_S11_metrics_S21.csv` | Table S11: direction on every reported metric (S21) |
| `results_revision/table_S12_finite_time.csv` | Table S12: finite-time claims by type |
| `results_revision/summary_*.txt` and `results_revision/numbers_*.csv` | Printed summary and every number computed by each step |
| `figures_revision/figure_4_effect_direction_R1` | Figure 4 of the revised article (fair and partial pairs in two panels) |
| `figures_revision/figure_5_robustness_fair_count` | Figure 5 of the revised article (fair-pair count under every analysis) |

## Reproduce
Python 3.10 or later.

    pip install -r requirements.txt
    python run_all.py

`run_all.py` runs `code/00_regenerate_all.py` (tables and figures of version 1.0.0, in `results/` and `figures/`) and then the steps in `code/revision/` (in `results_revision/` and `figures_revision/`), and prints the SHA-256 of every file. `python code/compare_outputs.py <copy>` compares the outputs with a copy kept before the run: tables, number files, summaries and the gap map must be byte-identical, and figures identical after decoding (PNG pixels; PDF objects with decompressed streams), because the bytes of compressed streams depend on the zlib build. The workflow in `.github/workflows/reproduce.yml` does this at every push on a clean machine with Python 3.10, 3.12 and 3.13 and the versions pinned in `requirements.txt`.

## Notes
- Database records, abstracts and full texts of the included studies are not redistributed; studies are identified by DOI, Scopus EID or Web of Science accession number.
- Screening and extraction were assisted by generative AI; a blind automatic re-extraction measured agreement, the author verified a sample of the extraction and, at peer review, coded the comparison type of every study in the comparison clusters blind to the automatic codes (see the article).
- The steps in `code/revision/` were added at peer review; they do not change the registered confirmatory tests.

## License
Code: MIT (`LICENSE`). Data: CC BY 4.0 (`LICENSE-DATA`). Font in `code/fonts/`: GUST Font License (`code/fonts/GUST-FONT-LICENSE.txt`).

## Citation
See `CITATION.cff`. Dataset DOI: 10.6084/m9.figshare.35152912. Repository: https://github.com/ClaudioUrrea/fo-ftc-systematic-review.
