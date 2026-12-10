# P13 SPLIT_SAMPLE_CALIBRATION audit (exploratory, post-look; disclosed in GATE_CHANGELOG_P13_postlook_20nov.md)
mode FULL_PAPER_RUN, model version p13-v1.1; split-sample draws 200 per n_cal; cross-fit repeats 100. Runtime 46 s.
Reproducibility (in-sample shares vs saved recal_decomposition.csv): max abs difference 1.1102230246251565e-16 -> PASS

## In-sample shares (recomputed)
| arm | held_out | n | L_none | L_int | L_log | share_prevalence | share_casemix |
|---|---|---|---|---|---|---|---|
| as_published | cleveland | 303 | 0.602 | 0.593 | 0.569 | 0.264 | 0.736 |
| as_published | hungarian | 293 | 0.315 | 0.294 | 0.261 | 0.387 | 0.613 |
| as_published | switzerland | 123 | 0.469 | 0.224 | 0.217 | 0.971 | 0.029 |
| as_published | va | 199 | 0.399 | 0.389 | 0.384 | 0.678 | 0.322 |
| repaired | cleveland | 303 | 0.564 | 0.534 | 0.534 | 0.994 | 0.006 |
| repaired | hungarian | 293 | 0.563 | 0.466 | 0.453 | 0.881 | 0.119 |
| repaired | switzerland | 123 | 0.628 | 0.212 | 0.212 | 1.0 | 0.0 |
| repaired | va | 199 | 0.545 | 0.517 | 0.513 | 0.873 | 0.127 |

## Split-sample shares (fit on n_cal patients, scored on the rest)
| arm | held_out | n_hospital | n_cal | draws | L_none | L_int | L_log | share_prevalence_of_means | share_casemix_of_means | per_draw_share_prevalence_median | per_draw_lo | per_draw_hi | draws_with_positive_gain | logistic_minus_intercept | lvi_ci_lo | lvi_ci_hi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| as_published | cleveland | 303 | 20 | 200 | 0.602 | 0.605 | 0.648 | nan | nan | 0.199 | -6.469 | 3.372 | 107 | 0.043 | 0.01 | 0.076 |
| as_published | cleveland | 303 | 40 | 200 | 0.603 | 0.601 | 0.592 | 0.1 | 0.9 | 0.219 | -3.483 | 0.724 | 162 | -0.01 | -0.014 | -0.006 |
| as_published | cleveland | 303 | 80 | 200 | 0.602 | 0.597 | 0.579 | 0.211 | 0.789 | 0.25 | -0.991 | 0.851 | 190 | -0.018 | -0.02 | -0.016 |
| as_published | cleveland | 303 | 120 | 200 | 0.601 | 0.595 | 0.575 | 0.242 | 0.758 | 0.266 | -0.359 | 1.377 | 189 | -0.019 | -0.021 | -0.018 |
| as_published | hungarian | 293 | 20 | 200 | 0.316 | 0.301 | 0.486 | nan | nan | 0.453 | -0.273 | 2.816 | 100 | 0.184 | 0.138 | 0.231 |
| as_published | hungarian | 293 | 40 | 200 | 0.316 | 0.298 | 0.339 | nan | nan | 0.414 | 0.102 | 1.465 | 153 | 0.041 | 0.013 | 0.069 |
| as_published | hungarian | 293 | 80 | 200 | 0.315 | 0.296 | 0.279 | 0.52 | 0.48 | 0.404 | 0.197 | 1.689 | 182 | -0.018 | -0.022 | -0.013 |
| as_published | hungarian | 293 | 120 | 200 | 0.314 | 0.296 | 0.272 | 0.441 | 0.559 | 0.392 | 0.099 | 1.242 | 189 | -0.024 | -0.027 | -0.021 |
| as_published | switzerland | 123 | 20 | 200 | 0.471 | 0.238 | 0.466 | 57.053 | -56.053 | 1.49 | 0.964 | 7.086 | 142 | 0.228 | 0.181 | 0.275 |
| as_published | switzerland | 123 | 40 | 200 | 0.471 | 0.22 | 0.246 | 1.114 | -0.114 | 1.0 | 0.949 | 3.015 | 194 | 0.026 | 0.016 | 0.035 |
| as_published | switzerland | 123 | 80 | 200 | 0.479 | 0.245 | 0.25 | 1.021 | -0.021 | 0.98 | 0.926 | 1.456 | 200 | 0.005 | 0.001 | 0.008 |
| as_published | va | 199 | 20 | 200 | 0.401 | 0.398 | 0.523 | nan | nan | 0.915 | 0.512 | 18.818 | 65 | 0.126 | 0.08 | 0.171 |
| as_published | va | 199 | 40 | 200 | 0.401 | 0.395 | 0.415 | nan | nan | 0.789 | 0.361 | 12.922 | 104 | 0.02 | 0.014 | 0.026 |
| as_published | va | 199 | 80 | 200 | 0.397 | 0.388 | 0.392 | 1.657 | -0.657 | 0.782 | 0.395 | 10.185 | 154 | 0.004 | 0.002 | 0.005 |
| as_published | va | 199 | 120 | 200 | 0.396 | 0.387 | 0.389 | 1.286 | -0.286 | 0.708 | -0.394 | 2.939 | 160 | 0.002 | -0.0 | 0.004 |
| repaired | cleveland | 303 | 20 | 200 | 0.564 | 0.541 | 0.602 | nan | nan | 1.222 | 0.975 | 13.679 | 120 | 0.06 | 0.036 | 0.085 |
| repaired | cleveland | 303 | 40 | 200 | 0.565 | 0.538 | 0.559 | 5.058 | -4.058 | 1.139 | 0.995 | 4.218 | 156 | 0.021 | 0.014 | 0.028 |
| repaired | cleveland | 303 | 80 | 200 | 0.566 | 0.537 | 0.547 | 1.519 | -0.519 | 1.121 | 0.995 | 4.896 | 182 | 0.01 | 0.007 | 0.012 |
| repaired | cleveland | 303 | 120 | 200 | 0.563 | 0.535 | 0.541 | 1.256 | -0.256 | 1.095 | 0.994 | 4.399 | 190 | 0.006 | 0.005 | 0.007 |
| repaired | hungarian | 293 | 20 | 200 | 0.564 | 0.471 | 0.548 | 5.978 | -4.978 | 1.045 | 0.881 | 11.351 | 164 | 0.077 | 0.046 | 0.108 |
| repaired | hungarian | 293 | 40 | 200 | 0.563 | 0.469 | 0.481 | 1.14 | -0.14 | 0.941 | 0.877 | 3.144 | 191 | 0.012 | 0.006 | 0.017 |
| repaired | hungarian | 293 | 80 | 200 | 0.563 | 0.467 | 0.464 | 0.967 | 0.033 | 0.919 | 0.871 | 1.512 | 200 | -0.003 | -0.005 | -0.001 |
| repaired | hungarian | 293 | 120 | 200 | 0.562 | 0.468 | 0.461 | 0.939 | 0.061 | 0.897 | 0.847 | 1.516 | 200 | -0.006 | -0.008 | -0.004 |
| repaired | switzerland | 123 | 20 | 200 | 0.628 | 0.224 | 0.437 | 2.109 | -1.109 | 1.07 | 1.0 | 3.773 | 140 | 0.212 | 0.18 | 0.245 |
| repaired | switzerland | 123 | 40 | 200 | 0.629 | 0.205 | 0.247 | 1.109 | -0.109 | 1.024 | 1.0 | 1.608 | 195 | 0.042 | 0.026 | 0.057 |
| repaired | switzerland | 123 | 80 | 200 | 0.632 | 0.227 | 0.245 | 1.046 | -0.046 | 1.019 | 1.0 | 1.278 | 200 | 0.018 | 0.013 | 0.022 |
| repaired | va | 199 | 20 | 200 | 0.546 | 0.525 | 0.574 | nan | nan | 1.071 | 0.144 | 8.736 | 124 | 0.05 | 0.018 | 0.081 |
| repaired | va | 199 | 40 | 200 | 0.547 | 0.523 | 0.538 | 2.866 | -1.866 | 0.972 | 0.703 | 5.319 | 149 | 0.015 | 0.011 | 0.02 |
| repaired | va | 199 | 80 | 200 | 0.542 | 0.515 | 0.519 | 1.181 | -0.181 | 0.958 | 0.755 | 7.843 | 188 | 0.004 | 0.002 | 0.006 |
| repaired | va | 199 | 120 | 200 | 0.543 | 0.516 | 0.518 | 1.069 | -0.069 | 0.905 | 0.592 | 2.856 | 188 | 0.002 | 0.0 | 0.003 |

