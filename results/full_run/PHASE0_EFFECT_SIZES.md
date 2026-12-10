# PHASE0_EFFECT_SIZES (Paper 13)

Use these to fix the gates (H2 gap, H3 inflation/drop, H4 CITL) and the FULL repeat counts.

## Linkage
| rows | tier1_exact | tier2_one_field | tier3_two_fields | unmatched | unique_site | ambiguous | unique_rate | ambiguous_rate | statlog_only | n_cleveland | n_hungarian | n_switzerland | n_va |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 918.000 | 918.000 | 0.000 | 0.000 | 0.000 | 918.000 | 0.000 | 1.000 | 0.000 | 0.000 | 303.000 | 293.000 | 123.000 | 199.000 |

## Arm tests (repeat-level)
| model | metric | contrast | diff | sd | ci_lo | ci_hi | n | p | d_z | p_holm |
|---|---|---|---|---|---|---|---|---|---|---|
| fwc_blend | auc | as_published - repaired | 0.059 | 0.011 | -0.038 | 0.156 | 2 | 0.082 | 5.445 | 0.329 |
| fwc_blend | auc | as_published - chol_dropped | -0.003 | 0.000 | -0.005 | 0.000 | 2 | 0.055 | -8.202 | 0.274 |
| fwc_blend | auc | as_published - missing_indicator | -0.004 | 0.003 | -0.034 | 0.026 | 2 | 0.355 | -1.133 | 0.796 |
| ref_lr | auc | as_published - repaired | 0.047 | 0.000 | 0.047 | 0.048 | 2 | 0.001 | 502.384 | 0.006 |
| ref_lr | auc | as_published - chol_dropped | -0.000 | 0.000 | -0.002 | 0.001 | 2 | 0.265 | -1.597 | 0.796 |
| ref_lr | auc | as_published - missing_indicator | -0.006 | 0.000 | -0.010 | -0.003 | 2 | 0.025 | -18.191 | 0.148 |
| fwc_blend vs ref_lr | auc | blend - logistic (as_published) | -0.001 | 0.002 | -0.023 | 0.020 | 2 | 0.543 | -0.618 | 0.796 |

repeat-level SD of nested AUC per arm:
| arm | auc |
|---|---|
| as_published | 0.002 |
| chol_dropped | 0.002 |
| missing_indicator | 0.001 |
| repaired | 0.013 |

## Protocol tests
| metric | contrast | diff | sd | ci_lo | ci_hi | n | p | d_z |
|---|---|---|---|---|---|---|---|---|
| acc | global_both - safe (acc) | 0.031 | 0.042 | -0.013 | 0.075 | 6 | 0.128 | 0.744 |
| auc | global_both - safe (auc) | 0.018 | 0.037 | -0.021 | 0.056 | 6 | 0.288 | 0.485 |
| acc | global_iqr - safe (acc) | 0.029 | 0.040 | -0.014 | 0.071 | 6 | 0.140 | 0.715 |
| acc | global_mi - safe (acc) | 0.025 | 0.027 | -0.004 | 0.053 | 6 | 0.074 | 0.919 |
| acc | safe_on_filtered_test - safe (acc) | -0.001 | 0.010 | -0.012 | 0.009 | 6 | 0.737 | -0.145 |

