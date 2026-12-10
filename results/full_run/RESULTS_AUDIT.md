# RESULTS_AUDIT — Paper 13 (Kaggle 918 hidden hospitals, FWC-TabXAI++ re-evaluation)
Mode **FULL_PAPER_RUN** | p13-v1.1 | Sat Nov 14 11:52:07 2026 | account [account removed]


## Traffic-light verdict
| Question | Light | Why (one line) |
|---|---|---|
| H1: Does an unseen hospital lower AUC compared with a random split? (AUC-eligible hospitals only) | 🟡 | cleveland: +0.056 (CI 0.028 to 0.083); hungarian: +0.017 (CI 0.008 to 0.028); va: +0.013 (CI -0.032 to 0.053) |
| H2: Is an unseen hospital miscalibrated beyond a prevalence shift, so a few local patients must refit the slope too? | 🟢 | miscalibrated hospitals: ['cleveland', 'hungarian', 'switzerland', 'va']; prevalence share of excess log loss cleveland 0.26, hungarian 0.39, switzerland 0.97, va 0.68; hospitals where slope (case-mix) share >= 0.3 and n=40 logistic beats intercept-only (CI): ['cleveland'] |
| H3: Does dropping cholesterol (the zero-code channel) change performance at an unseen hospital? | 🟡 | cleveland: dAUC -0.004 [-0.017,0.007], dBrier -0.0032 [-0.0087,0.0021]; hungarian: dAUC -0.000 [-0.009,0.009], dBrier +0.0032 [-0.0030,0.0087]; switzerland: dAUC -0.039 [-0.152,0.021], dBrier -0.0093 [-0.0148,-0.0040]; va: dAUC -0.000 [-0.030,0.025], dBrier -0.0047 [-0.0123,0.0033] | zero codes -> hospital macro AUC 0.683 (descriptive) |
| H4: Does the leakage-safe protocol lower the base-style accuracy? | 🟡 | base-style minus safe accuracy +0.003 (CI -0.011 to 0.016); safe accuracy 0.853 vs reported 0.9107 |
| H5: Do SHAP explanations change between hospitals beyond refit noise? | 🟢 | between-hospital median rho min -0.027 (cleveland|va); pairs < 0.7: ['cleveland|hungarian', 'cleveland|switzerland', 'cleveland|va', 'hungarian|switzerland', 'hungarian|va', 'switzerland|va']; also below within-site 5th pct 0.373: ['cleveland|switzerland', 'cleveland|va', 'hungarian|switzerland', 'hungarian|va', 'switzerland|va'] |
| A1: Does every Kaggle-918 row link to one documented UCI source row? | 🟢 | unique hospital 1.000, ambiguous 0.000, unmatched 0; one-to-many 272; non-Statlog source rows never linked 0; Statlog rows equal to a Cleveland row 270/270 |
| A2: Do zero codes and label-dependent fills inflate pooled AUC? | 🟢 | AUC gap +0.057 (CI 0.050 to 0.063, n=10 repeats) |

**Overall: 🟡 IMPROVE/REFRAME: lead with the claims that hold**

## Meta-audit: reported -> leakage-safe -> unseen hospital -> without shortcut
| stage | accuracy | auc_eligible_sites |
|---|---|---|
| reported (base paper, one split) | 0.911 | 0.940 |
| base-style recipe, random split | 0.856 | 0.927 |
| leakage-safe, random split | 0.853 | 0.918 |
| leakage-safe, nested CV | 0.854 | 0.917 |
| base-style recipe, LOSO | 0.812 | 0.870 |
| leakage-safe, LOSO | 0.799 | 0.863 |
| leakage-safe, LOSO, repaired | 0.687 | 0.788 |
| leakage-safe, LOSO, chol_dropped | 0.815 | 0.862 |
| leakage-safe, LOSO, missing_indicator | 0.784 | 0.860 |
| logistic reference, LOSO | 0.829 | 0.887 |
| component | d_accuracy | d_auc |
|---|---|---|
| leakage (random split) | 0.003 | 0.008 |
| leakage (LOSO) | 0.012 | 0.007 |
| site (nested CV -> LOSO) | 0.055 | 0.054 |
| shortcut (repaired) | 0.112 | 0.075 |
| shortcut (chol_dropped) | -0.016 | 0.002 |
| shortcut (missing_indicator) | 0.015 | 0.004 |

## Per-hospital profile
| site | n | positives | negatives | prevalence | auc_eligible |
|---|---|---|---|---|---|
| cleveland | 303 | 139 | 164 | 0.459 | True |
| hungarian | 293 | 106 | 187 | 0.362 | True |
| switzerland | 123 | 115 | 8 | 0.935 | False |
| va | 199 | 148 | 51 | 0.744 | True |