## Cross-fitted shares (5 folds)
| arm | held_out | n_hospital | repeats | L_none | L_int | L_log | share_prevalence_median | share_prevalence_lo | share_prevalence_hi | repeats_with_positive_gain | logistic_minus_intercept_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| as_published | cleveland | 303 | 100 | 0.602 | 0.595 | 0.574 | 0.257 | 0.087 | 0.337 | 100 | -0.021 |
| as_published | hungarian | 293 | 100 | 0.315 | 0.295 | 0.267 | 0.409 | 0.383 | 0.483 | 100 | -0.028 |
| as_published | switzerland | 123 | 100 | 0.469 | 0.227 | 0.231 | 1.015 | 0.974 | 1.078 | 100 | 0.004 |
| as_published | va | 199 | 100 | 0.399 | 0.39 | 0.39 | 0.932 | 0.709 | 2.602 | 98 | 0.0 |
| repaired | cleveland | 303 | 100 | 0.564 | 0.535 | 0.538 | 1.115 | 1.008 | 1.455 | 100 | 0.003 |
| repaired | hungarian | 293 | 100 | 0.563 | 0.467 | 0.458 | 0.915 | 0.892 | 0.967 | 100 | -0.008 |
| repaired | switzerland | 123 | 100 | 0.628 | 0.214 | 0.228 | 1.028 | 1.009 | 1.107 | 100 | 0.014 |
| repaired | va | 199 | 100 | 0.545 | 0.518 | 0.519 | 1.001 | 0.877 | 1.611 | 100 | 0.001 |