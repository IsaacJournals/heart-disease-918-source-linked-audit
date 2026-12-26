"""P13 - corrected resampled t intervals (Nadeau and Bengio 2003; repeated k-fold form of Bouckaert and Frank 2004)
for the contrasts that the full run reported with ordinary paired t intervals over seeds or repeats.
Reads only saved result tables; fits no model.  Usage: python P13_corrected_resampled_t_v1.0.py <repo_root> <out_dir>
variance factor: (1/J + n_test/n_train) instead of 1/J, J = number of test sets, df = J - 1."""
import sys, pathlib, numpy as np, pandas as pd, scipy.stats as st
root, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
def corr(d, ratio, label, family, unit):
    d = np.asarray(d, float); J = len(d); m = d.mean(); sd = d.std(ddof=1)
    se_n = sd / np.sqrt(J); se_c = sd * np.sqrt(1 / J + ratio); t = st.t.ppf(0.975, J - 1)
    return dict(family=family, contrast=label, unit=unit, J=J, ratio_test_train=round(ratio, 4), diff=m, sd=sd,
                naive_lo=m - t * se_n, naive_hi=m + t * se_n, naive_p=2 * st.t.sf(abs(m / se_n), J - 1),
                corr_lo=m - t * se_c, corr_hi=m + t * se_c, corr_p=2 * st.t.sf(abs(m / se_c), J - 1))
rows = []
# 1 nested CV, full run: 10 repeats x 5 folds, fold-level AUC, same folds in every arm
N = pd.read_csv(root / "results/full_run/tables/nested_cv.csv")
ratio_cv = float((N.n / (918 - N.n)).mean())
piv = N.pivot_table(index=["repeat", "fold"], columns=["arm", "model"], values="auc")
assert piv.shape[0] == 50 and piv.notna().all().all()
for model in ("fwc_blend", "ref_lr"):
    for arm in ("repaired", "chol_dropped", "missing_indicator"):
        rows.append(corr(piv[(arm, model)] - piv[("as_published", model)], ratio_cv, f"{arm} - as_published ({model})", "nested_cv_auc_full_run", "fold"))
rows.append(corr(piv[("as_published", "fwc_blend")] - piv[("as_published", "ref_lr")], ratio_cv, "blend - logistic (as_published)", "nested_cv_auc_full_run", "fold"))
# 2 nested CV, exploratory split arms (same outer folds as the full run: StratifiedKFold seed 100 + repeat on the labels)
L = pd.read_csv(root / "results/remedial_labdet/project_outputs/tables/nested_cv_labdet_other.csv")
pl = L.pivot_table(index=["repeat", "fold"], columns=["arm", "model"], values="auc")
assert pl.shape[0] == 50 and (L.sort_values(["repeat", "fold"]).groupby(["repeat", "fold"]).n.first().values == N.sort_values(["repeat", "fold"]).groupby(["repeat", "fold"]).n.first().values).all()
for model in ("fwc_blend", "ref_lr"):
    for arm in ("labdet_only", "other_only"):
        rows.append(corr(pl[(arm, model)] - piv[("as_published", model)], ratio_cv, f"{arm} - as_published ({model})", "nested_cv_auc_split_arms", "fold"))
# 3 random 80/20 splits, 30 seeds: each recipe on its own test rows (full run) and on identical test rows (rerun)
Pr = pd.read_csv(root / "results/full_run/tables/protocol_inflation.csv").pivot_table(index="seed", columns="protocol")
r_own = float((Pr[("n_test", "safe")] / Pr[("n_train", "safe")]).mean())
for met in ("acc", "auc"):
    rows.append(corr(Pr[(met, "global_both")] - Pr[(met, "safe")], r_own, f"base-style - leakage-safe ({met}, own test rows)", "random_split_full_run", "seed"))
S = pd.read_csv(root / "results/remedial_samerows/project_outputs/tables/same_rows_protocol.csv").pivot_table(index="seed", columns="protocol")
r_same = float((S[("n_test", "safe")] / S[("n_train", "global_both")]).mean())      # smaller training set gives the larger, more cautious ratio
for met in ("acc", "auc"):
    for pr_ in ("global_both", "global_iqr", "global_mi"):
        rows.append(corr(S[(met, pr_)] - S[(met, "safe")], r_same, f"{pr_} - safe ({met}, identical test rows)", "random_split_identical_rows", "seed"))
pd.DataFrame(rows).to_csv(out / "corrected_resampled_t.csv", index=False)
print(pd.DataFrame(rows).round(4).to_string())