## Linkage
| rows | tier1_exact | tier2_one_field | tier3_two_fields | unmatched | unique_site | ambiguous | unique_rate | ambiguous_rate | statlog_only | n_cleveland | n_hungarian | n_switzerland | n_va |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 918.000 | 918.000 | 0.000 | 0.000 | 0.000 | 918.000 | 0.000 | 1.000 | 0.000 | 0.000 | 303.000 | 293.000 | 123.000 | 199.000 |
| kaggle_rows | source_rows | source_rows_expected_removed | kaggle_one_to_one | kaggle_one_to_many | kaggle_one_to_many_beyond_statlog | kaggle_ambiguous_site | kaggle_unmatched | source_rows_never_linked | source_rows_linked_by_several | statlog_rows | statlog_equal_to_a_cleveland_row | statlog_never_linked | non_statlog_never_linked | never_linked_cleveland | never_linked_hungarian | never_linked_switzerland | never_linked_va |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 918 | 1190 | 272 | 646 | 272 | 2 | 0 | 0 | 0 | 0 | 270 | 270 | 0 | 0 | 0 | 0 | 0 | 0 |

## Shortcut transport (H3)
| alt_arm | held_out | auc_eligible | n | d_auc | d_auc_lo | d_auc_hi | d_brier | d_brier_lo | d_brier_hi |
|---|---|---|---|---|---|---|---|---|---|
| chol_dropped | cleveland | True | 303 | -0.004 | -0.017 | 0.007 | -0.003 | -0.009 | 0.002 |
| chol_dropped | hungarian | True | 293 | -0.000 | -0.009 | 0.009 | 0.003 | -0.003 | 0.009 |
| chol_dropped | switzerland | False | 123 | -0.039 | -0.152 | 0.021 | -0.009 | -0.015 | -0.004 |
| chol_dropped | va | True | 199 | -0.000 | -0.030 | 0.025 | -0.005 | -0.012 | 0.003 |
| repaired | cleveland | True | 303 | 0.030 | -0.020 | 0.081 | -0.012 | -0.042 | 0.018 |
| repaired | hungarian | True | 293 | -0.100 | -0.134 | -0.069 | 0.097 | 0.081 | 0.112 |
| repaired | switzerland | False | 123 | 0.016 | -0.140 | 0.215 | 0.067 | 0.019 | 0.114 |
| repaired | va | True | 199 | -0.156 | -0.217 | -0.099 | 0.058 | 0.037 | 0.079 |
| missing_indicator | cleveland | True | 303 | -0.009 | -0.020 | 0.002 | 0.003 | -0.004 | 0.008 |
| missing_indicator | hungarian | True | 293 | -0.005 | -0.015 | 0.004 | 0.007 | -0.000 | 0.014 |
| missing_indicator | switzerland | False | 123 | -0.032 | -0.088 | 0.012 | -0.007 | -0.017 | 0.003 |
| missing_indicator | va | True | 199 | 0.003 | -0.022 | 0.030 | -0.004 | -0.015 | 0.007 |

## Miscalibration decomposition (H2)
| arm | held_out | n | prevalence | mean_pred | logloss_none | logloss_oracle_intercept | logloss_oracle_logistic | excess_total | share_prevalence | share_casemix | n_cal | d_logloss_logistic_minus_intercept | ci_lo | ci_hi | reps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| as_published | cleveland | 303 | 0.459 | 0.509 | 0.602 | 0.593 | 0.569 | 0.033 | 0.264 | 0.736 | 40 | -0.010 | -0.014 | -0.006 | 200 |
| as_published | hungarian | 293 | 0.362 | 0.437 | 0.315 | 0.294 | 0.261 | 0.055 | 0.387 | 0.613 | 40 | 0.041 | 0.013 | 0.069 | 200 |
| as_published | switzerland | 123 | 0.935 | 0.693 | 0.469 | 0.224 | 0.217 | 0.252 | 0.971 | 0.029 | 40 | 0.026 | 0.016 | 0.035 | 200 |
| as_published | va | 199 | 0.744 | 0.688 | 0.399 | 0.389 | 0.384 | 0.016 | 0.678 | 0.322 | 40 | 0.020 | 0.014 | 0.026 | 200 |
| repaired | cleveland | 303 | 0.459 | 0.562 | 0.564 | 0.534 | 0.534 | 0.030 | 0.994 | 0.006 | 40 | 0.021 | 0.014 | 0.028 | 200 |
| repaired | hungarian | 293 | 0.362 | 0.553 | 0.563 | 0.466 | 0.453 | 0.110 | 0.881 | 0.119 | 40 | 0.012 | 0.006 | 0.017 | 200 |
| repaired | switzerland | 123 | 0.935 | 0.569 | 0.628 | 0.212 | 0.212 | 0.416 | 1.000 | 0.000 | 40 | 0.042 | 0.026 | 0.057 | 200 |
| repaired | va | 199 | 0.744 | 0.645 | 0.545 | 0.517 | 0.513 | 0.032 | 0.873 | 0.127 | 40 | 0.015 | 0.011 | 0.020 | 200 |

