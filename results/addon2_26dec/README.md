# Add-on run 2 of 26 December 2026 (exploratory; added after the results were seen)

Script `code/P13_addon2_blend_weights_v1.0.py`, notebook `notebooks/P13_addon2_v1.0.ipynb` (Google Colab, CPU, 519 s, scikit-learn 1.6.1).

The 30 seeds of the leakage-safe random split (protocol `safe` of the full run) were refitted with the pipeline's own functions. The full run had saved the test metrics of these seeds but not the fitted blend weights, the chosen cuts or the per-row predictions; this run saves them.

Self-check: for all 30 seeds the accuracy at the chosen cut, the AUC, the Brier score, the log loss, n_train and n_test equal the saved values in `results/full_run/tables/protocol_inflation.csv` within 1e-9 (largest difference 1.1e-16). See `tables/addon2_checks.csv`. `ADDON2_AUDIT.md` prints the same difference rounded to 12 decimals, as 0.0. The 2,012 candidate weight vectors of a seed are the 11 single learners, the equal-weight vector and 2,000 Dirichlet draws (`blend_cand` in the pipeline profile).

| File | Content |
|---|---|
| `ADDON2_AUDIT.md` | audit report of the run |
| `addon2_log.txt` | run log |
| `tables/blend_weights_by_seed.csv` | one row per seed: weight of each of the 11 learners, kind of the chosen vector, chosen cut, validation accuracy, test metrics at the chosen cut and at 0.5 |
| `tables/blend_random_split_predictions.csv` | one row per seed and test row: `row` (0-based position in the 918-row Kaggle file), outcome, blend probability, predictions at the chosen cut and at 0.5, probability of each learner |
| `tables/blend_weights_summary.csv`, `blend_cut_summary.csv`, `blend_cut_counts.csv`, `blend_chosen_kind_counts.csv` | summaries over the 30 seeds |
| `tables/blend_random_split_summary.csv` | test metrics over the seeds with ordinary and corrected resampled t intervals |
| `tables/blend_minus_lr_acc_at_0p5.csv` | blend minus logistic reference, accuracy at a cut of 0.5, same test rows per seed |

Weights and cut are chosen on the validation split inside the training rows; the test rows are used only for scoring.