## LOSO
| arm | model | held_out | n | n_neg | prevalence | mean_pred | auc_eligible | auc | auc_lo | auc_hi | acc | citl | slope | brier | logloss | ece | net_benefit_t02 | net_benefit_t05 | treat_all_t02 | treat_all_t05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| as_published | fwc_basestyle | cleveland | 278 | 155 | 0.442 | 0.502 | True | 0.777 | 0.725 | 0.824 | 0.709 | -0.478 | 0.439 | 0.217 | 0.672 | 0.158 | 0.302 | 0.151 | 0.303 | -0.115 |
| as_published | fwc_basestyle | hungarian | 263 | 173 | 0.342 | 0.403 | True | 0.961 | 0.939 | 0.982 | 0.890 | -0.631 | 1.311 | 0.078 | 0.265 | 0.071 | 0.291 | 0.232 | 0.178 | -0.316 |
| as_published | fwc_basestyle | switzerland | 115 | 7 | 0.939 | 0.773 | False | 0.857 | 0.739 | 0.963 | 0.861 | 2.260 | 0.774 | 0.101 | 0.329 | 0.166 | 0.904 | 0.800 | 0.924 | 0.878 |
| as_published | fwc_basestyle | va | 181 | 48 | 0.735 | 0.702 | True | 0.867 | 0.795 | 0.926 | 0.840 | 0.282 | 0.901 | 0.120 | 0.383 | 0.078 | 0.686 | 0.575 | 0.669 | 0.470 |
| as_published | fwc_blend | cleveland | 303 | 164 | 0.459 | 0.496 | True | 0.784 | 0.732 | 0.827 | 0.733 | -0.371 | 10.000 | 0.210 | 0.726 | 0.150 | 0.326 | 0.191 | 0.323 | -0.083 |
| as_published | fwc_blend | hungarian | 293 | 187 | 0.362 | 0.424 | True | 0.954 | 0.933 | 0.975 | 0.877 | -0.579 | 1.344 | 0.086 | 0.289 | 0.082 | 0.308 | 0.239 | 0.202 | -0.276 |
| as_published | fwc_blend | switzerland | 123 | 8 | 0.935 | 0.752 | False | 0.709 | 0.431 | 0.915 | 0.797 | 2.450 | 0.474 | 0.135 | 0.427 | 0.183 | 0.868 | 0.732 | 0.919 | 0.870 |
| as_published | fwc_blend | va | 199 | 51 | 0.744 | 0.698 | True | 0.852 | 0.785 | 0.905 | 0.794 | 0.383 | 0.872 | 0.129 | 0.401 | 0.072 | 0.698 | 0.538 | 0.680 | 0.487 |
| as_published | ref_lr | cleveland | 303 | 164 | 0.459 | 0.453 | True | 0.834 | 0.791 | 0.878 | 0.769 | 0.059 | 0.543 | 0.175 | 0.565 | 0.112 | 0.330 | 0.228 | 0.323 | -0.083 |
| as_published | ref_lr | hungarian | 293 | 187 | 0.362 | 0.439 | True | 0.956 | 0.934 | 0.975 | 0.898 | -0.760 | 1.230 | 0.087 | 0.294 | 0.077 | 0.301 | 0.259 | 0.202 | -0.276 |
| as_published | ref_lr | switzerland | 123 | 8 | 0.935 | 0.697 | False | 0.805 | 0.649 | 0.936 | 0.780 | 2.660 | 0.738 | 0.148 | 0.455 | 0.238 | 0.900 | 0.715 | 0.919 | 0.870 |
| as_published | ref_lr | va | 199 | 51 | 0.744 | 0.772 | True | 0.870 | 0.802 | 0.928 | 0.869 | -0.274 | 0.937 | 0.106 | 0.360 | 0.057 | 0.698 | 0.613 | 0.680 | 0.487 |
| chol_dropped | fwc_blend | cleveland | 303 | 164 | 0.459 | 0.495 | True | 0.766 | 0.709 | 0.819 | 0.726 | -0.353 | 0.410 | 0.216 | 0.711 | 0.160 | 0.332 | 0.185 | 0.323 | -0.083 |
| chol_dropped | fwc_blend | hungarian | 293 | 187 | 0.362 | 0.440 | True | 0.956 | 0.930 | 0.976 | 0.891 | -0.723 | 1.368 | 0.084 | 0.293 | 0.096 | 0.301 | 0.253 | 0.202 | -0.276 |
| chol_dropped | fwc_blend | switzerland | 123 | 8 | 0.935 | 0.718 | False | 0.689 | 0.432 | 0.944 | 0.740 | 2.802 | 0.389 | 0.167 | 0.517 | 0.217 | 0.835 | 0.675 | 0.919 | 0.870 |
| chol_dropped | fwc_blend | va | 199 | 51 | 0.744 | 0.694 | True | 0.874 | 0.808 | 0.937 | 0.854 | 0.396 | 1.089 | 0.115 | 0.375 | 0.075 | 0.697 | 0.598 | 0.680 | 0.487 |
| chol_dropped | ref_lr | cleveland | 303 | 164 | 0.459 | 0.453 | True | 0.834 | 0.795 | 0.881 | 0.769 | 0.058 | 0.542 | 0.175 | 0.566 | 0.114 | 0.330 | 0.228 | 0.323 | -0.083 |
| chol_dropped | ref_lr | hungarian | 293 | 187 | 0.362 | 0.435 | True | 0.956 | 0.934 | 0.974 | 0.891 | -0.715 | 1.241 | 0.087 | 0.293 | 0.076 | 0.304 | 0.253 | 0.202 | -0.276 |
| chol_dropped | ref_lr | switzerland | 123 | 8 | 0.935 | 0.697 | False | 0.808 | 0.635 | 0.967 | 0.789 | 2.666 | 0.745 | 0.147 | 0.453 | 0.238 | 0.892 | 0.724 | 0.919 | 0.870 |
| chol_dropped | ref_lr | va | 199 | 51 | 0.744 | 0.773 | True | 0.873 | 0.813 | 0.928 | 0.864 | -0.290 | 0.942 | 0.107 | 0.360 | 0.056 | 0.698 | 0.608 | 0.680 | 0.487 |
| missing_indicator | fwc_blend | cleveland | 303 | 164 | 0.459 | 0.502 | True | 0.766 | 0.714 | 0.817 | 0.719 | -0.429 | 0.385 | 0.219 | 0.735 | 0.159 | 0.324 | 0.178 | 0.323 | -0.083 |
| missing_indicator | fwc_blend | hungarian | 293 | 187 | 0.362 | 0.412 | True | 0.950 | 0.927 | 0.971 | 0.846 | -0.484 | 1.309 | 0.087 | 0.281 | 0.073 | 0.315 | 0.208 | 0.202 | -0.276 |
| missing_indicator | fwc_blend | switzerland | 123 | 8 | 0.935 | 0.749 | False | 0.739 | 0.542 | 0.925 | 0.772 | 2.130 | 0.531 | 0.137 | 0.402 | 0.186 | 0.913 | 0.707 | 0.919 | 0.870 |
| missing_indicator | fwc_blend | va | 199 | 51 | 0.744 | 0.714 | True | 0.869 | 0.794 | 0.922 | 0.844 | 0.240 | 1.128 | 0.109 | 0.359 | 0.051 | 0.705 | 0.588 | 0.680 | 0.487 |
| missing_indicator | ref_lr | cleveland | 303 | 164 | 0.459 | 0.430 | True | 0.835 | 0.793 | 0.879 | 0.766 | 0.300 | 0.544 | 0.176 | 0.570 | 0.106 | 0.328 | 0.224 | 0.323 | -0.083 |
| missing_indicator | ref_lr | hungarian | 293 | 187 | 0.362 | 0.394 | True | 0.957 | 0.936 | 0.976 | 0.904 | -0.317 | 1.274 | 0.080 | 0.270 | 0.059 | 0.311 | 0.266 | 0.202 | -0.276 |
| missing_indicator | ref_lr | switzerland | 123 | 8 | 0.935 | 0.756 | False | 0.809 | 0.645 | 0.951 | 0.846 | 2.206 | 0.743 | 0.113 | 0.360 | 0.179 | 0.900 | 0.780 | 0.919 | 0.870 |
| missing_indicator | ref_lr | va | 199 | 51 | 0.744 | 0.752 | True | 0.845 | 0.770 | 0.907 | 0.879 | -0.083 | 0.857 | 0.109 | 0.375 | 0.088 | 0.704 | 0.623 | 0.680 | 0.487 |
| repaired | fwc_blend | cleveland | 303 | 164 | 0.459 | 0.572 | True | 0.807 | 0.758 | 0.853 | 0.690 | -0.748 | 0.744 | 0.199 | 0.590 | 0.136 | 0.347 | 0.149 | 0.323 | -0.083 |
| repaired | fwc_blend | hungarian | 293 | 187 | 0.362 | 0.576 | True | 0.836 | 0.789 | 0.877 | 0.683 | -1.253 | 1.089 | 0.208 | 0.605 | 0.215 | 0.213 | 0.044 | 0.202 | -0.276 |
| repaired | fwc_blend | switzerland | 123 | 8 | 0.935 | 0.588 | False | 0.773 | 0.537 | 0.945 | 0.610 | 3.020 | 0.693 | 0.222 | 0.643 | 0.347 | 0.846 | 0.545 | 0.919 | 0.870 |
| repaired | fwc_blend | va | 199 | 51 | 0.744 | 0.684 | True | 0.705 | 0.615 | 0.779 | 0.729 | 0.447 | 0.484 | 0.187 | 0.570 | 0.130 | 0.666 | 0.472 | 0.680 | 0.487 |
| repaired | ref_lr | cleveland | 303 | 164 | 0.459 | 0.537 | True | 0.853 | 0.806 | 0.891 | 0.752 | -0.517 | 0.936 | 0.164 | 0.500 | 0.100 | 0.348 | 0.211 | 0.323 | -0.083 |
| repaired | ref_lr | hungarian | 293 | 187 | 0.362 | 0.523 | True | 0.893 | 0.846 | 0.931 | 0.799 | -1.186 | 1.053 | 0.157 | 0.484 | 0.161 | 0.242 | 0.160 | 0.202 | -0.276 |
| repaired | ref_lr | switzerland | 123 | 8 | 0.935 | 0.611 | False | 0.746 | 0.539 | 0.942 | 0.691 | 2.954 | 0.760 | 0.203 | 0.596 | 0.324 | 0.870 | 0.626 | 0.919 | 0.870 |
| repaired | ref_lr | va | 199 | 51 | 0.744 | 0.742 | True | 0.747 | 0.674 | 0.829 | 0.754 | 0.014 | 0.632 | 0.164 | 0.507 | 0.078 | 0.683 | 0.497 | 0.680 | 0.487 |