## Source-absent cells
| field | n_filled | purity_given_label | share_pos | by_site |
|---|---|---|---|---|
| Age | 0 | nan | nan | nan |
| Sex | 0 | nan | nan | nan |
| ChestPainType | 0 | nan | nan | nan |
| RestingBP | 59 | 0.169 | 0.661 | {"va": 56, "switzerland": 2, "hungarian": 1} |
| Cholesterol | 29 | 0.103 | 0.379 | {"hungarian": 22, "va": 7} |
| FastingBS | 90 | 1.000 | 0.844 | {"switzerland": 75, "hungarian": 8, "va": 7} |
| RestingECG | 2 | 1.000 | 1.000 | {"hungarian": 1, "switzerland": 1} |
| MaxHR | 55 | 0.145 | 0.636 | {"va": 53, "hungarian": 1, "switzerland": 1} |
| ExerciseAngina | 55 | 1.000 | 0.636 | {"va": 53, "hungarian": 1, "switzerland": 1} |
| Oldpeak | 62 | 0.274 | 0.661 | {"va": 56, "switzerland": 6} |
| ST_Slope | 307 | 1.000 | 0.375 | {"hungarian": 189, "va": 101, "switzerland": 17} |

## Shortcut audit
| site | n | prevalence | chol0_rate | p_hd_chol0 | p_hd_cholpos | auc_chol0_indicator | source_absent_cells | rows_with_source_absent | rows_equal_imputed_constant_after_base_imputation |
|---|---|---|---|---|---|---|---|---|---|
| all | 918 | 0.553 | 0.187 | 0.884 | 0.477 | 0.625 | 659 | 387 | 172.000 |
| cleveland | 303 | 0.459 | 0.000 | nan | 0.459 | nan | 0 | 0 | nan |
| hungarian | 293 | 0.362 | 0.000 | nan | 0.362 | nan | 223 | 198 | nan |
| switzerland | 123 | 0.935 | 1.000 | 0.935 | nan | nan | 103 | 77 | nan |
| va | 199 | 0.744 | 0.246 | 0.755 | 0.740 | nan | 333 | 112 | nan |

## Site predictability
| arm | excluded | macro_auc_ovr | auc_cleveland | auc_hungarian | auc_switzerland | auc_va | auc_outcome_from_zero_codes |
|---|---|---|---|---|---|---|---|
| as_published | none | 0.912 | 0.912 | 0.908 | 0.953 | 0.875 | nan |
| as_published | Cholesterol | 0.875 | 0.903 | 0.891 | 0.851 | 0.854 | nan |
| repaired | none | 0.929 | 0.945 | 0.937 | 0.941 | 0.894 | nan |
| repaired | Cholesterol | 0.886 | 0.932 | 0.923 | 0.807 | 0.883 | nan |
| zero_codes_only | all_but_zero_codes | 0.683 | 0.631 | 0.628 | 0.962 | 0.509 | 0.625 |

## Nested CV (mean over folds and repeats)
| arm | model | auc | acc | brier | citl |
|---|---|---|---|---|---|
| as_published | fwc_blend | 0.917 | 0.854 | 0.114 | 0.106 |
| as_published | ref_lr | 0.922 | 0.858 | 0.107 | 0.000 |
| chol_dropped | fwc_blend | 0.920 | 0.856 | 0.116 | 0.056 |
| chol_dropped | ref_lr | 0.922 | 0.858 | 0.107 | -0.000 |
| missing_indicator | fwc_blend | 0.921 | 0.858 | 0.110 | 0.160 |
| missing_indicator | ref_lr | 0.928 | 0.869 | 0.102 | 0.000 |
| repaired | fwc_blend | 0.861 | 0.788 | 0.150 | -0.042 |
| repaired | ref_lr | 0.873 | 0.791 | 0.142 | -0.001 |

## Arm tests
| model | metric | contrast | diff | sd | ci_lo | ci_hi | n | p | d_z | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|
| fwc_blend | auc | as_published - repaired | 0.057 | 0.009 | 0.050 | 0.063 | 10 | 0.000 | 6.411 | 0.000 |
| fwc_blend | auc | as_published - chol_dropped | -0.003 | 0.004 | -0.006 | 0.000 | 10 | 0.065 | -0.664 | 0.168 |
| fwc_blend | auc | as_published - missing_indicator | -0.004 | 0.006 | -0.008 | 0.000 | 10 | 0.056 | -0.694 | 0.168 |
| ref_lr | auc | as_published - repaired | 0.049 | 0.001 | 0.048 | 0.050 | 10 | 0.000 | 33.047 | 0.000 |
| ref_lr | auc | as_published - chol_dropped | -0.000 | 0.001 | -0.001 | 0.000 | 10 | 0.187 | -0.451 | 0.187 |
| ref_lr | auc | as_published - missing_indicator | -0.006 | 0.001 | -0.007 | -0.006 | 10 | 0.000 | -8.862 | 0.000 |
| fwc_blend vs ref_lr | auc | blend - logistic (as_published) | -0.005 | 0.003 | -0.007 | -0.002 | 10 | 0.002 | -1.313 | 0.010 |

