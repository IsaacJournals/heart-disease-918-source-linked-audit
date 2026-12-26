# P13 ADD-ON audit (exploratory; added after the results were seen; disclosed)
mode FULL_PAPER_RUN, model version p13-v1.1, scikit-learn 1.6.1, runtime 6744 s. Same seeds, splits, folds, learners and code as the FULL run.

## Reproducibility checks
| check | status | max_abs_diff | split_prevalence_max_abs_diff | saved_rows |
|---|---|---|---|---|
| blend 'safe' seed 0 refitted vs saved protocol table | PASS | 0.0 | 0.0 | nan |
| saved fills/zeros fold table vs repeat 0 recomputed here | PASS | 0.0 | nan | 200.0 |
| repaired repeat 0 recomputed vs saved nested_cv.csv | PASS | 0.0 | nan | nan |

## 1. Logistic reference, random split (30 seeds, cut 0.5)
| metric | J | ratio_test_train | mean | sd | naive_lo | naive_hi | corr_lo | corr_hi | corr_p |
|---|---|---|---|---|---|---|---|---|---|
| acc | 30 | 0.224 | 0.8552 | 0.0231 | 0.8465 | 0.8638 | 0.8312 | 0.8791 | 0.0 |
| auc | 30 | 0.224 | 0.9203 | 0.0185 | 0.9134 | 0.9272 | 0.9011 | 0.9395 | 0.0 |
| brier | 30 | 0.224 | 0.1077 | 0.0144 | 0.1023 | 0.113 | 0.0928 | 0.1226 | 0.0 |
| logloss | 30 | 0.224 | 0.3547 | 0.0417 | 0.3392 | 0.3703 | 0.3115 | 0.398 | 0.0 |

Blend minus logistic on the same test rows per seed (blend values from the saved protocol table):
| contrast | J | ratio_test_train | mean | sd | naive_lo | naive_hi | corr_lo | corr_hi | corr_p |
|---|---|---|---|---|---|---|---|---|---|
| blend - logistic (acc, same test rows per seed) | 30 | 0.224 | -0.0018 | 0.0238 | -0.0107 | 0.0071 | -0.0265 | 0.0229 | 0.8835 |
| blend - logistic (auc, same test rows per seed) | 30 | 0.224 | -0.0022 | 0.0139 | -0.0074 | 0.003 | -0.0166 | 0.0123 | 0.7601 |
| blend - logistic (brier, same test rows per seed) | 30 | 0.224 | 0.0026 | 0.0107 | -0.0014 | 0.0066 | -0.0085 | 0.0137 | 0.6333 |
| blend - logistic (logloss, same test rows per seed) | 30 | 0.224 | 0.009 | 0.0292 | -0.0019 | 0.0199 | -0.0213 | 0.0393 | 0.5488 |

## 2. fills_only and zeros_only, fold level (saved table of the earlier remedial job, verified on repeat 0)
| arm | model | auc | acc |
|---|---|---|---|
| fills_only | fwc_blend | 0.8644 | 0.7919 |
| fills_only | ref_lr | 0.8739 | 0.7922 |
| zeros_only | fwc_blend | 0.9171 | 0.853 |
| zeros_only | ref_lr | 0.9218 | 0.8574 |

Corrected resampled t intervals against the saved as_published arm (AUC):
| contrast | unit | J | ratio_test_train | mean | sd | naive_lo | naive_hi | corr_lo | corr_hi | corr_p | repeat_level_mean | repeat_level_lo | repeat_level_hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fills_only - as_published (fwc_blend) | fold | 50 | 0.25 | -0.0528 | 0.0219 | -0.059 | -0.0466 | -0.0757 | -0.03 | 0.0 | -0.0528 | -0.0574 | -0.0482 |
| zeros_only - as_published (fwc_blend) | fold | 50 | 0.25 | -0.0001 | 0.0032 | -0.001 | 0.0008 | -0.0034 | 0.0032 | 0.9501 | -0.0001 | -0.0014 | 0.0012 |
| fills_only - as_published (ref_lr) | fold | 50 | 0.25 | -0.0479 | 0.0113 | -0.0511 | -0.0447 | -0.0596 | -0.0361 | 0.0 | -0.0479 | -0.049 | -0.0468 |
| zeros_only - as_published (ref_lr) | fold | 50 | 0.25 | -0.0 | 0.0006 | -0.0002 | 0.0001 | -0.0006 | 0.0006 | 0.9464 | -0.0 | -0.0001 | 0.0001 |

