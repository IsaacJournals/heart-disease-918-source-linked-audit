# Add-on of 26 December 2026 (exploratory; added after the results were seen)

- `nested_cv_fills_zeros.csv`: fold-level nested-CV table of the fills-only and zeros-only arms (10 repeats x 5 folds, blend and logistic), as written by `code/P13_fills_repaired_only.py` on 19 November 2026.
- `fills_zeros_corrected_t.csv`: corrected resampled t intervals (variance factor 1/J + n_test/n_train, J = 50 folds) of these arms against the as-published arm of `results/full_run/tables/nested_cv.csv`. Computed from the two saved tables; no model was fitted.
- `code/P13_addon_blend_shap_lr_split_v1.0.py` and `notebooks/P13_addon_v1.0.ipynb` add the logistic reference under the random split and a permutation attribution on the blend itself. The run was executed on 26 December 2026 (CPU, 6,744 s, scikit-learn 1.6.1); its outputs are in this folder:
  - `ADDON_AUDIT.md`: audit report of the run, with the three reproducibility checks (all PASS).
  - `addon_run_20261226_140612.log`: run log.
  - `tables/lr_random_split.csv`, `tables/lr_random_split_summary.csv`, `tables/lr_random_split_blend_minus_lr.csv`: logistic reference on the 30 leakage-safe random splits, with ordinary and corrected intervals, and blend minus logistic on the same test rows.
  - `tables/blend_attribution*.csv`: permutation attribution on the 11-learner blend per hospital (50 bootstrap refits, 5 permutations), for the as-published and repaired tables and for two variants (recipe as it stands, three hospitals; recipe without its outlier filter, four hospitals), with between-hospital and within-hospital Spearman agreement. This is a permutation measure, not SHAP.
  - `tables/fills_zeros_means.csv`, `tables/fills_zeros_corrected_t_run.csv`: the fills-only and zeros-only values as written by the run (same values as `fills_zeros_corrected_t.csv`).
  - `checkpoints/attr_design.json`: timed case and number of refits used.
  - `tables/blend_attribution_per_hospital.csv`, `tables/blend_attribution_pairs.csv`, `tables/blend_attribution_pooled_model.csv`, `tables/surrogate_shap_pairs.csv`: per-hospital stability, pair-level flags, pooled-model summary and the same flags for the surrogate, written by `code/P13_addon_attribution_summary_v1.0.py` from the saved tables (sections 4 and 5 of `ADDON_AUDIT.md`).
  - `figures/fig4.*`, `figures/fig4_source.json`: Fig. 4 of the manuscript, written by `code/P13_fig4_ladder_auc_v1.0.py`.