## Protocol decomposition
| protocol | acc | auc | n_test |
|---|---|---|---|
| global_both | 0.856 | 0.927 | 154.000 |
| global_iqr | 0.865 | 0.926 | 154.000 |
| global_mi | 0.856 | 0.919 | 168.000 |
| safe | 0.853 | 0.918 | 168.000 |
| safe_on_filtered_test | 0.854 | 0.920 | 153.833 |
| metric | contrast | diff | sd | ci_lo | ci_hi | n | p | d_z |
|---|---|---|---|---|---|---|---|---|
| acc | global_both - safe (acc) | 0.003 | 0.037 | -0.011 | 0.016 | 30 | 0.690 | 0.074 |
| auc | global_both - safe (auc) | 0.008 | 0.028 | -0.002 | 0.019 | 30 | 0.108 | 0.303 |
| acc | global_iqr - safe (acc) | 0.012 | 0.035 | -0.001 | 0.025 | 30 | 0.068 | 0.346 |
| acc | global_mi - safe (acc) | 0.002 | 0.020 | -0.005 | 0.010 | 30 | 0.518 | 0.119 |
| acc | safe_on_filtered_test - safe (acc) | 0.001 | 0.009 | -0.002 | 0.004 | 30 | 0.508 | 0.122 |

## LOSO (seed-averaged, bootstrap CI)
| arm | model | held_out | n | n_neg | prevalence | mean_pred | auc_eligible | auc | auc_lo | auc_hi | acc | citl | slope | brier | logloss | ece | net_benefit_t02 | net_benefit_t05 | treat_all_t02 | treat_all_t05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| as_published | fwc_basestyle | cleveland | 278 | 155 | 0.442 | 0.498 | True | 0.780 | 0.726 | 0.831 | 0.712 | -0.356 | 0.697 | 0.201 | 0.589 | 0.121 | 0.305 | 0.155 | 0.303 | -0.115 |
| as_published | fwc_basestyle | hungarian | 263 | 173 | 0.342 | 0.433 | True | 0.960 | 0.936 | 0.979 | 0.882 | -0.622 | 2.006 | 0.089 | 0.321 | 0.133 | 0.281 | 0.224 | 0.178 | -0.316 |
| as_published | fwc_basestyle | switzerland | 115 | 7 | 0.939 | 0.738 | False | 0.848 | 0.716 | 0.964 | 0.817 | 2.378 | 0.854 | 0.119 | 0.375 | 0.201 | 0.904 | 0.757 | 0.924 | 0.878 |
| as_published | fwc_basestyle | va | 181 | 48 | 0.735 | 0.706 | True | 0.870 | 0.800 | 0.928 | 0.834 | 0.230 | 1.034 | 0.119 | 0.380 | 0.077 | 0.686 | 0.569 | 0.669 | 0.470 |
| as_published | fwc_blend | cleveland | 303 | 164 | 0.459 | 0.509 | True | 0.777 | 0.724 | 0.829 | 0.729 | -0.340 | 0.648 | 0.202 | 0.602 | 0.129 | 0.319 | 0.188 | 0.323 | -0.083 |
| as_published | fwc_blend | hungarian | 293 | 187 | 0.362 | 0.437 | True | 0.953 | 0.928 | 0.974 | 0.874 | -0.568 | 1.709 | 0.092 | 0.315 | 0.094 | 0.311 | 0.235 | 0.202 | -0.276 |
| as_published | fwc_blend | switzerland | 123 | 8 | 0.935 | 0.693 | False | 0.746 | 0.557 | 0.925 | 0.764 | 2.438 | 0.631 | 0.153 | 0.469 | 0.244 | 0.866 | 0.699 | 0.919 | 0.870 |
| as_published | fwc_blend | va | 199 | 51 | 0.744 | 0.688 | True | 0.860 | 0.799 | 0.912 | 0.829 | 0.387 | 1.246 | 0.125 | 0.399 | 0.115 | 0.695 | 0.573 | 0.680 | 0.487 |
| as_published | ref_lr | cleveland | 303 | 164 | 0.459 | 0.453 | True | 0.834 | 0.785 | 0.879 | 0.769 | 0.059 | 0.543 | 0.175 | 0.565 | 0.112 | 0.330 | 0.228 | 0.323 | -0.083 |
| as_published | ref_lr | hungarian | 293 | 187 | 0.362 | 0.439 | True | 0.956 | 0.934 | 0.975 | 0.898 | -0.760 | 1.230 | 0.087 | 0.294 | 0.077 | 0.301 | 0.259 | 0.202 | -0.276 |
| as_published | ref_lr | switzerland | 123 | 8 | 0.935 | 0.697 | False | 0.805 | 0.630 | 0.954 | 0.780 | 2.660 | 0.738 | 0.148 | 0.455 | 0.238 | 0.900 | 0.715 | 0.919 | 0.870 |
| as_published | ref_lr | va | 199 | 51 | 0.744 | 0.772 | True | 0.870 | 0.800 | 0.925 | 0.869 | -0.274 | 0.937 | 0.106 | 0.360 | 0.057 | 0.698 | 0.613 | 0.680 | 0.487 |
| chol_dropped | fwc_blend | cleveland | 303 | 164 | 0.459 | 0.511 | True | 0.772 | 0.720 | 0.823 | 0.733 | -0.316 | 0.752 | 0.199 | 0.587 | 0.117 | 0.320 | 0.191 | 0.323 | -0.083 |
| chol_dropped | fwc_blend | hungarian | 293 | 187 | 0.362 | 0.456 | True | 0.953 | 0.927 | 0.974 | 0.904 | -0.609 | 1.994 | 0.096 | 0.342 | 0.138 | 0.287 | 0.266 | 0.202 | -0.276 |
| chol_dropped | fwc_blend | switzerland | 123 | 8 | 0.935 | 0.713 | False | 0.707 | 0.456 | 0.910 | 0.772 | 2.394 | 0.586 | 0.144 | 0.449 | 0.222 | 0.866 | 0.707 | 0.919 | 0.870 |
| chol_dropped | fwc_blend | va | 199 | 51 | 0.744 | 0.712 | True | 0.860 | 0.791 | 0.915 | 0.849 | 0.265 | 0.969 | 0.120 | 0.381 | 0.104 | 0.701 | 0.593 | 0.680 | 0.487 |
| chol_dropped | ref_lr | cleveland | 303 | 164 | 0.459 | 0.453 | True | 0.834 | 0.788 | 0.880 | 0.769 | 0.058 | 0.542 | 0.175 | 0.566 | 0.114 | 0.330 | 0.228 | 0.323 | -0.083 |
| chol_dropped | ref_lr | hungarian | 293 | 187 | 0.362 | 0.435 | True | 0.956 | 0.934 | 0.975 | 0.891 | -0.715 | 1.241 | 0.087 | 0.293 | 0.076 | 0.304 | 0.253 | 0.202 | -0.276 |
| chol_dropped | ref_lr | switzerland | 123 | 8 | 0.935 | 0.697 | False | 0.808 | 0.629 | 0.967 | 0.789 | 2.666 | 0.745 | 0.147 | 0.453 | 0.238 | 0.892 | 0.724 | 0.919 | 0.870 |
| chol_dropped | ref_lr | va | 199 | 51 | 0.744 | 0.773 | True | 0.873 | 0.810 | 0.927 | 0.864 | -0.290 | 0.942 | 0.107 | 0.360 | 0.056 | 0.698 | 0.608 | 0.680 | 0.487 |
| missing_indicator | fwc_blend | cleveland | 303 | 164 | 0.459 | 0.493 | True | 0.768 | 0.713 | 0.821 | 0.719 | -0.231 | 0.618 | 0.205 | 0.610 | 0.118 | 0.318 | 0.178 | 0.323 | -0.083 |
| missing_indicator | fwc_blend | hungarian | 293 | 187 | 0.362 | 0.416 | True | 0.948 | 0.924 | 0.970 | 0.853 | -0.350 | 1.899 | 0.099 | 0.344 | 0.119 | 0.305 | 0.215 | 0.202 | -0.276 |
| missing_indicator | fwc_blend | switzerland | 123 | 8 | 0.935 | 0.724 | False | 0.714 | 0.502 | 0.904 | 0.740 | 2.247 | 0.525 | 0.146 | 0.437 | 0.211 | 0.907 | 0.675 | 0.919 | 0.870 |
| missing_indicator | fwc_blend | va | 199 | 51 | 0.744 | 0.686 | True | 0.863 | 0.799 | 0.918 | 0.824 | 0.403 | 1.264 | 0.121 | 0.392 | 0.092 | 0.700 | 0.568 | 0.680 | 0.487 |
| missing_indicator | ref_lr | cleveland | 303 | 164 | 0.459 | 0.430 | True | 0.835 | 0.787 | 0.879 | 0.766 | 0.300 | 0.544 | 0.176 | 0.570 | 0.106 | 0.328 | 0.224 | 0.323 | -0.083 |
| missing_indicator | ref_lr | hungarian | 293 | 187 | 0.362 | 0.394 | True | 0.957 | 0.935 | 0.975 | 0.904 | -0.317 | 1.274 | 0.080 | 0.270 | 0.059 | 0.311 | 0.266 | 0.202 | -0.276 |
| missing_indicator | ref_lr | switzerland | 123 | 8 | 0.935 | 0.756 | False | 0.809 | 0.630 | 0.958 | 0.846 | 2.206 | 0.743 | 0.113 | 0.360 | 0.179 | 0.900 | 0.780 | 0.919 | 0.870 |
| missing_indicator | ref_lr | va | 199 | 51 | 0.744 | 0.752 | True | 0.845 | 0.771 | 0.910 | 0.879 | -0.083 | 0.857 | 0.109 | 0.375 | 0.088 | 0.704 | 0.623 | 0.680 | 0.487 |
| repaired | fwc_blend | cleveland | 303 | 164 | 0.459 | 0.562 | True | 0.807 | 0.755 | 0.853 | 0.713 | -0.578 | 1.041 | 0.190 | 0.564 | 0.106 | 0.347 | 0.172 | 0.323 | -0.083 |
| repaired | fwc_blend | hungarian | 293 | 187 | 0.362 | 0.553 | True | 0.853 | 0.806 | 0.897 | 0.727 | -1.028 | 1.424 | 0.189 | 0.563 | 0.198 | 0.208 | 0.089 | 0.202 | -0.276 |
| repaired | fwc_blend | switzerland | 123 | 8 | 0.935 | 0.569 | False | 0.762 | 0.564 | 0.944 | 0.610 | 2.800 | 0.973 | 0.220 | 0.628 | 0.366 | 0.898 | 0.545 | 0.919 | 0.870 |
| repaired | fwc_blend | va | 199 | 51 | 0.744 | 0.645 | True | 0.703 | 0.618 | 0.787 | 0.698 | 0.578 | 0.776 | 0.183 | 0.545 | 0.111 | 0.688 | 0.442 | 0.680 | 0.487 |
| repaired | ref_lr | cleveland | 303 | 164 | 0.459 | 0.537 | True | 0.853 | 0.808 | 0.894 | 0.752 | -0.517 | 0.936 | 0.164 | 0.500 | 0.100 | 0.348 | 0.211 | 0.323 | -0.083 |
| repaired | ref_lr | hungarian | 293 | 187 | 0.362 | 0.523 | True | 0.893 | 0.852 | 0.930 | 0.799 | -1.186 | 1.053 | 0.157 | 0.484 | 0.161 | 0.242 | 0.160 | 0.202 | -0.276 |
| repaired | ref_lr | switzerland | 123 | 8 | 0.935 | 0.611 | False | 0.746 | 0.520 | 0.947 | 0.691 | 2.954 | 0.760 | 0.203 | 0.596 | 0.324 | 0.870 | 0.626 | 0.919 | 0.870 |
| repaired | ref_lr | va | 199 | 51 | 0.744 | 0.742 | True | 0.747 | 0.660 | 0.826 | 0.754 | 0.014 | 0.632 | 0.164 | 0.507 | 0.078 | 0.683 | 0.497 | 0.680 | 0.487 |

