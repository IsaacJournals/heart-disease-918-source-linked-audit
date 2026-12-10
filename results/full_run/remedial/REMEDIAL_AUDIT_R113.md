# REMEDIAL_AUDIT (job_113, remedial-r113-v1.1)
Run Tue Nov 17 18:55:29 2026 | local dummy: False | predictions profile: FULL_PAPER_RUN | bootstrap draws: 2000

Analysis-only on saved predictions; nothing trained, no FULL file modified, no gate changed. Outputs in project_outputs/remedial/ of each paper folder.

Items: (1) pooled bootstrap CI of the drop. [items of two other studies in the same job are not part of this release]

## P13 item 1: pooled patient bootstrap CI of the drop (random-split minus LOSO AUC)
Source: saved `loso_preds_FULL_PAPER_RUN_*.parquet` and `nested_oof_FULL_PAPER_RUN_*.parquet`; seed-averaged probabilities as in the pipeline; 2000 patient-bootstrap draws (seed 113); the same patient resample is applied to every arm within a site, so arm-pooled and site-pooled CIs account for the shared patients.

### Pooled over arms and sites
| model | scope | pooled_over | point | ci_lo | ci_hi | boot | excludes_zero |
|---|---|---|---|---|---|---|---|
| fwc_blend | cleveland | all arms | 0.0588 | 0.0362 | 0.0825 | 1999 | True |
| fwc_blend | hungarian | all arms | 0.0274 | 0.017 | 0.0396 | 1999 | True |
| fwc_blend | switzerland | all arms | 0.0405 | 0.0111 | 0.081 | 1999 | True |
| fwc_blend | va | all arms | 0.0174 | -0.0177 | 0.0482 | 1999 | False |
| fwc_blend | Hungarian+VA | arms and sites (equal weight) | 0.0224 | 0.0037 | 0.0387 | 1999 | True |
| fwc_blend | Hungarian+VA | arms and sites (n-weighted) | 0.0234 | 0.0078 | 0.0376 | 1999 | True |
| fwc_blend | all AUC-eligible sites (>=20 negatives) | arms and sites (equal weight) | 0.0346 | 0.0207 | 0.0485 | 1999 | True |
| fwc_blend | all AUC-eligible sites (>=20 negatives) | arms and sites (n-weighted) | 0.0369 | 0.0247 | 0.05 | 1999 | True |
| fwc_blend | Hungarian+VA | arm=as_published, sites | 0.0151 | -0.0091 | 0.0365 | 1999 | False |
| fwc_blend | Hungarian+VA | arm=chol_dropped, sites | 0.0193 | -0.0067 | 0.0429 | 1999 | False |
| fwc_blend | Hungarian+VA | arm=missing_indicator, sites | 0.0271 | 0.0028 | 0.0481 | 1999 | True |
| fwc_blend | Hungarian+VA | arm=repaired, sites | 0.0283 | 0.0078 | 0.0491 | 1999 | True |
| ref_lr | cleveland | all arms | 0.0255 | 0.0144 | 0.0372 | 1999 | True |
| ref_lr | hungarian | all arms | 0.008 | 0.0027 | 0.0144 | 1999 | True |
| ref_lr | switzerland | all arms | 0.0473 | 0.0103 | 0.0951 | 1999 | True |
| ref_lr | va | all arms | 0.0044 | -0.0065 | 0.0158 | 1999 | False |
| ref_lr | Hungarian+VA | arms and sites (equal weight) | 0.0062 | 0.0001 | 0.0127 | 1999 | True |
| ref_lr | Hungarian+VA | arms and sites (n-weighted) | 0.0065 | 0.0012 | 0.0123 | 1999 | True |
| ref_lr | all AUC-eligible sites (>=20 negatives) | arms and sites (equal weight) | 0.0126 | 0.0071 | 0.0186 | 1999 | True |
| ref_lr | all AUC-eligible sites (>=20 negatives) | arms and sites (n-weighted) | 0.0138 | 0.0083 | 0.0195 | 1999 | True |
| ref_lr | Hungarian+VA | arm=as_published, sites | 0.0069 | -0.001 | 0.0155 | 1999 | False |
| ref_lr | Hungarian+VA | arm=chol_dropped, sites | 0.0073 | -0.0004 | 0.0158 | 1999 | False |
| ref_lr | Hungarian+VA | arm=missing_indicator, sites | 0.011 | 0.0003 | 0.0222 | 1999 | True |
| ref_lr | Hungarian+VA | arm=repaired, sites | -0.0005 | -0.0091 | 0.008 | 1999 | False |