## Per-hospital gap
| arm | model | site | n | auc_random | auc_loso | auc_drop | n_neg | drop_lo | drop_hi | auc_eligible |
|---|---|---|---|---|---|---|---|---|---|---|
| as_published | fwc_basestyle | cleveland | 278 | nan | nan | nan | nan | nan | nan | True |
| as_published | fwc_basestyle | hungarian | 263 | nan | nan | nan | nan | nan | nan | True |
| as_published | fwc_basestyle | switzerland | 115 | nan | nan | nan | nan | nan | nan | False |
| as_published | fwc_basestyle | va | 181 | nan | nan | nan | nan | nan | nan | True |
| as_published | fwc_blend | cleveland | 303 | 0.843 | 0.784 | 0.059 | 164.000 | 0.034 | 0.087 | True |
| as_published | fwc_blend | hungarian | 293 | 0.973 | 0.954 | 0.019 | 187.000 | 0.009 | 0.031 | True |
| as_published | fwc_blend | switzerland | 123 | 0.713 | 0.709 | 0.004 | 8.000 | -0.098 | 0.123 | False |
| as_published | fwc_blend | va | 199 | 0.873 | 0.852 | 0.021 | 51.000 | -0.035 | 0.073 | True |
| as_published | ref_lr | cleveland | 303 | 0.859 | 0.834 | 0.025 | 164.000 | 0.013 | 0.036 | True |
| as_published | ref_lr | hungarian | 293 | 0.964 | 0.956 | 0.008 | 187.000 | 0.002 | 0.016 | True |
| as_published | ref_lr | switzerland | 123 | 0.868 | 0.805 | 0.063 | 8.000 | 0.008 | 0.140 | False |
| as_published | ref_lr | va | 199 | 0.866 | 0.870 | -0.004 | 51.000 | -0.022 | 0.015 | True |
| chol_dropped | fwc_blend | cleveland | 303 | 0.836 | 0.766 | 0.070 | 164.000 | 0.038 | 0.104 | True |
| chol_dropped | fwc_blend | hungarian | 293 | 0.975 | 0.956 | 0.018 | 187.000 | 0.007 | 0.030 | True |
| chol_dropped | fwc_blend | switzerland | 123 | 0.717 | 0.689 | 0.028 | 8.000 | -0.091 | 0.162 | False |
| chol_dropped | fwc_blend | va | 199 | 0.890 | 0.874 | 0.016 | 51.000 | -0.027 | 0.053 | True |
| chol_dropped | ref_lr | cleveland | 303 | 0.857 | 0.834 | 0.023 | 164.000 | 0.011 | 0.036 | True |
| chol_dropped | ref_lr | hungarian | 293 | 0.964 | 0.956 | 0.008 | 187.000 | 0.002 | 0.016 | True |
| chol_dropped | ref_lr | switzerland | 123 | 0.867 | 0.808 | 0.060 | 8.000 | 0.006 | 0.135 | False |
| chol_dropped | ref_lr | va | 199 | 0.870 | 0.873 | -0.003 | 51.000 | -0.020 | 0.015 | True |
| missing_indicator | fwc_blend | cleveland | 303 | 0.831 | 0.766 | 0.065 | 164.000 | 0.033 | 0.096 | True |
| missing_indicator | fwc_blend | hungarian | 293 | 0.972 | 0.950 | 0.021 | 187.000 | 0.009 | 0.037 | True |
| missing_indicator | fwc_blend | switzerland | 123 | 0.705 | 0.739 | -0.034 | 8.000 | -0.124 | 0.045 | False |
| missing_indicator | fwc_blend | va | 199 | 0.891 | 0.869 | 0.022 | 51.000 | -0.004 | 0.056 | True |
| missing_indicator | ref_lr | cleveland | 303 | 0.860 | 0.835 | 0.025 | 164.000 | 0.010 | 0.038 | True |
| missing_indicator | ref_lr | hungarian | 293 | 0.965 | 0.957 | 0.008 | 187.000 | 0.003 | 0.015 | True |
| missing_indicator | ref_lr | switzerland | 123 | 0.839 | 0.809 | 0.030 | 8.000 | 0.000 | 0.065 | False |
| missing_indicator | ref_lr | va | 199 | 0.856 | 0.845 | 0.010 | 51.000 | -0.011 | 0.033 | True |
| repaired | fwc_blend | cleveland | 303 | 0.851 | 0.807 | 0.044 | 164.000 | 0.019 | 0.070 | True |
| repaired | fwc_blend | hungarian | 293 | 0.892 | 0.836 | 0.056 | 187.000 | 0.024 | 0.091 | True |
| repaired | fwc_blend | switzerland | 123 | 0.771 | 0.773 | -0.002 | 8.000 | -0.076 | 0.060 | False |
| repaired | fwc_blend | va | 199 | 0.722 | 0.705 | 0.017 | 51.000 | -0.030 | 0.064 | True |
| repaired | ref_lr | cleveland | 303 | 0.873 | 0.853 | 0.020 | 164.000 | 0.006 | 0.035 | True |
| repaired | ref_lr | hungarian | 293 | 0.895 | 0.893 | 0.002 | 187.000 | -0.005 | 0.011 | True |
| repaired | ref_lr | switzerland | 123 | 0.755 | 0.746 | 0.010 | 8.000 | -0.029 | 0.067 | False |
| repaired | ref_lr | va | 199 | 0.735 | 0.747 | -0.012 | 51.000 | -0.026 | 0.005 | True |