## Recalibration (n=0 and gate n)
| arm | held_out | n_cal | method | abs_citl | brier | ece | slope | reps |
|---|---|---|---|---|---|---|---|---|
| as_published | cleveland | 0 | none | 0.340 | 0.202 | 0.129 | 0.648 | 1 |
| as_published | cleveland | 40 | intercept | 0.256 | 0.199 | 0.114 | 0.646 | 200 |
| as_published | cleveland | 40 | isotonic | 0.310 | 0.208 | 0.114 | 0.240 | 200 |
| as_published | cleveland | 40 | logistic | 0.178 | 0.198 | 0.101 | 0.943 | 200 |
| as_published | cleveland | 40 | none | 0.335 | 0.202 | 0.131 | 0.646 | 200 |
| as_published | cleveland | 40 | venn_abers | 0.152 | 0.199 | 0.083 | 1.132 | 50 |
| as_published | hungarian | 0 | none | 0.568 | 0.092 | 0.094 | 1.709 | 1 |
| as_published | hungarian | 40 | intercept | 0.182 | 0.089 | 0.087 | 1.698 | 200 |
| as_published | hungarian | 40 | isotonic | 1.149 | 0.097 | 0.075 | 0.373 | 200 |
| as_published | hungarian | 40 | logistic | 0.710 | 0.088 | 0.067 | 0.913 | 200 |
| as_published | hungarian | 40 | none | 0.561 | 0.093 | 0.095 | 1.698 | 200 |
| as_published | hungarian | 40 | venn_abers | 0.205 | 0.096 | 0.093 | 1.635 | 50 |
| as_published | switzerland | 0 | none | 2.438 | 0.153 | 0.244 | 0.631 | 1 |
| as_published | switzerland | 40 | intercept | 0.356 | 0.056 | 0.049 | 0.620 | 200 |
| as_published | switzerland | 40 | isotonic | 0.717 | 0.066 | 0.051 | 0.209 | 200 |
| as_published | switzerland | 40 | logistic | 0.340 | 0.059 | 0.047 | 0.741 | 200 |
| as_published | switzerland | 40 | none | 2.525 | 0.154 | 0.248 | 0.620 | 200 |
| as_published | switzerland | 40 | venn_abers | 1.188 | 0.069 | 0.103 | 0.980 | 50 |
| as_published | va | 0 | none | 0.387 | 0.125 | 0.115 | 1.246 | 1 |
| as_published | va | 40 | intercept | 0.199 | 0.123 | 0.083 | 1.235 | 200 |
| as_published | va | 40 | isotonic | 0.571 | 0.134 | 0.092 | 0.310 | 200 |
| as_published | va | 40 | logistic | 0.338 | 0.128 | 0.096 | 0.925 | 200 |
| as_published | va | 40 | none | 0.378 | 0.126 | 0.118 | 1.235 | 200 |
| as_published | va | 40 | venn_abers | 0.239 | 0.130 | 0.091 | 1.436 | 50 |
| repaired | cleveland | 0 | none | 0.578 | 0.190 | 0.106 | 1.041 | 1 |
| repaired | cleveland | 40 | intercept | 0.157 | 0.181 | 0.046 | 1.039 | 200 |
| repaired | cleveland | 40 | isotonic | 0.287 | 0.200 | 0.108 | 0.271 | 200 |
| repaired | cleveland | 40 | logistic | 0.194 | 0.185 | 0.072 | 0.958 | 200 |
| repaired | cleveland | 40 | none | 0.574 | 0.191 | 0.107 | 1.039 | 200 |
| repaired | cleveland | 40 | venn_abers | 0.139 | 0.190 | 0.076 | 1.045 | 50 |
| repaired | hungarian | 0 | none | 1.028 | 0.189 | 0.198 | 1.424 | 1 |
| repaired | hungarian | 40 | intercept | 0.132 | 0.152 | 0.076 | 1.419 | 200 |
| repaired | hungarian | 40 | isotonic | 0.362 | 0.166 | 0.102 | 0.291 | 200 |
| repaired | hungarian | 40 | logistic | 0.236 | 0.153 | 0.075 | 0.959 | 200 |
| repaired | hungarian | 40 | none | 1.021 | 0.189 | 0.196 | 1.419 | 200 |
| repaired | hungarian | 40 | venn_abers | 0.181 | 0.160 | 0.079 | 1.160 | 50 |
| repaired | switzerland | 0 | none | 2.800 | 0.220 | 0.366 | 0.973 | 1 |
| repaired | switzerland | 40 | intercept | 0.255 | 0.054 | 0.036 | 0.905 | 200 |
| repaired | switzerland | 40 | isotonic | 1.106 | 0.068 | 0.055 | 0.197 | 200 |
| repaired | switzerland | 40 | logistic | 0.319 | 0.059 | 0.044 | 0.764 | 200 |
| repaired | switzerland | 40 | none | 2.880 | 0.221 | 0.370 | 0.904 | 200 |
| repaired | switzerland | 40 | venn_abers | 1.184 | 0.068 | 0.102 | 0.975 | 50 |
| repaired | va | 0 | none | 0.578 | 0.183 | 0.111 | 0.776 | 1 |
| repaired | va | 40 | intercept | 0.169 | 0.172 | 0.079 | 0.762 | 200 |
| repaired | va | 40 | isotonic | 0.281 | 0.185 | 0.098 | 0.194 | 200 |
| repaired | va | 40 | logistic | 0.156 | 0.177 | 0.080 | 0.883 | 200 |
| repaired | va | 40 | none | 0.565 | 0.184 | 0.111 | 0.762 | 200 |
| repaired | va | 40 | venn_abers | 0.203 | 0.174 | 0.077 | 0.960 | 50 |