### Per arm and site (recomputed, compare with saved site_gap.csv)
| model | arm | site | n | drop | ci_lo | ci_hi | excludes_zero |
|---|---|---|---|---|---|---|---|
| fwc_blend | as_published | cleveland | 303 | 0.0561 | 0.03 | 0.0846 | True |
| fwc_blend | as_published | hungarian | 293 | 0.0173 | 0.0078 | 0.0285 | True |
| fwc_blend | as_published | switzerland | 123 | 0.0315 | -0.0381 | 0.0915 | False |
| fwc_blend | as_published | va | 199 | 0.013 | -0.0355 | 0.0541 | False |
| fwc_blend | chol_dropped | cleveland | 303 | 0.0624 | 0.0353 | 0.0916 | True |
| fwc_blend | chol_dropped | hungarian | 293 | 0.0241 | 0.0119 | 0.0384 | True |
| fwc_blend | chol_dropped | switzerland | 123 | 0.0902 | 0.0099 | 0.2034 | True |
| fwc_blend | chol_dropped | va | 199 | 0.0144 | -0.0358 | 0.0595 | False |
| fwc_blend | missing_indicator | cleveland | 303 | 0.0676 | 0.0386 | 0.0994 | True |
| fwc_blend | missing_indicator | hungarian | 293 | 0.0242 | 0.0116 | 0.0387 | True |
| fwc_blend | missing_indicator | switzerland | 123 | 0.0304 | -0.0345 | 0.1054 | False |
| fwc_blend | missing_indicator | va | 199 | 0.0299 | -0.0166 | 0.0691 | False |
| fwc_blend | repaired | cleveland | 303 | 0.0491 | 0.0237 | 0.0756 | True |
| fwc_blend | repaired | hungarian | 293 | 0.0442 | 0.0173 | 0.0701 | True |
| fwc_blend | repaired | switzerland | 123 | 0.0098 | -0.0526 | 0.0778 | False |
| fwc_blend | repaired | va | 199 | 0.0123 | -0.0199 | 0.0441 | False |
| ref_lr | as_published | cleveland | 303 | 0.0275 | 0.0152 | 0.0412 | True |
| ref_lr | as_published | hungarian | 293 | 0.0088 | 0.0029 | 0.0162 | True |
| ref_lr | as_published | switzerland | 123 | 0.0674 | 0.0165 | 0.1346 | True |
| ref_lr | as_published | va | 199 | 0.005 | -0.0091 | 0.0204 | False |
| ref_lr | chol_dropped | cleveland | 303 | 0.0258 | 0.0139 | 0.0395 | True |
| ref_lr | chol_dropped | hungarian | 293 | 0.0094 | 0.0037 | 0.0163 | True |
| ref_lr | chol_dropped | switzerland | 123 | 0.0674 | 0.0141 | 0.137 | True |
| ref_lr | chol_dropped | va | 199 | 0.0052 | -0.0092 | 0.0204 | False |
| ref_lr | missing_indicator | cleveland | 303 | 0.0278 | 0.0137 | 0.0432 | True |
| ref_lr | missing_indicator | hungarian | 293 | 0.0088 | 0.0032 | 0.0157 | True |
| ref_lr | missing_indicator | switzerland | 123 | 0.0293 | 0.0034 | 0.064 | True |
| ref_lr | missing_indicator | va | 199 | 0.0132 | -0.0074 | 0.0346 | False |
| ref_lr | repaired | cleveland | 303 | 0.0208 | 0.0073 | 0.035 | True |
| ref_lr | repaired | hungarian | 293 | 0.005 | -0.0033 | 0.0132 | False |
| ref_lr | repaired | switzerland | 123 | 0.025 | -0.0089 | 0.0739 | False |
| ref_lr | repaired | va | 199 | -0.006 | -0.022 | 0.01 | False |