## Meta-audit
| stage | accuracy | auc_eligible_sites |
|---|---|---|
| reported (base paper, one split) | 0.911 | 0.940 |
| base-style recipe, random split | 0.861 | 0.926 |
| leakage-safe, random split | 0.830 | 0.908 |
| leakage-safe, nested CV | 0.861 | 0.918 |
| base-style recipe, LOSO | 0.825 | 0.868 |
| leakage-safe, LOSO | 0.800 | 0.864 |
| leakage-safe, LOSO, repaired | 0.678 | 0.783 |
| leakage-safe, LOSO, chol_dropped | 0.803 | 0.866 |
| leakage-safe, LOSO, missing_indicator | 0.796 | 0.862 |
| logistic reference, LOSO | 0.829 | 0.887 |
| component | d_accuracy | d_auc |
|---|---|---|
| leakage (random split) | 0.031 | 0.018 |
| leakage (LOSO) | 0.025 | 0.005 |
| site (nested CV -> LOSO) | 0.060 | 0.054 |
| shortcut (repaired) | 0.122 | 0.081 |
| shortcut (chol_dropped) | -0.003 | -0.002 |
| shortcut (missing_indicator) | 0.005 | 0.002 |

## Shortcut transport
| alt_arm | held_out | auc_eligible | n | d_auc | d_auc_lo | d_auc_hi | d_brier | d_brier_lo | d_brier_hi |
|---|---|---|---|---|---|---|---|---|---|
| chol_dropped | cleveland | True | 303 | -0.018 | -0.038 | 0.003 | 0.005 | -0.008 | 0.017 |
| chol_dropped | hungarian | True | 293 | 0.002 | -0.009 | 0.012 | -0.002 | -0.009 | 0.006 |
| chol_dropped | switzerland | False | 123 | -0.020 | -0.053 | 0.016 | 0.032 | 0.017 | 0.048 |
| chol_dropped | va | True | 199 | 0.022 | -0.004 | 0.050 | -0.014 | -0.023 | -0.004 |
| repaired | cleveland | True | 303 | 0.023 | -0.022 | 0.073 | -0.011 | -0.045 | 0.020 |
| repaired | hungarian | True | 293 | -0.118 | -0.157 | -0.077 | 0.121 | 0.103 | 0.141 |
| repaired | switzerland | False | 123 | 0.064 | -0.106 | 0.255 | 0.087 | 0.039 | 0.140 |
| repaired | va | True | 199 | -0.148 | -0.213 | -0.089 | 0.058 | 0.031 | 0.086 |
| missing_indicator | cleveland | True | 303 | -0.018 | -0.035 | -0.000 | 0.009 | -0.001 | 0.018 |
| missing_indicator | hungarian | True | 293 | -0.004 | -0.012 | 0.003 | 0.001 | -0.004 | 0.006 |
| missing_indicator | switzerland | False | 123 | 0.030 | -0.029 | 0.103 | 0.002 | -0.013 | 0.016 |
| missing_indicator | va | True | 199 | 0.016 | -0.028 | 0.050 | -0.020 | -0.033 | -0.003 |

## Miscalibration decomposition
| arm | held_out | n | prevalence | mean_pred | logloss_none | logloss_oracle_intercept | logloss_oracle_logistic | excess_total | share_prevalence | share_casemix | n_cal | d_logloss_logistic_minus_intercept | ci_lo | ci_hi | reps |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| as_published | cleveland | 303 | 0.459 | 0.496 | 0.726 | 0.719 | 2.796 | -2.071 | nan | nan | 40 | 1.247 | 0.827 | 1.667 | 30 |
| as_published | hungarian | 293 | 0.362 | 0.424 | 0.289 | 0.271 | 0.260 | 0.029 | 0.623 | 0.377 | 40 | 0.037 | -0.002 | 0.076 | 30 |
| as_published | switzerland | 123 | 0.935 | 0.752 | 0.427 | 0.240 | 0.212 | 0.215 | 0.873 | 0.127 | 40 | 0.014 | -0.038 | 0.067 | 30 |
| as_published | va | 199 | 0.744 | 0.698 | 0.401 | 0.392 | 0.390 | 0.011 | 0.811 | 0.189 | 40 | 0.018 | 0.007 | 0.029 | 30 |
| repaired | cleveland | 303 | 0.459 | 0.572 | 0.590 | 0.547 | 0.536 | 0.053 | 0.804 | 0.196 | 40 | 0.018 | 0.001 | 0.035 | 30 |
| repaired | hungarian | 293 | 0.362 | 0.576 | 0.605 | 0.473 | 0.472 | 0.134 | 0.994 | 0.006 | 40 | 0.025 | 0.012 | 0.038 | 30 |
| repaired | switzerland | 123 | 0.935 | 0.588 | 0.643 | 0.215 | 0.210 | 0.433 | 0.990 | 0.010 | 40 | 0.031 | 0.012 | 0.050 | 30 |
| repaired | va | 199 | 0.744 | 0.684 | 0.570 | 0.557 | 0.509 | 0.060 | 0.216 | 0.784 | 40 | 0.017 | -0.094 | 0.127 | 30 |