## 3. Attribution on the blend (permutation measure; not SHAP, not the surrogate)
Design: {"seconds_per_refit_timed": 7.735381364822388, "timed_refits": 16, "cells": 16, "budget_s": 7920.000000000001, "refits_design": 50, "refits_used": 50, "n_perm": 5, "estimated_total_s": 6188.30509185791, "reduced": false}
Differences from block B8: the model is the 11-learner blend refitted per bootstrap sample (B8: gradient boosting on the 11 predictors); the measure is the mean absolute change of the predicted probability when one raw predictor is permuted within the hospital (B8: mean absolute TreeSHAP value); refits per hospital as stated in the design line (B8: 50). Variant 'recipe' keeps the outlier filter of the recipe; variant 'no_outlier_filter' drops it so that a hospital with no usable cholesterol value can be fitted.

Draws and usable refits:
| variant | arm | site | refits_ok | draws | first_skip_reason |
|---|---|---|---|---|---|
| no_outlier_filter | as_published | cleveland | 50 | 50 |  |
| no_outlier_filter | as_published | hungarian | 50 | 50 |  |
| no_outlier_filter | as_published | switzerland | 50 | 50 |  |
| no_outlier_filter | as_published | va | 50 | 50 |  |
| no_outlier_filter | repaired | cleveland | 50 | 50 |  |
| no_outlier_filter | repaired | hungarian | 50 | 50 |  |
| no_outlier_filter | repaired | switzerland | 50 | 50 |  |
| no_outlier_filter | repaired | va | 50 | 50 |  |
| recipe | as_published | cleveland | 50 | 50 |  |
| recipe | as_published | hungarian | 50 | 50 |  |
| recipe | as_published | switzerland | 0 | 50 | skipped: blend could not be fitted (ValueError: Found array with 0 sample(s) (shape=(0,)) while a minimum of 1 is required.) |
| recipe | as_published | va | 50 | 50 |  |
| recipe | repaired | cleveland | 50 | 50 |  |
| recipe | repaired | hungarian | 50 | 50 |  |
| recipe | repaired | switzerland | 0 | 50 | skipped: blend could not be fitted (ValueError: Found array with 0 sample(s) (shape=(0,)) while a minimum of 1 is required.) |
| recipe | repaired | va | 50 | 50 |  |

