# After v1.3.0 (main branch, 26 December 2026; not yet in a release)

Added: the second add-on run of 26 December 2026 (`code/P13_addon2_blend_weights_v1.0.py`, `notebooks/P13_addon2_v1.0.ipynb`, `results/addon2_26dec/`): fitted blend weights, chosen cuts and per-row test predictions of the 30 leakage-safe random splits, with a self-check that every seed reproduces the saved test metrics of the full run. Also added: `code/P13_corrected_resampled_t_extra_v1.0.py` and `results/corrected_t_26dec/corrected_resampled_t_extra.csv` (corrected resampled t intervals for five further contrasts, from saved tables). These analyses are exploratory and were added after the results were seen; no earlier file was changed and no pre-declared gate was changed.

# Release v1.3.0

Added: the add-on run of 26 December 2026 (`code/P13_addon_blend_shap_lr_split_v1.0.py`, `notebooks/P13_addon_v1.0.ipynb`, `results/addon_26dec/`): the logistic reference on the 30 leakage-safe random splits, a permutation attribution on the 11-learner blend refitted per hospital (two recipe variants), and corrected resampled t intervals for the fills-only and zeros-only arms. Also added: `code/P13_addon_attribution_summary_v1.0.py` (per-hospital stability, pair-level flags, pooled-model summary) and `code/P13_fig4_ladder_auc_v1.0.py` (Fig. 4 of the manuscript, now with the logistic value under the random split). These analyses are exploratory and were added after the results were seen; no earlier file was changed and no pre-declared gate was changed. ORCID iDs of three authors were added to the metadata.

# Release v1.2.0

Added: `code/P13_corrected_resampled_t_v1.0.py` and `results/corrected_t_26dec/corrected_resampled_t.csv` (corrected resampled t intervals for 19 paired contrasts of the nested cross-validation and random-split protocols). This is an exploratory sensitivity analysis of 26 December 2026 on saved result tables; no model was fitted, no earlier file was changed and no pre-declared gate was changed.

# Release v1.1.1

Author list corrected (four authors, see `README.md` and `CITATION.cff`). No code or result file was changed.

# Release v1.1.0

Added: `code/P13_recalc_saved_predictions_v1.0.py` and `results/recalc_26dec/` (ladder under one cut rule and threshold-free metrics, classification measures at the held-out hospital, two figures with their source files). These are exploratory analyses of 26 December 2026 on the saved predictions of the full run; no model was fitted and no earlier file was changed. The author list now has four authors and the manuscript title was changed; see `README.md`.

# Release v1.0.0

First public release. Scripts as executed (run account removed), result tables of the full run of 14 November 2026 and of the analyses added on 17, 19 and 20 November 2026, audit reports, run log, change logs and the replication notebook.
