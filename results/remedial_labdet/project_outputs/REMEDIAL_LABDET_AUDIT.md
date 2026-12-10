# P13 LABDET_OTHER audit (exploratory, post-look; disclosed in GATE_CHANGELOG_P13_postlook_20nov.md)
mode FULL_PAPER_RUN, model version p13-v1.1, 10 repeats x 5 folds, same seeds and folds as the FULL nested CV. Runtime 1086 s.
Reproducibility (repaired repeat 0 vs saved nested_cv.csv): max abs AUC difference 0.0; (fills_only repeat 0 vs job_134 table): 0.0 -> PASS

## Counts
{
 "cells_labdet": 454,
 "cells_other": 205,
 "cells_total": 659,
 "rows_with_labdet": 377,
 "rows_with_other": 92,
 "rows_with_both": 82,
 "labdet_by_field": {
  "ST_Slope": 307,
  "FastingBS": 90,
  "ExerciseAngina": 55,
  "RestingECG": 2
 },
 "other_by_field": {
  "Oldpeak": 62,
  "RestingBP": 59,
  "MaxHR": 55,
  "Cholesterol": 29
 }
}

## Nested-CV AUC and accuracy by arm (mean over repeats)
| arm | model | auc | acc | n_repeats |
|---|---|---|---|---|
| as_published | fwc_blend | 0.9172 | 0.8544 | 10 |
| as_published | ref_lr | 0.9218 | 0.8579 | 10 |
| labdet_only | fwc_blend | 0.8737 | 0.7998 | 10 |
| labdet_only | ref_lr | 0.8795 | 0.7967 | 10 |
| other_only | fwc_blend | 0.9167 | 0.8498 | 10 |
| other_only | ref_lr | 0.921 | 0.8576 | 10 |
| fills_only | fwc_blend | 0.8644 | 0.7919 | 10 |
| fills_only | ref_lr | 0.8739 | 0.7922 | 10 |
| zeros_only | fwc_blend | 0.9171 | 0.853 | 10 |
| zeros_only | ref_lr | 0.9218 | 0.8574 | 10 |
| repaired | fwc_blend | 0.8605 | 0.7876 | 10 |
| repaired | ref_lr | 0.8732 | 0.7912 | 10 |

## Paired contrasts over repeats (arm minus reference; negative = loss when the cells are set to missing)
| model | metric | contrast | diff | sd | ci_lo | ci_hi | n | p |
|---|---|---|---|---|---|---|---|---|
| fwc_blend | auc | labdet_only minus as_published | -0.0436 | 0.0034 | -0.046 | -0.0412 | 10 | 0.0 |
| fwc_blend | auc | other_only minus as_published | -0.0005 | 0.0025 | -0.0023 | 0.0013 | 10 | 0.5445 |
| fwc_blend | auc | labdet_only minus fills_only | 0.0093 | 0.0062 | 0.0048 | 0.0137 | 10 | 0.0011 |
| fwc_blend | auc | other_only minus fills_only | 0.0523 | 0.0057 | 0.0483 | 0.0564 | 10 | 0.0 |
| fwc_blend | auc | labdet_only minus other_only | -0.0431 | 0.0041 | -0.046 | -0.0401 | 10 | 0.0 |
| fwc_blend | auc | repaired minus as_published | -0.0567 | 0.0088 | -0.0631 | -0.0504 | 10 | 0.0 |
| fwc_blend | acc | labdet_only minus as_published | -0.0547 | 0.0064 | -0.0593 | -0.0501 | 10 | 0.0 |
| fwc_blend | acc | other_only minus as_published | -0.0047 | 0.0075 | -0.01 | 0.0007 | 10 | 0.079 |
| ref_lr | auc | labdet_only minus as_published | -0.0423 | 0.0015 | -0.0433 | -0.0412 | 10 | 0.0 |
| ref_lr | auc | other_only minus as_published | -0.0008 | 0.0002 | -0.0009 | -0.0006 | 10 | 0.0 |
| ref_lr | auc | labdet_only minus fills_only | 0.0056 | 0.0007 | 0.0051 | 0.0061 | 10 | 0.0 |
| ref_lr | auc | other_only minus fills_only | 0.0471 | 0.0016 | 0.046 | 0.0483 | 10 | 0.0 |
| ref_lr | auc | labdet_only minus other_only | -0.0415 | 0.0016 | -0.0426 | -0.0404 | 10 | 0.0 |
| ref_lr | auc | repaired minus as_published | -0.0486 | 0.0015 | -0.0497 | -0.0476 | 10 | 0.0 |
| ref_lr | acc | labdet_only minus as_published | -0.0612 | 0.0037 | -0.0639 | -0.0586 | 10 | 0.0 |
| ref_lr | acc | other_only minus as_published | -0.0003 | 0.0022 | -0.0019 | 0.0013 | 10 | 0.6555 |