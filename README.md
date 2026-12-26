# Source linked audit of a published heart disease prediction result (918 row Kaggle benchmark)

Code and result tables for the manuscript

> M. Vijay Anand, R. Augustian Isaac, A. Jaffar Sadiq Ali, S. Gunasekar. Decomposing a Reported Heart Disease Prediction Accuracy into Leakage Hospital Transport and Data Repair on the 918 Row Kaggle Benchmark.

Authors: M. Vijay Anand (ORCID 0000-0002-9182-9265) and R. Augustian Isaac (ORCID 0009-0004-6479-6885), Saveetha Engineering College, Chennai, India; A. Jaffar Sadiq Ali (ORCID 0009-0003-4958-8319), Sri Muthukumaran Institute of Technology, Chennai, India; S. Gunasekar (ORCID 0000-0002-4184-1565), Rajalakshmi Engineering College, Chennai, India. Corresponding author: R. Augustian Isaac. An earlier title of the manuscript was "A Source Linked Audit of a Published Heart Disease Prediction Result on the 918 Row Kaggle Benchmark Across Four Hospitals".

## What is here

| Folder | Content |
|---|---|
| `code/` | The scripts as executed (see the note on cleaning below) |
| `results/full_run/` | Tables, figures, configuration and audit report of the full analysis run of 14 November 2026 |
| `results/remedial_fills/`, `remedial_labdet/`, `remedial_samerows/`, `remedial_splitcal/` | Tables and audit reports of the analyses added after the results were seen (exploratory) |
| `docs/` | Run log (`P13_STATUS.md`) and the two change logs that record every analysis added after the results were seen |
| `notebooks/P13_replication.ipynb` | Colab notebook that reruns everything in the order it was executed |
| `results/recalc_26dec/` | Ladder under one cut rule and threshold-free metrics, per-hospital sensitivity, specificity and net benefit, and the two figures drawn from them (exploratory, 26 December 2026) |
| `results/corrected_t_26dec/` | Corrected resampled t intervals (Nadeau and Bengio) for the contrasts reported with t intervals over seeds or repeats: 19 contrasts, with the uncorrected interval over the same units beside each (exploratory, 26 December 2026) |
| `results/addon_26dec/` | Add-on run of 26 December 2026 (exploratory): logistic reference on the 30 leakage-safe random splits, permutation attribution on the 11-learner blend per hospital (two recipe variants), corrected resampled t intervals for the fills-only and zeros-only arms, per-hospital stability tables, audit report, run log and Fig. 4 of the manuscript with its source file |
| `results/addon2_26dec/` | Second add-on run of 26 December 2026 (exploratory): the 30 leakage-safe random splits refitted to save the fitted blend weights, the chosen cuts and the per-row test predictions; every seed reproduces its saved test metrics (largest difference 1.1e-16); summaries, audit report and run log |
| `SHA256SUMS.txt` | Checksum of every file in this release |

| Script | What it does | Run time as executed (CPU) |
|---|---|---|
| `P13_pipeline.py` | Download, linkage of the 918 rows to the UCI source rows, table arms, random-split recipes, nested cross-validation, leave-one-hospital-out, calibration, SHAP, gates, figures. Modes `PHASE0`, `SMOKE_TEST`, `STANDARD_RUN`, `FULL_PAPER_RUN` through the environment variable `P13_MODE` | PHASE0 about 12 min; STANDARD_RUN about 28 min; FULL_PAPER_RUN about 1 h 51 min |
| `P13_pooled_drop_bootstrap.py` | Pooled patient bootstrap of the drop at an unseen hospital, on saved predictions of the full run (17 November 2026). Derived file, see the note on cleaning | not recorded |
| `P13_fills_repaired_only.py` | Arms `fills_only` and `zeros_only`, surrogate fidelity (19 November 2026) | about 15 min |
| `P13_labdet_other_fills_v1.0.py` | Arms `labdet_only` and `other_only` (20 November 2026) | about 18 min |
| `P13_same_rows_recipes_v1.0.py` | Recipes rerun on identical test rows (20 November 2026) | about 18 min |
| `P13_split_sample_calibration_v1.0.py` | Cross-fitted and split-sample calibration shares (20 November 2026) | about 1 min |
| `P13_recalc_saved_predictions_v1.0.py` | Recomputes the ladder (AUC, Brier score, accuracy at a cut of 0.5) and the per-hospital classification measures from the saved predictions of the full run; no model is fitted (26 December 2026). Run outside Colab; needs the three prediction files of the full run in `./in` | about 1 min |
| `P13_corrected_resampled_t_v1.0.py` | Recomputes the paired contrasts of the nested cross-validation and random-split protocols with the corrected resampled t interval, from the saved fold-level and seed-level tables in `results/`; no model is fitted. Usage: `python code/P13_corrected_resampled_t_v1.0.py . results/corrected_t_26dec` | under 1 min |
| `P13_addon_blend_shap_lr_split_v1.0.py` | Add-on run of 26 December 2026: logistic reference on the 30 leakage-safe random splits, fold tables of the fills-only and zeros-only arms, and a permutation attribution on the blend refitted per hospital (50 bootstrap refits, 5 permutations, variants `recipe` and `no_outlier_filter`). Started from `notebooks/P13_addon_v1.0.ipynb` | about 1 h 52 min |
| `P13_addon_attribution_summary_v1.0.py` | Per-hospital within-hospital median and 5th percentile, pair-level flags and the pooled-model summary of the add-on attribution, and the same flags for the TreeSHAP surrogate of the full run; reads saved tables only | under 1 min |
| `P13_fig4_ladder_auc_v1.0.py` | Draws Fig. 4 of the manuscript (AUC at each step of the ladder, blend and logistic reference) from `results/recalc_26dec/ladder_unified.csv` and `results/addon_26dec/tables/lr_random_split_summary.csv`; no model is fitted | under 1 min |
| `P13_addon2_blend_weights_v1.0.py` | Second add-on run of 26 December 2026: refits the 30 leakage-safe random splits with the pipeline's own functions and saves the blend weights, cuts, validation accuracy and per-row predictions; stops if the saved test metrics are not reproduced within 1e-9. Started from `notebooks/P13_addon2_v1.0.ipynb` | about 9 min |
| `P13_corrected_resampled_t_extra_v1.0.py` | Corrected resampled t intervals for five further contrasts (repaired and label-determined fills only against fills only, for both models; leakage-safe model on the filtered test rows); reads saved tables only; writes `results/corrected_t_26dec/corrected_resampled_t_extra.csv` | under 1 min |