Spearman agreement (median over pairs):
| variant | arm | kind | pair | rho | tau | top3_jaccard | n_pairs |
|---|---|---|---|---|---|---|---|
| no_outlier_filter | as_published | between | cleveland|hungarian | 0.4 | 0.2727 | 0.2 | 50 |
| no_outlier_filter | as_published | between | cleveland|switzerland | -0.2098 | -0.1468 | 0.2 | 50 |
| no_outlier_filter | as_published | between | cleveland|va | 0.2909 | 0.2 | 0.2 | 50 |
| no_outlier_filter | as_published | between | hungarian|switzerland | 0.1479 | 0.1005 | 0.2 | 50 |
| no_outlier_filter | as_published | between | hungarian|va | 0.471 | 0.3818 | 0.5 | 50 |
| no_outlier_filter | as_published | between | switzerland|va | 0.2548 | 0.1835 | 0.2 | 50 |
| no_outlier_filter | as_published | within | cleveland|cleveland | 0.7455 | 0.6 | 0.5 | 1225 |
| no_outlier_filter | as_published | within | hungarian|hungarian | 0.8 | 0.6364 | 0.5 | 1225 |
| no_outlier_filter | as_published | within | switzerland|switzerland | 0.6734 | 0.5427 | 0.5 | 1225 |
| no_outlier_filter | as_published | within | va|va | 0.8091 | 0.6727 | 0.5 | 1225 |
| no_outlier_filter | repaired | between | cleveland|hungarian | 0.5636 | 0.4364 | 0.5 | 50 |
| no_outlier_filter | repaired | between | cleveland|switzerland | 0.1208 | 0.0957 | 0.2 | 50 |
| no_outlier_filter | repaired | between | cleveland|va | 0.2864 | 0.2 | 0.2 | 50 |
| no_outlier_filter | repaired | between | hungarian|switzerland | 0.1163 | 0.0957 | 0.2 | 50 |
| no_outlier_filter | repaired | between | hungarian|va | 0.1318 | 0.1091 | 0.2 | 50 |
| no_outlier_filter | repaired | between | switzerland|va | 0.0426 | 0.0182 | 0.2 | 50 |
| no_outlier_filter | repaired | within | cleveland|cleveland | 0.7455 | 0.6 | 0.5 | 1225 |
| no_outlier_filter | repaired | within | hungarian|hungarian | 0.7545 | 0.6 | 1.0 | 1225 |
| no_outlier_filter | repaired | within | switzerland|switzerland | 0.5075 | 0.4182 | 0.5 | 1225 |
| no_outlier_filter | repaired | within | va|va | 0.6182 | 0.4545 | 0.5 | 1225 |
| recipe | as_published | between | cleveland|hungarian | 0.4091 | 0.3091 | 0.2 | 50 |
| recipe | as_published | between | cleveland|va | 0.2136 | 0.1455 | 0.2 | 50 |
| recipe | as_published | between | hungarian|va | 0.5045 | 0.3818 | 0.5 | 50 |
| recipe | as_published | within | cleveland|cleveland | 0.7364 | 0.5636 | 0.5 | 1225 |
| recipe | as_published | within | hungarian|hungarian | 0.8 | 0.6364 | 0.5 | 1225 |
| recipe | as_published | within | va|va | 0.7636 | 0.6239 | 0.5 | 1225 |
| recipe | repaired | between | cleveland|hungarian | 0.6364 | 0.4909 | 0.5 | 50 |
| recipe | repaired | between | cleveland|va | -0.0409 | -0.0182 | 0.2 | 50 |
| recipe | repaired | between | hungarian|va | 0.0045 | -0.0182 | 0.2 | 50 |
| recipe | repaired | within | cleveland|cleveland | 0.7364 | 0.5636 | 0.5 | 1225 |
| recipe | repaired | within | hungarian|hungarian | 0.7818 | 0.6364 | 1.0 | 1225 |
| recipe | repaired | within | va|va | 0.3364 | 0.2364 | 0.2 | 1225 |

Gate H5 reading on the blend:
| variant | arm | hospitals | within_5th_percentile | within_median_min | within_median_max | between_median_min | between_median_max | pairs | pairs_below_0p7 | pairs_below_floor | pairs_below_0p7_and_floor |
|---|---|---|---|---|---|---|---|---|---|---|---|
| no_outlier_filter | as_published | 4 | 0.4312 | 0.6734 | 0.8091 | -0.2098 | 0.471 | 6 | 6 | 5 | 5 |
| no_outlier_filter | repaired | 4 | 0.1716 | 0.5075 | 0.7545 | 0.0426 | 0.5636 | 6 | 6 | 4 | 4 |
| recipe | as_published | 3 | 0.4909 | 0.7364 | 0.8 | 0.2136 | 0.5045 | 3 | 3 | 2 | 2 |
| recipe | repaired | 3 | 0.0273 | 0.3364 | 0.7818 | -0.0409 | 0.6364 | 3 | 3 | 2 | 2 |

