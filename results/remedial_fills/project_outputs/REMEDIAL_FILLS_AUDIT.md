# P13 FILLS_REPAIRED_ONLY audit (exploratory, post-look; disclosed in GATE_CHANGELOG)
mode FULL_PAPER_RUN, model version p13-v1.1, 10 repeats x 5 folds, same seeds and folds as the FULL nested CV. Runtime 907 s.
Reproducibility check (repaired, repeat 0 vs saved nested_cv.csv): max abs AUC difference 0.00e+00 (PASS)

## Counts
| source_absent_cells | rows_with_source_absent | rows_zero_chol | rows_zero_bp | rows_zero_chol_or_bp | rows_in_both | cells_zero_chol_bp | cells_in_both |
|---|---|---|---|---|---|---|---|
| 659 | 387 | 172 | 1 | 172 | 103 | 173 | 0 |

## Nested-CV AUC and accuracy, four arms (mean over repeats)
| arm | model | auc | acc | n_repeats |
|---|---|---|---|---|
| as_published | fwc_blend | 0.9172 | 0.8544 | 10 |
| as_published | ref_lr | 0.9218 | 0.8579 | 10 |
| fills_only | fwc_blend | 0.8644 | 0.7919 | 10 |
| fills_only | ref_lr | 0.8739 | 0.7922 | 10 |
| zeros_only | fwc_blend | 0.9171 | 0.853 | 10 |
| zeros_only | ref_lr | 0.9218 | 0.8574 | 10 |
| repaired | fwc_blend | 0.8605 | 0.7876 | 10 |
| repaired | ref_lr | 0.8732 | 0.7912 | 10 |

## Paired contrasts over repeats (AUC; first minus second)
| model | metric | contrast | diff | sd | ci_lo | ci_hi | n | p |
|---|---|---|---|---|---|---|---|---|
| fwc_blend | auc | as_published - fills_only | 0.0528 | 0.0064 | 0.0482 | 0.0574 | 10 | 0.0 |
| fwc_blend | auc | as_published - zeros_only | 0.0001 | 0.0018 | -0.0012 | 0.0014 | 10 | 0.8579 |
| fwc_blend | auc | as_published - repaired | 0.0567 | 0.0088 | 0.0504 | 0.0631 | 10 | 0.0 |
| fwc_blend | auc | repaired - fills_only | -0.0039 | 0.0078 | -0.0094 | 0.0016 | 10 | 0.1464 |
| fwc_blend | auc | repaired - zeros_only | -0.0566 | 0.0094 | -0.0634 | -0.0499 | 10 | 0.0 |
| ref_lr | auc | as_published - fills_only | 0.0479 | 0.0015 | 0.0468 | 0.049 | 10 | 0.0 |
| ref_lr | auc | as_published - zeros_only | 0.0 | 0.0002 | -0.0001 | 0.0001 | 10 | 0.742 |
| ref_lr | auc | as_published - repaired | 0.0486 | 0.0015 | 0.0476 | 0.0497 | 10 | 0.0 |
| ref_lr | auc | repaired - fills_only | -0.0007 | 0.0003 | -0.001 | -0.0005 | 10 | 0.0 |
| ref_lr | auc | repaired - zeros_only | -0.0486 | 0.0014 | -0.0496 | -0.0476 | 10 | 0.0 |

## SHAP surrogate fidelity (surrogate vs saved blend probabilities)
| protocol | arm | spearman | label_agreement_at_0p5 | mean_abs_diff | auc_surrogate | auc_blend |
|---|---|---|---|---|---|---|
| loso | as_published | 0.8718 | 0.9043 | 0.1162 | 0.832 | 0.8338 |
| loso | repaired | 0.8694 | 0.8524 | 0.1278 | 0.7751 | 0.7814 |
| nested_cv | as_published | 0.9209 | 0.9269 | 0.1049 | 0.9242 | 0.9172 |
| nested_cv | repaired | 0.8991 | 0.8829 | 0.1128 | 0.8649 | 0.8605 |