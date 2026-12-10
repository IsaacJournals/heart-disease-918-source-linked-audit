# P13 SAME_ROWS audit (exploratory, post-look; disclosed in GATE_CHANGELOG_P13_postlook_20nov.md)
mode FULL_PAPER_RUN, model version p13-v1.1, 30 seeds, identical test rows for all protocols within a seed. Runtime 1095 s.
Reproducibility (global_both vs saved protocol_inflation.csv, max abs difference over acc and auc): 1.1102230246251565e-16 -> PASS

## Means by protocol
| protocol | acc | auc | n_test | n_train |
|---|---|---|---|---|
| global_both | 0.8561 | 0.9266 | 154.0 | 683.0 |
| global_iqr | 0.8654 | 0.9256 | 154.0 | 683.0 |
| global_mi | 0.8565 | 0.9285 | 154.0 | 764.0 |
| safe | 0.8543 | 0.924 | 154.0 | 764.0 |

## Paired contrasts (arm minus reference; t interval over seeds)
| metric | contrast | diff | sd | ci_lo | ci_hi | n | p | seedwise_corr | inside_pm0p02 |
|---|---|---|---|---|---|---|---|---|---|
| acc | global_both minus safe (acc, identical test rows) | 0.0017 | 0.0178 | -0.0049 | 0.0084 | 30 | 0.5982 | 0.8075 | True |
| acc | global_iqr minus safe (acc, identical test rows) | 0.011 | 0.018 | 0.0043 | 0.0178 | 30 | 0.0022 | 0.7984 | True |
| acc | global_mi minus safe (acc, identical test rows) | 0.0022 | 0.0173 | -0.0043 | 0.0086 | 30 | 0.4995 | 0.8177 | True |
| auc | global_both minus safe (auc, identical test rows) | 0.0026 | 0.012 | -0.0019 | 0.0071 | 30 | 0.2479 | 0.8235 | True |
| auc | global_iqr minus safe (auc, identical test rows) | 0.0016 | 0.0113 | -0.0026 | 0.0059 | 30 | 0.4324 | 0.8457 | True |
| auc | global_mi minus safe (auc, identical test rows) | 0.0045 | 0.0129 | -0.0003 | 0.0093 | 30 | 0.0666 | 0.8024 | True |