Three leading predictors per hospital (mean over refits):
| variant | arm | site | n_refits | top1 | v1 | top2 | v2 | top3 | v3 |
|---|---|---|---|---|---|---|---|---|---|
| no_outlier_filter | as_published | cleveland | 50 | ChestPainType | 0.1359 | Oldpeak | 0.0965 | MaxHR | 0.0928 |
| no_outlier_filter | as_published | hungarian | 50 | ST_Slope | 0.3208 | ChestPainType | 0.0519 | ExerciseAngina | 0.0367 |
| no_outlier_filter | as_published | switzerland | 50 | FastingBS | 0.0674 | ST_Slope | 0.033 | ChestPainType | 0.0319 |
| no_outlier_filter | as_published | va | 50 | ST_Slope | 0.1509 | Oldpeak | 0.0969 | ExerciseAngina | 0.0504 |
| no_outlier_filter | repaired | cleveland | 50 | ChestPainType | 0.1359 | Oldpeak | 0.0965 | MaxHR | 0.0928 |
| no_outlier_filter | repaired | hungarian | 50 | Oldpeak | 0.125 | ChestPainType | 0.1227 | ExerciseAngina | 0.1055 |
| no_outlier_filter | repaired | switzerland | 50 | ChestPainType | 0.0457 | ST_Slope | 0.0353 | ExerciseAngina | 0.0277 |
| no_outlier_filter | repaired | va | 50 | ChestPainType | 0.0779 | Age | 0.0744 | Cholesterol | 0.0638 |
| recipe | as_published | cleveland | 50 | ChestPainType | 0.1249 | MaxHR | 0.0985 | Oldpeak | 0.0939 |
| recipe | as_published | hungarian | 50 | ST_Slope | 0.2906 | ChestPainType | 0.0624 | Oldpeak | 0.037 |
| recipe | as_published | va | 50 | ST_Slope | 0.1562 | Oldpeak | 0.0881 | ExerciseAngina | 0.0551 |
| recipe | repaired | cleveland | 50 | ChestPainType | 0.1249 | MaxHR | 0.0985 | Oldpeak | 0.0939 |
| recipe | repaired | hungarian | 50 | ChestPainType | 0.1352 | ExerciseAngina | 0.1131 | Oldpeak | 0.1118 |
| recipe | repaired | va | 50 | MaxHR | 0.0521 | FastingBS | 0.049 | RestingECG | 0.0479 |

## 4. Per-hospital stability and pair-level reading (added 26 December 2026 after the post-run check; computed by `code/P13_addon_attribution_summary_v1.0.py` from `tables/blend_attribution_stability.csv`; no model fitted)
The pooled within-hospital 5th percentile of section 3 is not a sound floor when the ranking inside one hospital is itself unstable, so each hospital's own median and 5th percentile are given here.

Within-hospital Spearman rho per hospital (`tables/blend_attribution_per_hospital.csv`):
| variant | arm | site | within_median | within_p05 | n_pairs |
|---|---|---|---|---|---|
| no_outlier_filter | as_published | cleveland | 0.7455 | 0.4727 | 1225 |
| no_outlier_filter | as_published | hungarian | 0.8000 | 0.5273 | 1225 |
| no_outlier_filter | as_published | switzerland | 0.6734 | 0.3092 | 1225 |
| no_outlier_filter | as_published | va | 0.8091 | 0.5519 | 1225 |
| no_outlier_filter | repaired | cleveland | 0.7455 | 0.4727 | 1225 |
| no_outlier_filter | repaired | hungarian | 0.7545 | 0.4927 | 1225 |
| no_outlier_filter | repaired | switzerland | 0.5075 | -0.0625 | 1225 |
| no_outlier_filter | repaired | va | 0.6182 | 0.1818 | 1225 |
| recipe | as_published | cleveland | 0.7364 | 0.5000 | 1225 |
| recipe | as_published | hungarian | 0.8000 | 0.5909 | 1225 |
| recipe | as_published | va | 0.7636 | 0.4273 | 1225 |
| recipe | repaired | cleveland | 0.7364 | 0.5000 | 1225 |
| recipe | repaired | hungarian | 0.7818 | 0.5636 | 1225 |
| recipe | repaired | va | 0.3364 | -0.1545 | 1225 |

