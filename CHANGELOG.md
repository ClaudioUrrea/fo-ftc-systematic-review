# Changelog

## 1.1.0 (December 2026)
Data and scripts added at peer review. Every file of release 1.0.0 is unchanged.

- `code/revision/`: steps of the revision, run after `code/00_regenerate_all.py`:
  - `01_sensitivity_revision.py`: sensitivity analyses S17 (evidentiary standard of criteria (iii) and (iv)), S18 (five alternative dependency rules), S19 (design-weighted extrapolation of fair clusters and bounds for the unread records), S20 (alternative denominators of H1) and S3b (the author's own study coded with the codebook); robustness of the fair-pair count (Table 6); reason why equivalent tuning is not met in each integer pair (Table S8); robustness of the descriptive estimates to the sampling design and the unretrieved texts (Table S10).
  - `02_finite_time.py`: finite-, fixed- or prescribed-time claims for states with fractional-order dynamics, by type (Table S12).
  - `03_metrics_s21.py`: direction on every metric reported for both orders under the fault (S21, Table S11).
  - `04_blind_human_coding.py`: agreement between the blind human coding of the comparison type and the automatic codes, confusion matrix and H1 with the human codes (Table S9, panel (c)).
  - `05_figures_revision.py`: revised Figure 4 (fair and partial pairs in two panels) and Figure 5 (fair-pair count under every analysis).
- `data/BLIND_HUMAN_CODING.csv` (Data S4 of the article), `data/OWN_S3b_coded.csv` (record of S3b) and `data/AUTHOR_GROUPS_ONE_SHARED.csv` (groups of studies linked by at least one shared author, for S18d and S18e).
- `code/fo_acuerdo.py`: agreement statistics of the registered protocol (percent agreement, Cohen's kappa, Gwet's AC1, bootstrap intervals).
- `results_revision/` and `figures_revision/`: outputs of `code/revision/`.
- `run_all.py`: regenerates every result of the article, release 1.0.0 steps first.
- `code/compare_outputs.py` and `.github/workflows/reproduce.yml`: on every push, a clean machine regenerates every result with Python 3.10, 3.12 and 3.13 and compares it with the committed files (tables byte for byte, figures after decoding).

## 1.0.0 (30 November 2026)
First release, with the submitted article.