Run times are read from the run log and from file times; they are approximate.

## Data

No data file is distributed here. The scripts download the public files themselves:

- Kaggle "Heart Failure Prediction Dataset" (fedesoriano), `heart.csv`, 918 rows: https://www.kaggle.com/datasets/fedesoriano/heart-failure-prediction . The licence field on the Kaggle page reads "Database: Open Database, Contents: (c) Original Authors".
- UCI Machine Learning Repository, Heart Disease (Cleveland, Hungarian, Switzerland, VA Long Beach) and Statlog (Heart), both CC BY 4.0: https://archive.ics.uci.edu/dataset/45/heart+disease and https://archive.ics.uci.edu/dataset/145/statlog+heart .

Tables that hold patient rows of these datasets (the label or the recorded values) and the saved per-row predictions were left out of `results/`; they are rebuilt by the scripts.

## How to rerun

Open `notebooks/P13_replication.ipynb` in Google Colab (CPU runtime) and run the cells in order. The notebook mounts Google Drive, because the scripts write to the folder `MyDrive/MI10_P13`, and it stops if that folder already holds results.

The scripts can also be started by hand, in this order, from one folder that holds all six files:

```
P13_MODE=PHASE0 P13_IN_COLAB=1 python P13_pipeline.py
P13_MODE=STANDARD_RUN P13_IN_COLAB=1 python P13_pipeline.py
P13_MODE=FULL_PAPER_RUN P13_IN_COLAB=1 python P13_pipeline.py
python P13_pooled_drop_bootstrap.py
P13_MODE=FULL_PAPER_RUN P13_IN_COLAB=1 python P13_fills_repaired_only.py
P13_MODE=FULL_PAPER_RUN P13_IN_COLAB=1 python P13_labdet_other_fills_v1.0.py
P13_MODE=FULL_PAPER_RUN P13_IN_COLAB=1 python P13_same_rows_recipes_v1.0.py
P13_MODE=FULL_PAPER_RUN P13_IN_COLAB=1 python P13_split_sample_calibration_v1.0.py
```

A run has succeeded when the script ends with the line `missing outputs: none`.

## Environment of the executed run

Python 3.13.18, scikit-learn 1.6.1, shap 0.54.1, numpy 2.4.6, pandas 2.2.3 (from `results/full_run/config/env_lock.json`), on Google Colab, CPU only. The versions of scipy, statsmodels, matplotlib, kagglehub and pyarrow were not recorded. With other versions small numerical differences are possible.

## Note on cleaning

Five scripts are the executed files with one change: the run account (an e-mail address) was removed. The sixth, `P13_pooled_drop_bootstrap.py`, is derived: the executed job script served three studies, so only the part for this study is released, with a short ending written for one study; its helper lines and the function `p13` are as executed. Because of this the checksum of `code/P13_pipeline.py` differs from the executed file, whose SHA-256 is `47fdf2dc5798ce0c9e07cf95012ebaf852f4495a460eb7621b3b18526616b919`. No line of analysis code was changed.

## Licence and citation

Code: MIT licence (see `LICENSE`). Please cite the article and the Zenodo record of this repository; the DOI is shown on the Zenodo record and in `CITATION.cff` of later releases.