Between-hospital median rho per pair with flags (`tables/blend_attribution_pairs.csv`):
| variant | arm | pair | between_median | n_draws | pooled_p05 | below_0p7 | below_pooled_p05 | below_both_own_p05 | below_both_own_median |
|---|---|---|---|---|---|---|---|---|---|
| no_outlier_filter | as_published | cleveland|hungarian | 0.4000 | 50 | 0.4312 | True | True | True | True |
| no_outlier_filter | as_published | cleveland|switzerland | -0.2098 | 50 | 0.4312 | True | True | True | True |
| no_outlier_filter | as_published | cleveland|va | 0.2909 | 50 | 0.4312 | True | True | True | True |
| no_outlier_filter | as_published | hungarian|switzerland | 0.1479 | 50 | 0.4312 | True | True | True | True |
| no_outlier_filter | as_published | hungarian|va | 0.4710 | 50 | 0.4312 | True | False | True | True |
| no_outlier_filter | as_published | switzerland|va | 0.2548 | 50 | 0.4312 | True | True | True | True |
| no_outlier_filter | repaired | cleveland|hungarian | 0.5636 | 50 | 0.1716 | True | False | False | True |
| no_outlier_filter | repaired | cleveland|switzerland | 0.1208 | 50 | 0.1716 | True | True | False | True |
| no_outlier_filter | repaired | cleveland|va | 0.2864 | 50 | 0.1716 | True | False | False | True |
| no_outlier_filter | repaired | hungarian|switzerland | 0.1163 | 50 | 0.1716 | True | True | False | True |
| no_outlier_filter | repaired | hungarian|va | 0.1318 | 50 | 0.1716 | True | True | True | True |
| no_outlier_filter | repaired | switzerland|va | 0.0426 | 50 | 0.1716 | True | True | False | True |
| recipe | as_published | cleveland|hungarian | 0.4091 | 50 | 0.4909 | True | True | True | True |
| recipe | as_published | cleveland|va | 0.2136 | 50 | 0.4909 | True | True | True | True |
| recipe | as_published | hungarian|va | 0.5045 | 50 | 0.4909 | True | False | False | True |
| recipe | repaired | cleveland|hungarian | 0.6364 | 50 | 0.0273 | True | False | False | True |
| recipe | repaired | cleveland|va | -0.0409 | 50 | 0.0273 | True | True | False | True |
| recipe | repaired | hungarian|va | 0.0045 | 50 | 0.0273 | True | True | False | True |

Pair counts:
| variant | arm | pairs | below_0p7 | below_pooled_p05 | below_both_own_p05 | below_both_own_median |
|---|---|---|---|---|---|---|
| no_outlier_filter | as_published | 6 | 6 | 5 | 6 | 6 |
| no_outlier_filter | repaired | 6 | 6 | 4 | 1 | 6 |
| recipe | as_published | 3 | 3 | 2 | 2 | 3 |
| recipe | repaired | 3 | 3 | 2 | 0 | 3 |

Reading: on the as-published table the between-hospital medians are below 0.7, below both hospitals' own medians and (no_outlier_filter) below both hospitals' own 5th percentile for all six pairs. On the repaired table all pairs stay below 0.7 and below both hospitals' own medians, but the rankings inside VA and Switzerland are unstable (own 5th percentile near or below zero), so a floor test no longer separates disagreement between hospitals from noise within a hospital. Cleveland has no zero cholesterol and no source-absent cell (`results/full_run/tables/shortcut_audit.csv`), so its values are identical in both arms. Under variant 'recipe' no Switzerland row is left for fitting (all 123 cholesterol values are zero).

The same flags for the TreeSHAP surrogate of the full run (`tables/surrogate_shap_pairs.csv`, from `results/full_run/tables/shap_stability.csv`):
| arm | pair | between_median | pooled_p05 | own_p05_a | own_p05_b | below_0p7 | below_pooled_p05 | below_both_own_p05 | below_both_own_median |
|---|---|---|---|---|---|---|---|---|---|
| as_published | cleveland|hungarian | 0.4591 | 0.3727 | 0.5273 | 0.3091 | True | False | False | True |
| as_published | cleveland|switzerland | -0.0045 | 0.3727 | 0.5273 | 0.3125 | True | True | True | True |
| as_published | cleveland|va | -0.0273 | 0.3727 | 0.5273 | 0.4200 | True | True | True | True |
| as_published | hungarian|switzerland | -0.0141 | 0.3727 | 0.3091 | 0.3125 | True | True | True | True |
| as_published | hungarian|va | 0.1682 | 0.3727 | 0.3091 | 0.4200 | True | True | True | True |
| as_published | switzerland|va | 0.1775 | 0.3727 | 0.3125 | 0.4200 | True | True | True | True |
| repaired | cleveland|hungarian | 0.6591 | 0.4182 | 0.5273 | 0.5927 | True | False | False | True |
| repaired | cleveland|switzerland | 0.3796 | 0.4182 | 0.5273 | 0.5723 | True | True | True | True |
| repaired | cleveland|va | 0.2136 | 0.4182 | 0.5273 | 0.2455 | True | True | True | True |
| repaired | hungarian|switzerland | 0.2926 | 0.4182 | 0.5927 | 0.5723 | True | True | True | True |
| repaired | hungarian|va | 0.2818 | 0.4182 | 0.5927 | 0.2455 | True | True | False | True |
| repaired | switzerland|va | 0.2309 | 0.4182 | 0.5723 | 0.2455 | True | True | True | True |