## Linkage audit
| kaggle_rows | source_rows | source_rows_expected_removed | kaggle_one_to_one | kaggle_one_to_many | kaggle_one_to_many_beyond_statlog | kaggle_ambiguous_site | kaggle_unmatched | source_rows_never_linked | source_rows_linked_by_several | statlog_rows | statlog_equal_to_a_cleveland_row | statlog_never_linked | non_statlog_never_linked | never_linked_cleveland | never_linked_hungarian | never_linked_switzerland | never_linked_va |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 918 | 1190 | 272 | 646 | 272 | 2 | 0 | 0 | 0 | 0 | 270 | 270 | 0 | 0 | 0 | 0 | 0 | 0 |

## Site predictability
| arm | excluded | macro_auc_ovr | auc_cleveland | auc_hungarian | auc_switzerland | auc_va | auc_outcome_from_zero_codes |
|---|---|---|---|---|---|---|---|
| as_published | none | 0.912 | 0.912 | 0.908 | 0.953 | 0.875 | nan |
| as_published | Cholesterol | 0.875 | 0.903 | 0.891 | 0.851 | 0.854 | nan |
| repaired | none | 0.929 | 0.945 | 0.937 | 0.941 | 0.894 | nan |
| repaired | Cholesterol | 0.886 | 0.932 | 0.923 | 0.807 | 0.883 | nan |
| zero_codes_only | all_but_zero_codes | 0.683 | 0.631 | 0.628 | 0.962 | 0.509 | 0.625 |

