# P13 ADD-ON 2 audit: fitted blend weights, chosen cuts and per-row predictions of the leakage-safe random split (exploratory; added after the results were seen; disclosed)
mode FULL_PAPER_RUN, model version p13-v1.1, scikit-learn 1.6.1, runtime 519 s. Same seeds, split, recipe, learners and code as protocol 'safe' of the FULL run.

Weights and cut are chosen on the validation split inside the training rows; the test rows are used only for scoring.

## Reproducibility check
| check | status | tolerance | max_abs_diff | seeds_compared | same_n | all_values_finite | same_seed_set |
|---|---|---|---|---|---|---|---|
| 30 seeds of protocol 'safe' refitted vs saved protocol_inflation.csv (acc at cut, auc, brier, logloss, n_train, n_test) | PASS | 1e-09 | 0.0 | 30 | True | True | True |

## Fitted blend weights over the seeds (each row of weights sums to 1)
| learner | mean | sd | median | min | max | seeds_weight_above_0p10 | seeds_largest_weight |
|---|---|---|---|---|---|---|---|
| LR | 0.044 | 0.06 | 0.0284 | 0.0 | 0.2963 | 3 | 1 |
| SVM_RBF | 0.0512 | 0.0767 | 0.0241 | 0.0 | 0.397 | 3 | 2 |
| SVM_LIN | 0.0534 | 0.0608 | 0.0323 | 0.0 | 0.2367 | 6 | 1 |
| KNN | 0.0891 | 0.1094 | 0.0549 | 0.0 | 0.4363 | 8 | 3 |
| DT | 0.1143 | 0.1261 | 0.0635 | 0.0 | 0.5387 | 11 | 2 |
| RF | 0.1187 | 0.1909 | 0.0638 | 0.0 | 1.0 | 11 | 3 |
| ET | 0.1024 | 0.1278 | 0.0499 | 0.0 | 0.5258 | 9 | 5 |
| GB | 0.1609 | 0.2539 | 0.0599 | 0.0 | 1.0 | 12 | 6 |
| ADA | 0.0752 | 0.0644 | 0.0593 | 0.0 | 0.2595 | 10 | 1 |
| GNB | 0.114 | 0.0884 | 0.1038 | 0.0 | 0.2521 | 15 | 3 |
| MLP | 0.0768 | 0.1145 | 0.0255 | 0.0 | 0.4331 | 7 | 3 |

## Kind of the chosen weight vector
| chosen_kind | seeds |
|---|---|
| Dirichlet draw | 27 |
| single learner | 3 |

## Chosen cut, validation accuracy and counts over the seeds
| quantity | mean | sd | t_lo | t_hi | n_seeds | median | min | max |
|---|---|---|---|---|---|---|---|---|
| cut | 0.4773 | 0.0444 | 0.4608 | 0.4939 | 30 | 0.49 | 0.31 | 0.54 |
| val_acc_at_0p5 | 0.8745 | 0.0209 | 0.8667 | 0.8823 | 30 | 0.8755 | 0.8394 | 0.927 |
| val_acc_at_cut | 0.876 | 0.0208 | 0.8682 | 0.8838 | 30 | 0.8768 | 0.8394 | 0.927 |
| n_learners_above_0p05 | 5.2 | 1.827 | 4.5178 | 5.8822 | 30 | 5.0 | 1.0 | 8.0 |
| n_train_after_filter | 682.9667 | 3.9259 | 681.5007 | 684.4326 | 30 | 683.0 | 675.0 | 689.0 |
| n_val | 137.6333 | 0.8503 | 137.3158 | 137.9508 | 30 | 138.0 | 136.0 | 139.0 |

Chosen cut, number of seeds per value:
| cut | seeds |
|---|---|
| 0.31 | 1.0 |
| 0.36 | 1.0 |
| 0.42 | 1.0 |
| 0.46 | 4.0 |
| 0.48 | 4.0 |
| 0.49 | 8.0 |
| 0.5 | 9.0 |
| 0.51 | 1.0 |
| 0.54 | 1.0 |

## Test metrics over the seeds (ordinary t interval and corrected resampled t interval, variance factor 1/J + n_test/n_train)
| metric | J | ratio_test_train | mean | sd | naive_lo | naive_hi | corr_lo | corr_hi |
|---|---|---|---|---|---|---|---|---|
| test_acc_at_0p5 | 30 | 0.224 | 0.854 | 0.0233 | 0.8453 | 0.8627 | 0.8298 | 0.8781 |
| test_acc_at_cut | 30 | 0.224 | 0.8534 | 0.025 | 0.844 | 0.8627 | 0.8274 | 0.8793 |
| auc | 30 | 0.224 | 0.9181 | 0.0215 | 0.9101 | 0.9261 | 0.8958 | 0.9405 |
| brier | 30 | 0.224 | 0.1103 | 0.0153 | 0.1046 | 0.116 | 0.0944 | 0.1262 |
| logloss | 30 | 0.224 | 0.3637 | 0.0424 | 0.3479 | 0.3796 | 0.3198 | 0.4077 |

## Blend minus logistic reference at a cut of 0.5 (logistic values from the add-on run of 26 December)
| contrast | J | ratio_test_train | mean | sd | naive_lo | naive_hi | corr_lo | corr_hi |
|---|---|---|---|---|---|---|---|---|
| blend minus logistic, accuracy at cut 0.5, same test rows per seed | 30 | 0.224 | -0.0012 | 0.0225 | -0.0096 | 0.0072 | -0.0245 | 0.0221 |

## Files
blend_weights_by_seed.csv (one row per seed), blend_random_split_predictions.csv (one row per seed and test row; `row` is the 0-based position in the 918-row Kaggle file).