## 5. Pooled-model attribution (variant 'recipe'; blend fitted on all rows, so the attribution is in sample; one fit per arm)
Mean absolute change of the predicted probability per predictor, on the rows of each hospital (`tables/blend_attribution_pooled_model.csv`):
| arm | site | Age | RestingBP | Cholesterol | MaxHR | Oldpeak | Sex | ChestPainType | FastingBS | RestingECG | ExerciseAngina | ST_Slope |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| as_published | cleveland | 0.0151 | 0.0099 | 0.0000 | 0.0152 | 0.0336 | 0.0246 | 0.0366 | 0.0121 | 0.0148 | 0.0172 | 0.0450 |
| as_published | hungarian | 0.0132 | 0.0097 | 0.0000 | 0.0157 | 0.0283 | 0.0199 | 0.0384 | 0.0060 | 0.0011 | 0.0180 | 0.0773 |
| as_published | switzerland | 0.0131 | 0.0093 | 0.0000 | 0.0139 | 0.0366 | 0.0082 | 0.0264 | 0.0307 | 0.0031 | 0.0126 | 0.0547 |
| as_published | va | 0.0121 | 0.0093 | 0.0000 | 0.0117 | 0.0313 | 0.0029 | 0.0331 | 0.0225 | 0.0066 | 0.0122 | 0.0488 |
| repaired | cleveland | 0.0589 | 0.0404 | 0.0186 | 0.0583 | 0.0890 | 0.0840 | 0.1818 | 0.0163 | 0.0258 | 0.0905 | 0.0384 |
| repaired | hungarian | 0.0474 | 0.0371 | 0.0201 | 0.0583 | 0.0781 | 0.0637 | 0.1927 | 0.0091 | 0.0228 | 0.1021 | 0.0064 |
| repaired | switzerland | 0.0519 | 0.0524 | 0.0000 | 0.0599 | 0.0635 | 0.0315 | 0.0908 | 0.0074 | 0.0313 | 0.0706 | 0.0325 |
| repaired | va | 0.0459 | 0.0295 | 0.0242 | 0.0435 | 0.0844 | 0.0117 | 0.1155 | 0.0492 | 0.0409 | 0.0954 | 0.0218 |

Leading and second predictor:
| arm | site | leading | value | second | second_value |
|---|---|---|---|---|---|
| as_published | cleveland | ST_Slope | 0.0450 | ChestPainType | 0.0366 |
| as_published | hungarian | ST_Slope | 0.0773 | ChestPainType | 0.0384 |
| as_published | switzerland | ST_Slope | 0.0547 | Oldpeak | 0.0366 |
| as_published | va | ST_Slope | 0.0488 | ChestPainType | 0.0331 |
| repaired | cleveland | ChestPainType | 0.1818 | ExerciseAngina | 0.0905 |
| repaired | hungarian | ChestPainType | 0.1927 | ExerciseAngina | 0.1021 |
| repaired | switzerland | ChestPainType | 0.0908 | ExerciseAngina | 0.0706 |
| repaired | va | ChestPainType | 0.1155 | ExerciseAngina | 0.0954 |

## 6. Residuals of the reproducibility checks in scientific notation
| check | status | max_abs_diff | split_prevalence_max_abs_diff | saved_rows |
|---|---|---|---|---|
| blend 'safe' seed 0 refitted vs saved protocol table | PASS | 5.551e-17 | 0.0000 | nan |
| saved fills/zeros fold table vs repeat 0 recomputed here | PASS | 1.110e-16 | nan | 200.0000 |
| repaired repeat 0 recomputed vs saved nested_cv.csv | PASS | 0.000e+00 | nan | nan |
P values printed as 0.0 in sections 1 and 2 are below 0.00005; the unrounded values are in the CSV files.

## 7. Figure
`figures/fig4.*` (Fig. 4 of the manuscript: AUC at each step of the ladder for the blend and the logistic reference) is drawn by `code/P13_fig4_ladder_auc_v1.0.py` from `results/recalc_26dec/ladder_unified.csv` and `tables/lr_random_split_summary.csv`; `figures/fig4_source.json` lists every value drawn.