## Recalibration summary
| arm | held_out | n_cal | method | abs_citl | brier | ece | slope | reps |
|---|---|---|---|---|---|---|---|---|
| as_published | cleveland | 0 | none | 0.371 | 0.210 | 0.150 | 10.000 | 1 |
| as_published | cleveland | 10 | intercept | 1.085 | 0.228 | 0.190 | 10.000 | 30 |
| as_published | cleveland | 10 | isotonic | 1.268 | 0.229 | 0.161 | 10.000 | 30 |
| as_published | cleveland | 10 | logistic | 4.239 | 0.246 | 0.214 | 10.000 | 30 |
| as_published | cleveland | 10 | none | 0.393 | 0.209 | 0.149 | 10.000 | 30 |
| as_published | cleveland | 10 | venn_abers | 0.257 | 0.207 | 0.109 | 1.645 | 10 |
| as_published | cleveland | 20 | intercept | 0.603 | 0.213 | 0.156 | 10.000 | 30 |
| as_published | cleveland | 20 | isotonic | 0.941 | 0.217 | 0.138 | 10.000 | 30 |
| as_published | cleveland | 20 | logistic | 3.628 | 0.242 | 0.211 | 10.000 | 30 |
| as_published | cleveland | 20 | none | 0.378 | 0.209 | 0.149 | 10.000 | 30 |
| as_published | cleveland | 20 | venn_abers | 0.138 | 0.198 | 0.071 | 1.136 | 10 |
| as_published | cleveland | 40 | intercept | 0.587 | 0.209 | 0.152 | 10.000 | 30 |
| as_published | cleveland | 40 | isotonic | 0.303 | 0.206 | 0.113 | 10.000 | 30 |
| as_published | cleveland | 40 | logistic | 3.529 | 0.238 | 0.197 | 10.000 | 30 |
| as_published | cleveland | 40 | none | 0.377 | 0.209 | 0.149 | 10.000 | 30 |
| as_published | cleveland | 40 | venn_abers | 0.113 | 0.197 | 0.077 | 1.261 | 10 |
| as_published | cleveland | 80 | intercept | 0.425 | 0.207 | 0.152 | 10.000 | 30 |
| as_published | cleveland | 80 | isotonic | 0.191 | 0.201 | 0.091 | 5.510 | 30 |
| as_published | cleveland | 80 | logistic | 4.244 | 0.247 | 0.225 | 10.000 | 30 |
| as_published | cleveland | 80 | none | 0.392 | 0.208 | 0.152 | 10.000 | 30 |
| as_published | cleveland | 80 | venn_abers | 0.061 | 0.194 | 0.082 | 1.130 | 10 |
| as_published | hungarian | 0 | none | 0.579 | 0.086 | 0.082 | 1.344 | 1 |
| as_published | hungarian | 10 | intercept | 0.575 | 0.090 | 0.081 | 1.330 | 30 |
| as_published | hungarian | 10 | isotonic | 4.265 | 0.117 | 0.112 | 10.000 | 30 |
| as_published | hungarian | 10 | logistic | 3.905 | 0.118 | 0.119 | 10.000 | 30 |
| as_published | hungarian | 10 | none | 0.588 | 0.087 | 0.083 | 1.330 | 30 |
| as_published | hungarian | 10 | venn_abers | 0.443 | 0.130 | 0.176 | 3.040 | 10 |
| as_published | hungarian | 20 | intercept | 0.366 | 0.086 | 0.067 | 1.318 | 30 |
| as_published | hungarian | 20 | isotonic | 2.054 | 0.100 | 0.088 | 10.000 | 30 |
| as_published | hungarian | 20 | logistic | 1.760 | 0.097 | 0.082 | 1.695 | 30 |
| as_published | hungarian | 20 | none | 0.581 | 0.087 | 0.083 | 1.318 | 30 |
| as_published | hungarian | 20 | venn_abers | 0.270 | 0.104 | 0.140 | 2.333 | 10 |
| as_published | hungarian | 40 | intercept | 0.229 | 0.084 | 0.061 | 1.317 | 30 |
| as_published | hungarian | 40 | isotonic | 1.011 | 0.097 | 0.079 | 10.000 | 30 |
| as_published | hungarian | 40 | logistic | 0.460 | 0.086 | 0.062 | 1.125 | 30 |
| as_published | hungarian | 40 | none | 0.577 | 0.087 | 0.083 | 1.317 | 30 |
| as_published | hungarian | 40 | venn_abers | 0.218 | 0.092 | 0.091 | 1.617 | 10 |
| as_published | hungarian | 80 | intercept | 0.190 | 0.084 | 0.063 | 1.320 | 30 |
| as_published | hungarian | 80 | isotonic | 0.501 | 0.091 | 0.064 | 10.000 | 30 |
| as_published | hungarian | 80 | logistic | 0.327 | 0.084 | 0.057 | 0.952 | 30 |
| as_published | hungarian | 80 | none | 0.567 | 0.088 | 0.084 | 1.320 | 30 |
| as_published | hungarian | 80 | venn_abers | 0.185 | 0.087 | 0.075 | 1.273 | 10 |
| as_published | switzerland | 0 | none | 2.450 | 0.135 | 0.183 | 0.474 | 1 |
| as_published | switzerland | 10 | intercept | 1.135 | 0.076 | 0.087 | 0.460 | 30 |
| as_published | switzerland | 10 | isotonic | 2.808 | 0.095 | 0.104 | 10.000 | 30 |
| as_published | switzerland | 10 | logistic | 4.007 | 0.128 | 0.141 | 10.000 | 30 |
| as_published | switzerland | 10 | none | 2.547 | 0.137 | 0.189 | 0.438 | 30 |
| as_published | switzerland | 10 | venn_abers | 1.773 | 0.102 | 0.202 | 1.263 | 10 |
| as_published | switzerland | 20 | intercept | 0.478 | 0.060 | 0.051 | 0.490 | 30 |
| as_published | switzerland | 20 | isotonic | 1.939 | 0.069 | 0.053 | 10.000 | 30 |
| as_published | switzerland | 20 | logistic | 1.941 | 0.090 | 0.077 | 9.859 | 30 |
| as_published | switzerland | 20 | none | 2.422 | 0.138 | 0.183 | 0.448 | 30 |
| as_published | switzerland | 20 | venn_abers | 1.140 | 0.075 | 0.108 | 0.927 | 10 |
| as_published | switzerland | 40 | intercept | 0.667 | 0.060 | 0.062 | 0.525 | 30 |
| as_published | switzerland | 40 | isotonic | 1.341 | 0.069 | 0.050 | 10.000 | 30 |
| as_published | switzerland | 40 | logistic | 0.462 | 0.057 | 0.047 | 1.391 | 30 |
| as_published | switzerland | 40 | none | 2.648 | 0.139 | 0.196 | 0.525 | 30 |
| as_published | switzerland | 40 | venn_abers | 1.135 | 0.070 | 0.095 | 0.782 | 10 |
| as_published | switzerland | 80 | intercept | 0.431 | 0.059 | 0.065 | 0.605 | 30 |
| as_published | switzerland | 80 | isotonic | 0.472 | 0.070 | 0.052 | 2.016 | 30 |
| as_published | switzerland | 80 | logistic | 0.190 | 0.061 | 0.046 | 1.124 | 30 |
| as_published | switzerland | 80 | none | 2.480 | 0.141 | 0.195 | 0.514 | 30 |
| as_published | switzerland | 80 | venn_abers | 0.488 | 0.060 | 0.061 | 1.027 | 10 |
| as_published | va | 0 | none | 0.383 | 0.129 | 0.072 | 0.872 | 1 |
| as_published | va | 10 | intercept | 0.446 | 0.130 | 0.080 | 0.870 | 30 |
| as_published | va | 10 | isotonic | 1.653 | 0.155 | 0.135 | 10.000 | 30 |
| as_published | va | 10 | logistic | 1.908 | 0.147 | 0.116 | 1.183 | 30 |
| as_published | va | 10 | none | 0.394 | 0.129 | 0.075 | 0.870 | 30 |
| as_published | va | 10 | venn_abers | 0.614 | 0.152 | 0.143 | 1.710 | 10 |
| as_published | va | 20 | intercept | 0.369 | 0.128 | 0.076 | 0.856 | 30 |
| as_published | va | 20 | isotonic | 0.911 | 0.147 | 0.113 | 10.000 | 30 |
| as_published | va | 20 | logistic | 0.582 | 0.137 | 0.097 | 1.026 | 30 |
| as_published | va | 20 | none | 0.385 | 0.130 | 0.079 | 0.856 | 30 |
| as_published | va | 20 | venn_abers | 0.452 | 0.141 | 0.116 | 1.516 | 10 |
| as_published | va | 40 | intercept | 0.246 | 0.126 | 0.073 | 0.850 | 30 |
| as_published | va | 40 | isotonic | 0.305 | 0.135 | 0.087 | 10.000 | 30 |
| as_published | va | 40 | logistic | 0.236 | 0.129 | 0.084 | 0.859 | 30 |
| as_published | va | 40 | none | 0.375 | 0.129 | 0.082 | 0.850 | 30 |
| as_published | va | 40 | venn_abers | 0.258 | 0.135 | 0.100 | 1.363 | 10 |
| as_published | va | 80 | intercept | 0.246 | 0.125 | 0.076 | 0.896 | 30 |
| as_published | va | 80 | isotonic | 0.316 | 0.131 | 0.077 | 10.000 | 30 |
| as_published | va | 80 | logistic | 0.221 | 0.126 | 0.087 | 1.046 | 30 |
| as_published | va | 80 | none | 0.414 | 0.129 | 0.094 | 0.896 | 30 |
| as_published | va | 80 | venn_abers | 0.294 | 0.130 | 0.082 | 1.257 | 10 |
| repaired | cleveland | 0 | none | 0.748 | 0.199 | 0.136 | 0.744 | 1 |
| repaired | cleveland | 10 | intercept | 0.509 | 0.194 | 0.111 | 0.741 | 30 |
| repaired | cleveland | 10 | isotonic | 2.238 | 0.230 | 0.183 | 10.000 | 30 |
| repaired | cleveland | 10 | logistic | 2.468 | 0.235 | 0.192 | 6.049 | 30 |
| repaired | cleveland | 10 | none | 0.757 | 0.199 | 0.137 | 0.741 | 30 |
| repaired | cleveland | 10 | venn_abers | 0.279 | 0.200 | 0.110 | 1.639 | 10 |
| repaired | cleveland | 20 | intercept | 0.344 | 0.187 | 0.092 | 0.739 | 30 |
| repaired | cleveland | 20 | isotonic | 0.863 | 0.209 | 0.140 | 10.000 | 30 |
| repaired | cleveland | 20 | logistic | 0.416 | 0.194 | 0.113 | 1.027 | 30 |
| repaired | cleveland | 20 | none | 0.747 | 0.200 | 0.137 | 0.739 | 30 |
| repaired | cleveland | 20 | venn_abers | 0.265 | 0.195 | 0.097 | 1.244 | 10 |
| repaired | cleveland | 40 | intercept | 0.199 | 0.184 | 0.082 | 0.741 | 30 |
| repaired | cleveland | 40 | isotonic | 0.282 | 0.197 | 0.113 | 10.000 | 30 |
| repaired | cleveland | 40 | logistic | 0.172 | 0.187 | 0.093 | 1.043 | 30 |
| repaired | cleveland | 40 | none | 0.741 | 0.200 | 0.137 | 0.741 | 30 |
| repaired | cleveland | 40 | venn_abers | 0.126 | 0.187 | 0.071 | 1.099 | 10 |
| repaired | cleveland | 80 | intercept | 0.184 | 0.185 | 0.083 | 0.737 | 30 |
| repaired | cleveland | 80 | isotonic | 0.175 | 0.192 | 0.088 | 0.772 | 30 |
| repaired | cleveland | 80 | logistic | 0.142 | 0.184 | 0.078 | 0.944 | 30 |
| repaired | cleveland | 80 | none | 0.754 | 0.201 | 0.143 | 0.737 | 30 |
| repaired | cleveland | 80 | venn_abers | 0.096 | 0.183 | 0.066 | 1.098 | 10 |
| repaired | hungarian | 0 | none | 1.253 | 0.208 | 0.215 | 1.089 | 1 |
| repaired | hungarian | 10 | intercept | 0.392 | 0.162 | 0.082 | 1.073 | 30 |
| repaired | hungarian | 10 | isotonic | 1.795 | 0.198 | 0.172 | 10.000 | 30 |
| repaired | hungarian | 10 | logistic | 1.133 | 0.194 | 0.159 | 10.000 | 30 |
| repaired | hungarian | 10 | none | 1.262 | 0.209 | 0.216 | 1.073 | 30 |
| repaired | hungarian | 10 | venn_abers | 0.372 | 0.177 | 0.124 | 1.589 | 10 |
| repaired | hungarian | 20 | intercept | 0.226 | 0.157 | 0.059 | 1.071 | 30 |
| repaired | hungarian | 20 | isotonic | 0.877 | 0.180 | 0.125 | 10.000 | 30 |
| repaired | hungarian | 20 | logistic | 0.371 | 0.169 | 0.106 | 0.924 | 30 |
| repaired | hungarian | 20 | none | 1.250 | 0.208 | 0.214 | 1.071 | 30 |
| repaired | hungarian | 20 | venn_abers | 0.196 | 0.166 | 0.081 | 1.368 | 10 |
| repaired | hungarian | 40 | intercept | 0.192 | 0.156 | 0.056 | 1.067 | 30 |
| repaired | hungarian | 40 | isotonic | 0.454 | 0.172 | 0.108 | 10.000 | 30 |
| repaired | hungarian | 40 | logistic | 0.280 | 0.161 | 0.082 | 0.919 | 30 |
| repaired | hungarian | 40 | none | 1.248 | 0.209 | 0.214 | 1.067 | 30 |
| repaired | hungarian | 40 | venn_abers | 0.121 | 0.162 | 0.068 | 1.323 | 10 |
| repaired | hungarian | 80 | intercept | 0.129 | 0.156 | 0.059 | 1.071 | 30 |
| repaired | hungarian | 80 | isotonic | 0.219 | 0.168 | 0.092 | 10.000 | 30 |
| repaired | hungarian | 80 | logistic | 0.167 | 0.159 | 0.074 | 0.915 | 30 |
| repaired | hungarian | 80 | none | 1.245 | 0.209 | 0.215 | 1.071 | 30 |
| repaired | hungarian | 80 | venn_abers | 0.116 | 0.163 | 0.073 | 1.075 | 10 |
| repaired | switzerland | 0 | none | 3.020 | 0.222 | 0.347 | 0.693 | 1 |
| repaired | switzerland | 10 | intercept | 0.792 | 0.066 | 0.064 | 0.664 | 30 |
| repaired | switzerland | 10 | isotonic | 2.603 | 0.085 | 0.091 | 10.000 | 30 |
| repaired | switzerland | 10 | logistic | 3.406 | 0.102 | 0.109 | 10.000 | 30 |
| repaired | switzerland | 10 | none | 3.075 | 0.223 | 0.350 | 0.664 | 30 |
| repaired | switzerland | 10 | venn_abers | 1.622 | 0.091 | 0.174 | 1.054 | 10 |
| repaired | switzerland | 20 | intercept | 0.433 | 0.062 | 0.040 | 0.648 | 30 |
| repaired | switzerland | 20 | isotonic | 1.620 | 0.072 | 0.058 | 10.000 | 30 |
| repaired | switzerland | 20 | logistic | 1.511 | 0.079 | 0.066 | 1.717 | 30 |
| repaired | switzerland | 20 | none | 2.984 | 0.225 | 0.348 | 0.648 | 30 |
| repaired | switzerland | 20 | venn_abers | 1.088 | 0.075 | 0.102 | 0.901 | 10 |
| repaired | switzerland | 40 | intercept | 0.418 | 0.057 | 0.042 | 0.710 | 30 |
| repaired | switzerland | 40 | isotonic | 1.550 | 0.069 | 0.058 | 10.000 | 30 |
| repaired | switzerland | 40 | logistic | 0.400 | 0.060 | 0.044 | 1.187 | 30 |
| repaired | switzerland | 40 | none | 3.142 | 0.227 | 0.357 | 0.709 | 30 |
| repaired | switzerland | 40 | venn_abers | 1.182 | 0.070 | 0.102 | 0.766 | 10 |
| repaired | switzerland | 80 | intercept | 0.262 | 0.064 | 0.050 | 0.614 | 30 |
| repaired | switzerland | 80 | isotonic | 0.434 | 0.072 | 0.056 | 1.405 | 30 |
| repaired | switzerland | 80 | logistic | 0.199 | 0.066 | 0.053 | 1.236 | 30 |
| repaired | switzerland | 80 | none | 2.987 | 0.225 | 0.350 | 0.614 | 30 |
| repaired | switzerland | 80 | venn_abers | 0.633 | 0.070 | 0.084 | 0.786 | 10 |
| repaired | va | 0 | none | 0.447 | 0.187 | 0.130 | 0.484 | 1 |
| repaired | va | 10 | intercept | 0.504 | 0.185 | 0.127 | 0.491 | 30 |
| repaired | va | 10 | isotonic | 0.788 | 0.198 | 0.137 | 10.000 | 30 |
| repaired | va | 10 | logistic | 1.530 | 0.189 | 0.125 | 1.621 | 30 |
| repaired | va | 10 | none | 0.457 | 0.186 | 0.130 | 0.489 | 30 |
| repaired | va | 10 | venn_abers | 0.638 | 0.190 | 0.138 | 1.332 | 10 |
| repaired | va | 20 | intercept | 0.362 | 0.181 | 0.128 | 0.476 | 30 |
| repaired | va | 20 | isotonic | 0.398 | 0.190 | 0.117 | 10.000 | 30 |
| repaired | va | 20 | logistic | 0.522 | 0.175 | 0.093 | 0.875 | 30 |
| repaired | va | 20 | none | 0.448 | 0.188 | 0.133 | 0.476 | 30 |
| repaired | va | 20 | venn_abers | 0.411 | 0.182 | 0.102 | 0.973 | 10 |
| repaired | va | 40 | intercept | 0.209 | 0.178 | 0.122 | 0.474 | 30 |
| repaired | va | 40 | isotonic | 0.231 | 0.181 | 0.093 | 10.000 | 30 |
| repaired | va | 40 | logistic | 0.409 | 0.171 | 0.080 | 0.865 | 30 |
| repaired | va | 40 | none | 0.436 | 0.188 | 0.135 | 0.474 | 30 |
| repaired | va | 40 | venn_abers | 0.222 | 0.174 | 0.080 | 1.032 | 10 |
| repaired | va | 80 | intercept | 0.237 | 0.179 | 0.130 | 0.465 | 30 |
| repaired | va | 80 | isotonic | 0.188 | 0.172 | 0.085 | 0.976 | 30 |
| repaired | va | 80 | logistic | 0.117 | 0.167 | 0.073 | 0.873 | 30 |
| repaired | va | 80 | none | 0.469 | 0.189 | 0.141 | 0.465 | 30 |
| repaired | va | 80 | venn_abers | 0.161 | 0.169 | 0.080 | 0.916 | 10 |