## Per-hospital random-split vs LOSO AUC
| arm | model | site | n | auc_random | auc_loso | auc_drop | n_neg | drop_lo | drop_hi | auc_eligible |
|---|---|---|---|---|---|---|---|---|---|---|
| as_published | fwc_basestyle | cleveland | 278 | nan | nan | nan | nan | nan | nan | True |
| as_published | fwc_basestyle | hungarian | 263 | nan | nan | nan | nan | nan | nan | True |
| as_published | fwc_basestyle | switzerland | 115 | nan | nan | nan | nan | nan | nan | False |
| as_published | fwc_basestyle | va | 181 | nan | nan | nan | nan | nan | nan | True |
| as_published | fwc_blend | cleveland | 303 | 0.833 | 0.777 | 0.056 | 164.000 | 0.028 | 0.083 | True |
| as_published | fwc_blend | hungarian | 293 | 0.970 | 0.953 | 0.017 | 187.000 | 0.008 | 0.028 | True |
| as_published | fwc_blend | switzerland | 123 | 0.777 | 0.746 | 0.032 | 8.000 | -0.041 | 0.091 | False |
| as_published | fwc_blend | va | 199 | 0.873 | 0.860 | 0.013 | 51.000 | -0.032 | 0.053 | True |
| as_published | ref_lr | cleveland | 303 | 0.862 | 0.834 | 0.027 | 164.000 | 0.015 | 0.041 | True |
| as_published | ref_lr | hungarian | 293 | 0.965 | 0.956 | 0.009 | 187.000 | 0.003 | 0.016 | True |
| as_published | ref_lr | switzerland | 123 | 0.873 | 0.805 | 0.067 | 8.000 | 0.013 | 0.137 | False |
| as_published | ref_lr | va | 199 | 0.875 | 0.870 | 0.005 | 51.000 | -0.009 | 0.021 | True |
| chol_dropped | fwc_blend | cleveland | 303 | 0.835 | 0.772 | 0.062 | 164.000 | 0.034 | 0.091 | True |
| chol_dropped | fwc_blend | hungarian | 293 | 0.977 | 0.953 | 0.024 | 187.000 | 0.012 | 0.039 | True |
| chol_dropped | fwc_blend | switzerland | 123 | 0.797 | 0.707 | 0.090 | 8.000 | 0.005 | 0.198 | False |
| chol_dropped | fwc_blend | va | 199 | 0.874 | 0.860 | 0.014 | 51.000 | -0.037 | 0.063 | True |
| chol_dropped | ref_lr | cleveland | 303 | 0.860 | 0.834 | 0.026 | 164.000 | 0.013 | 0.039 | True |
| chol_dropped | ref_lr | hungarian | 293 | 0.966 | 0.956 | 0.009 | 187.000 | 0.003 | 0.016 | True |
| chol_dropped | ref_lr | switzerland | 123 | 0.875 | 0.808 | 0.067 | 8.000 | 0.013 | 0.139 | False |
| chol_dropped | ref_lr | va | 199 | 0.878 | 0.873 | 0.005 | 51.000 | -0.010 | 0.020 | True |
| missing_indicator | fwc_blend | cleveland | 303 | 0.836 | 0.768 | 0.068 | 164.000 | 0.037 | 0.099 | True |
| missing_indicator | fwc_blend | hungarian | 293 | 0.972 | 0.948 | 0.024 | 187.000 | 0.012 | 0.038 | True |
| missing_indicator | fwc_blend | switzerland | 123 | 0.745 | 0.714 | 0.030 | 8.000 | -0.031 | 0.097 | False |
| missing_indicator | fwc_blend | va | 199 | 0.893 | 0.863 | 0.030 | 51.000 | -0.015 | 0.070 | True |
| missing_indicator | ref_lr | cleveland | 303 | 0.863 | 0.835 | 0.028 | 164.000 | 0.014 | 0.042 | True |
| missing_indicator | ref_lr | hungarian | 293 | 0.966 | 0.957 | 0.009 | 187.000 | 0.003 | 0.016 | True |
| missing_indicator | ref_lr | switzerland | 123 | 0.838 | 0.809 | 0.029 | 8.000 | 0.004 | 0.063 | False |
| missing_indicator | ref_lr | va | 199 | 0.858 | 0.845 | 0.013 | 51.000 | -0.007 | 0.035 | True |
| repaired | fwc_blend | cleveland | 303 | 0.856 | 0.807 | 0.049 | 164.000 | 0.025 | 0.076 | True |
| repaired | fwc_blend | hungarian | 293 | 0.897 | 0.853 | 0.044 | 187.000 | 0.019 | 0.073 | True |
| repaired | fwc_blend | switzerland | 123 | 0.772 | 0.762 | 0.010 | 8.000 | -0.053 | 0.080 | False |
| repaired | fwc_blend | va | 199 | 0.716 | 0.703 | 0.012 | 51.000 | -0.020 | 0.047 | True |
| repaired | ref_lr | cleveland | 303 | 0.874 | 0.853 | 0.021 | 164.000 | 0.007 | 0.035 | True |
| repaired | ref_lr | hungarian | 293 | 0.898 | 0.893 | 0.005 | 187.000 | -0.003 | 0.013 | True |
| repaired | ref_lr | switzerland | 123 | 0.771 | 0.746 | 0.025 | 8.000 | -0.009 | 0.076 | False |
| repaired | ref_lr | va | 199 | 0.742 | 0.747 | -0.006 | 51.000 | -0.022 | 0.010 | True |

