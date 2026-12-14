# Designing Case Memory over the Lifecycle of a Case-Based Reasoner — code and results

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25192486.svg)](https://doi.org/10.5281/zenodo.25192486)

This repository contains the code, results and figures of the article:

> N. Dassi Tchomté, *Designing Case Memory over the Lifecycle of a Case-Based Reasoner: Cost, Dimensionality and Decision Quality*, manuscript submitted for publication, 2026.

Archived version: Zenodo, https://doi.org/10.5281/zenodo.25192486

The study compares case-memory designs for case-based reasoning (CBR) — seven organizations (flat memory, k-d tree, Ball-tree, VA-file, clustering, case retrieval nets, inverted file) and seven representation formalisms (attribute vector, frame, object, predicates, text, hierarchical, generalized cases) — over the lifecycle of the system. Cost is counted in implementation-independent operations (distance equivalents), retrieval quality (tie-aware recall@k) and decision quality (majority-vote accuracy) are always measured jointly, and the domain knowledge encoded in a formalism is tested against random partitions.

## Contents

| Folder | Content |
|---|---|
| `notebooks/` | The six Jupyter notebooks that produced every result of the article, executed on Google Colab, with their outputs. Explanatory cells are in English; the code, its comments and the result column names are kept exactly as executed and are in French (see the glossary below). |
| `results/real/` | Result files of the four real datasets (Wisconsin, GISETTE, LFW, 20 Newsgroups), exactly as written by the notebooks. |
| `results/real/r57_decisions/` | Per-query decisions of the LFW confirmation protocol (5 splits), used by the McNemar tests. |
| `results/synthetic/` | Result files of the synthetic lifecycle study: seed 0 (Colab), seeds 1–4, generalized-case policies (study 2), and the five-seed analysis. |
| `scripts/statistiques.py` | Friedman test with Iman–Davenport correction, Nemenyi post hoc test, log-log growth exponents. |
| `scripts/graines_synthetiques.py` | Runs seeds 1–4 of the synthetic lifecycle study with the code of notebook 03. |
| `figures/` | `figures.py` regenerates Figures 1–6 of the article from the result files (`python figures/figures.py`); vector PDFs in `en/`. |

## Notebooks and the article

| Notebook | Article | Main output files |
|---|---|---|
| `03_lifecycle_synthetic.ipynb` | Synthetic lifecycle study (RQ2): 12 configurations — D ∈ {10, 100} × {stationary, separated drift, overlapping drift} × {retain all, retain errors only (IB2)}; generalized-case retention policies | `resultats_rq3.csv`, `resultats_generalises.csv` |
| `04_real_datasets.ipynb` | Real datasets Wisconsin, GISETTE, LFW: intrinsic dimension, static study (RQ1, Table 3), lifecycle (RQ2), prediction of the break-even ratio (Fig. 5) | `dimension_intrinseque.csv`, `statique.csv`, `statique_arbres_v2.csv`, `va_creux.csv`, `cycle_reel.csv`, `cycle_arbres_v2.csv`, `analyse_cycle_reel.csv`, `test_prediction_rho.csv` |
| `05_20newsgroups_text.ipynb` | 20 Newsgroups (sparse text): TF-IDF, exact and approximate inverted file, spherical k-means (RQ1, RQ2) | `dimension_20news.csv`, `statique_20news.csv`, `cycle_20news.csv`, `analyse_20news.csv` |
| `06_formalisms_real_data.ipynb` | Formalisms on real data, distortion vs. recall, domain groups vs. random partitions, hierarchical representation, generalized cases, Reuse cost (RQ3, RQ4) | `formalismes_qualite.csv`, `hierarchique_reel.csv`, `generalises_statique.csv`, `reuse_wisconsin.csv` |
| `07_lfw_confirmation.ipynb` | Confirmation protocol on LFW: 100 random partitions, 5 splits, 3 block sizes, exact McNemar tests (RQ4) | `confirmation_r57.csv`, `confirmation_r57_mcnemar.csv`, `r57_decisions_graine*.npz` |
| `08_statistics_real_data.ipynb` | Friedman/Nemenyi analysis over the real lifecycle configurations and growth exponents (Fig. 4b) | `pentes_loglog_reel.csv` |

## Reproducing the results

1. Open a notebook in Google Colab (*File → Upload notebook*) and run all cells (*Runtime → Run all*). Each notebook mounts Google Drive and saves its results in `MyDrive/CBRForge_RQ3` (notebook 03) or `MyDrive/CBRForge_REEL` (notebooks 04–08); outside Colab, the results go to a local folder of the same name.
2. Results are saved after every step, and an interrupted run resumes automatically when all cells are run again.
3. The datasets are downloaded on first use with scikit-learn (`fetch_openml`, `fetch_lfw_people`, `fetch_20newsgroups`) and cached in the results folder.
4. All sorts are stable and every random draw is seeded, so a run with the same seed gives identical results on any machine. The synthetic results of seed 0 were reproduced identically in two distinct execution environments (1,260 values compared, no discrepancy).

Notebook 08 reads the files written by notebooks 04 and 05; `figures/figures.py` reads `results/`.

**Synthetic study, seeds 1–4.** The article reports the synthetic lifecycle results over five seeds (0–4). Seed 0 was run in Colab with notebook 03 (`results/synthetic/resultats_rq3.csv`). Seeds 1–4 are produced by `scripts/graines_synthetiques.py`, which executes the code cells of notebook 03 with the seed parameter set to 1–4 (`resultats_rq3_graines_1_4.csv`, about 25 minutes on two CPU cores). `ana_synth.csv` holds the lifecycle analysis of the five seeds used for Figure 4(a). Rerunning seed 0 with the notebook code reproduces `resultats_rq3.csv` exactly for all organizations; the generalized-case rows of that file were computed with an earlier tie-breaking rule and are superseded by study 2 (`resultats_generalises.csv`).

## Glossary of French identifiers

The notebooks are kept exactly as they were executed. Their code, comments and the column names of the result files are in French:

| French | English |
|---|---|
| `plate` | flat memory (sequential scan) |
| `kd` / `boule` | k-d tree / Ball-tree |
| `va`, `VAFileCreux` | VA-file, VA-file with a cell reserved for the minimum value |
| `clusters` | clustering (k-means; spherical k-means for text) |
| `crn`, `crn_seul` | case retrieval net with 100 refined cases / without refinement |
| `inverse_exact`, `inverse_80` | exact inverted file / approximate inverted file (80% of the squared query norm) |
| `generalises`, `gen_*` | generalized cases (hyperrectangles) and their retention policies |
| `fixe` / `reconstruit` | fixed (never rebuilt) / rebuilt when the case base has doubled |
| `seuil`, `sans_chevauchement`, `jamais` | enlargement threshold, no overlap with other classes, never enlarge |
| `jeu` | dataset |
| `scenario`: `stationnaire`, `derive`, `chevauchement` | stationary, separated drift, overlapping drift |
| `scenario` (real data): `aleatoire`, `classe` | random arrival order, class-by-class arrival |
| `politique`: `tout`, `erreurs` | retain all, retain misclassified cases only (IB2) |
| `graine` | random seed |
| `requete_ops`, `retain_ops`, `rebuild_ops` | operations per query, per retention, per rebuild |
| `entretien` | maintenance cost M |
| `octets`, `octets_lus/plate`, `octets_rel` | bytes read, bytes read relative to the flat memory |
| `rappel`, `rappel@10`, `rappel_raffine` | tie-aware recall, recall@10, recall after refinement (generalized cases) |
| `exactitude` | accuracy (majority vote) |
| `phi`, `phi_statique`, `phi_cycle` | fraction of the case base examined (static study, lifecycle) |
| `rho_etoile`, `rho_predit` | measured break-even ratio ρ*, break-even ratio predicted from the static study |
| `C(rho=…)/C_plate` | total lifecycle cost relative to the flat memory |
| `dim_mle`, `dim_energie95` | intrinsic dimensionality (Levina–Bickel MLE), number of principal components explaining 95% of the variance |
| `formalisme`: `Vecteur`, `Frame`, `Objet`, `Predicate` | vector, frame, object, predicate formalisms |
| `groupes`: `domaine`, `aleatoire…` | domain groups, random partitions |
| `stress`, `spearman`, `exaequo_a_tort` | stress, Spearman rank correlation, proportion of cases wrongly tied with the nearest neighbor |
| `pente` | log-log growth exponent |
| `travail` | fraction of the work of the flat memory (hierarchical representation) |
| `memoire_rel`, `reuse_us_mediane` | memory footprint relative to the vector formalism, median Reuse time (µs) |
| `blocs`, `taille` | block size (LFW), number of cases per rectangle |

## Data sources

| Dataset | Source |
|---|---|
| Wisconsin breast cancer (original) | OpenML ID 15 — W.H. Wolberg, O.L. Mangasarian, PNAS 87 (23) (1990) 9193–9196 |
| GISETTE | UCI Machine Learning Repository, doi:10.24432/C5HP5B (loaded from OpenML) |
| Labeled Faces in the Wild | scikit-learn `fetch_lfw_people(min_faces_per_person=20)` — G.B. Huang et al., UMass Tech. Rep. 07-49, 2007 |
| 20 Newsgroups | scikit-learn `fetch_20newsgroups(subset="all", remove=("headers", "footers", "quotes"))` — K. Lang, ICML 1995 |

## Requirements

Python 3 with NumPy, SciPy, pandas, scikit-learn and matplotlib (see `requirements.txt`). The notebooks were executed on Google Colab in November 2026; the library versions recorded in the Colab environment are NumPy 2.4.6, SciPy 1.16.3 and scikit-learn 1.6.1.

## Citation

If you use this code or these results, please cite the article above (see `CITATION.cff`).

## License

MIT License (see `LICENSE`).