## Gates as provisionally set
| H | value | verdict |
|---|---|---|
| H1 | cleveland: +0.059 (CI 0.034 to 0.087); hungarian: +0.019 (CI 0.009 to 0.031); va: +0.021 (CI -0.035 to 0.073) | PARTIAL |
| H2 | miscalibrated hospitals: ['cleveland', 'hungarian', 'switzerland', 'va']; prevalence share of excess log loss hungarian 0.62, switzerland 0.87, va 0.81; hospitals where slope (case-mix) share >= 0.3 and n=40 logistic beats intercept-only (CI): [] | PARTIAL |
| H3 | cleveland: dAUC -0.018 [-0.038,0.003], dBrier +0.0054 [-0.0080,0.0166]; hungarian: dAUC +0.002 [-0.009,0.012], dBrier -0.0024 [-0.0094,0.0059]; switzerland: dAUC -0.020 [-0.053,0.016], dBrier +0.0321 [0.0165,0.0482]; va: dAUC +0.022 [-0.004,0.050], dBrier -0.0137 [-0.0233,-0.0042] | zero codes -> hospital macro AUC 0.683 (descriptive) | PARTIAL |
| H4 | base-style minus safe accuracy +0.031 (CI -0.013 to 0.075); safe accuracy 0.830 vs reported 0.9107 | PARTIAL |
| H5 | between-hospital median rho min -0.084 (cleveland|switzerland); pairs < 0.7: ['cleveland|hungarian', 'cleveland|switzerland', 'cleveland|va', 'hungarian|switzerland', 'hungarian|va', 'switzerland|va']; also below within-site 5th pct 0.435: ['cleveland|hungarian', 'cleveland|switzerland', 'cleveland|va', 'hungarian|switzerland', 'hungarian|va', 'switzerland|va'] | PASS |
| A1 | unique hospital 1.000, ambiguous 0.000, unmatched 0; one-to-many 272; non-Statlog source rows never linked 0; Statlog rows equal to a Cleveland row 270/270 | PASS |
| A2 | AUC gap +0.059 (CI -0.038 to 0.156, n=2 repeats) | FAIL |