## SHAP stability (median Spearman rho / Kendall tau)
| arm | kind | pair | rho | tau |
|---|---|---|---|---|
| as_published | between | cleveland|hungarian | 0.459 | 0.345 |
| as_published | between | cleveland|switzerland | -0.005 | 0.009 |
| as_published | between | cleveland|va | -0.027 | 0.000 |
| as_published | between | hungarian|switzerland | -0.014 | 0.000 |
| as_published | between | hungarian|va | 0.168 | 0.145 |
| as_published | between | switzerland|va | 0.177 | 0.144 |
| as_published | within | cleveland|cleveland | 0.782 | 0.636 |
| as_published | within | hungarian|hungarian | 0.727 | 0.564 |
| as_published | within | switzerland|switzerland | 0.688 | 0.538 |
| as_published | within | va|va | 0.773 | 0.636 |
| repaired | between | cleveland|hungarian | 0.659 | 0.527 |
| repaired | between | cleveland|switzerland | 0.380 | 0.294 |
| repaired | between | cleveland|va | 0.214 | 0.164 |
| repaired | between | hungarian|switzerland | 0.293 | 0.220 |
| repaired | between | hungarian|va | 0.282 | 0.200 |
| repaired | between | switzerland|va | 0.231 | 0.164 |
| repaired | within | cleveland|cleveland | 0.782 | 0.636 |
| repaired | within | hungarian|hungarian | 0.836 | 0.673 |
| repaired | within | switzerland|switzerland | 0.810 | 0.673 |
| repaired | within | va|va | 0.618 | 0.455 |

## Gate changelog
- 2026-11-12 | design (Stage 1) by Paper 13 agent | design | provisional gates; PHASE0 pending
- 2026-11-12 | red-team MUST-FIX 2-4 | H3 replaced (falsifiable shortcut-transport test); AUC gated only at hospitals with >= 20 negatives; H2 split into prevalence vs case-mix | provisional; PHASE0 pending

## Plain-language summary
- The 918-row table mixes four hospitals; H1 asks whether each row's hospital can be recovered from the original files.
- H1 asks how much accuracy is lost at a hospital the model never saw; H2 whether its risk percentages are off there and how many local patients fix them.
- H3 asks whether the way missing cholesterol was typed in (as 0) gives the hospital away; H4 how much the published evaluation recipe flatters the result; H5 whether the 'important features' change between hospitals.
- A1 checks that each row's hospital is recovered; A2 how much pooled accuracy rests on data-entry artefacts (zeros, values filled in where the hospital recorded nothing).