# Add-on of 26 December 2026 (exploratory; added after the results were seen)

- `nested_cv_fills_zeros.csv`: fold-level nested-CV table of the fills-only and zeros-only arms (10 repeats x 5 folds, blend and logistic), as written by `code/P13_fills_repaired_only.py` on 19 November 2026.
- `fills_zeros_corrected_t.csv`: corrected resampled t intervals (variance factor 1/J + n_test/n_train, J = 50 folds) of these arms against the as-published arm of `results/full_run/tables/nested_cv.csv`. Computed from the two saved tables; no model was fitted.
- `code/P13_addon_blend_shap_lr_split_v1.0.py` and `notebooks/P13_addon_v1.0.ipynb` add the logistic reference under the random split and a permutation attribution on the blend itself. Their outputs are not in this folder yet: the run had not been executed when this note was written.
