"""P13 - corrected resampled t intervals for four further contrasts that the manuscript reports with ordinary t intervals
(added 26 December 2026 after an outside check asked that every uncorrected interval be paired with a corrected one; exploratory).
Same method and code as P13_corrected_resampled_t_v1.0.py: variance factor (1/J + n_test/n_train), J test sets, df = J - 1.
Reads only saved result tables; fits no model.  Usage: python P13_corrected_resampled_t_extra_v1.0.py <repo_root> <out_dir>"""
import sys, pathlib, numpy as np, pandas as pd, scipy.stats as st
root, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
def corr(d, ratio, label, family, unit):
    d = np.asarray(d, float); J = len(d); m = d.mean(); sd = d.std(ddof=1)
    se_n = sd / np.sqrt(J); se_c = sd * np.sqrt(1 / J + ratio); t = st.t.ppf(0.975, J - 1)
    return dict(family=family, contrast=label, unit=unit, J=J, ratio_test_train=round(ratio, 4), diff=m, sd=sd,
                naive_lo=m - t * se_n, naive_hi=m + t * se_n, naive_p=2 * st.t.sf(abs(m / se_n), J - 1),
                corr_lo=m - t * se_c, corr_hi=m + t * se_c, corr_p=2 * st.t.sf(abs(m / se_c), J - 1))
rows = []
N = pd.read_csv(root / "results/full_run/tables/nested_cv.csv"); ratio_cv = float((N.n / (918 - N.n)).mean())
piv = N.pivot_table(index=["repeat", "fold"], columns=["arm", "model"], values="auc")
F = pd.read_csv(root / "results/addon_26dec/nested_cv_fills_zeros.csv"); pf = F.pivot_table(index=["repeat", "fold"], columns=["arm", "model"], values="auc")
L = pd.read_csv(root / "results/remedial_labdet/project_outputs/tables/nested_cv_labdet_other.csv"); pl = L.pivot_table(index=["repeat", "fold"], columns=["arm", "model"], values="auc")
assert piv.shape[0] == pf.shape[0] == pl.shape[0] == 50 and piv.notna().all().all() and pf.notna().all().all() and pl.notna().all().all()
for T in (F, L):   # same outer folds as the full run
    assert (T.sort_values(["repeat", "fold"]).groupby(["repeat", "fold"]).n.first().values == N.sort_values(["repeat", "fold"]).groupby(["repeat", "fold"]).n.first().values).all()
for model in ("fwc_blend", "ref_lr"):
    rows.append(corr(piv[("repaired", model)] - pf[("fills_only", model)], ratio_cv, f"repaired - fills_only ({model})", "nested_cv_auc_between_split_arms", "fold"))
    rows.append(corr(pl[("labdet_only", model)] - pf[("fills_only", model)], ratio_cv, f"labdet_only - fills_only ({model})", "nested_cv_auc_between_split_arms", "fold"))
Pr = pd.read_csv(root / "results/full_run/tables/protocol_inflation.csv").pivot_table(index="seed", columns="protocol")
r_own = float((Pr[("n_test", "safe")] / Pr[("n_train", "safe")]).mean())
rows.append(corr(Pr[("acc", "safe_on_filtered_test")] - Pr[("acc", "safe")], r_own, "safe_on_filtered_test - safe (acc, leakage-safe model)", "random_split_full_run", "seed"))
R = pd.DataFrame(rows); R.to_csv(out / "corrected_resampled_t_extra.csv", index=False); print(R.round(4).to_string())
# repeat-level ordinary t intervals, as printed in the manuscript, for comparison
for model in ("fwc_blend", "ref_lr"):
    for lab, d in ((f"repaired - fills_only ({model})", piv[("repaired", model)] - pf[("fills_only", model)]), (f"labdet_only - fills_only ({model})", pl[("labdet_only", model)] - pf[("fills_only", model)])):
        r = d.groupby(level="repeat").mean(); t = st.t.ppf(0.975, len(r) - 1); se = r.std(ddof=1) / np.sqrt(len(r)); print(lab, "repeat-level t:", round(r.mean(), 4), round(r.mean() - t * se, 4), round(r.mean() + t * se, 4))
