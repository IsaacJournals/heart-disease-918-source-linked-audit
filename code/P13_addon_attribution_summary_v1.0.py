#!/usr/bin/env python3
"""Per-hospital stability and pair-level reading of the permutation attribution on the blend (add-on of 26 December 2026).

Reads results/addon_26dec/tables/blend_attribution_stability.csv and blend_attribution.csv; fits no model.
Writes, in results/addon_26dec/tables/:
  blend_attribution_per_hospital.csv   within-hospital median and 5th percentile of Spearman rho, per variant, arm and hospital
  blend_attribution_pairs.csv          between-hospital median rho per pair, with flags against 0.7, the pooled floor,
                                       both hospitals' own 5th percentiles and both hospitals' own medians
  blend_attribution_pooled_model.csv   mean permutation importance of the pooled model (all rows; in sample), per arm
  surrogate_shap_pairs.csv             the same pair-level flags for the TreeSHAP surrogate of the full run
                                       (from results/full_run/tables/shap_stability.csv), for the comparison in Table 8
"""
import os
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, "results", "addon_26dec", "tables")
S = pd.read_csv(os.path.join(T, "blend_attribution_stability.csv"))
W = S[S.kind == "within"].copy(); W["site"] = W.pair.str.split("|").str[0]
per = W.groupby(["variant", "arm", "site"]).rho.agg(within_median="median", within_p05=lambda x: np.percentile(x, 5), n_pairs="size").reset_index()
pooled = W.groupby(["variant", "arm"]).rho.apply(lambda x: np.percentile(x, 5)).rename("pooled_p05").reset_index()
per.to_csv(os.path.join(T, "blend_attribution_per_hospital.csv"), index=False)
B = S[S.kind == "between"].groupby(["variant", "arm", "pair"]).rho.agg(between_median="median", n_draws="size").reset_index()
B = B.merge(pooled, on=["variant", "arm"])
k = per.set_index(["variant", "arm", "site"])
rows = []
for r in B.itertuples():
    a, b = r.pair.split("|")
    ka, kb = k.loc[(r.variant, r.arm, a)], k.loc[(r.variant, r.arm, b)]
    rows.append(dict(below_0p7=r.between_median < 0.7, below_pooled_p05=r.between_median < r.pooled_p05,
                     below_both_own_p05=r.between_median < min(ka.within_p05, kb.within_p05),
                     below_both_own_median=r.between_median < min(ka.within_median, kb.within_median)))
B = pd.concat([B, pd.DataFrame(rows)], axis=1)
B.to_csv(os.path.join(T, "blend_attribution_pairs.csv"), index=False)
A = pd.read_csv(os.path.join(T, "blend_attribution.csv"))
P = A[(A.kind == "pooled_model") & A.status.str.startswith("ok")]
feats = ["Age", "RestingBP", "Cholesterol", "MaxHR", "Oldpeak", "Sex", "ChestPainType", "FastingBS", "RestingECG", "ExerciseAngina", "ST_Slope"]
pm = P.groupby(["variant", "arm", "kind", "site"])[feats].mean().reset_index()
pm.to_csv(os.path.join(T, "blend_attribution_pooled_model.csv"), index=False)
F = pd.read_csv(os.path.join(ROOT, "results", "full_run", "tables", "shap_stability.csv"))
FW = F[F.kind == "within"].copy(); FW["site"] = FW.pair.str.split("|").str[0]
fper = FW.groupby(["arm", "site"]).rho.agg(within_median="median", within_p05=lambda x: np.percentile(x, 5))
fpool = FW.groupby("arm").rho.apply(lambda x: np.percentile(x, 5))
FB = F[F.kind == "between"].groupby(["arm", "pair"]).rho.median().rename("between_median").reset_index()
frows = []
for r in FB.itertuples():
    a, b = r.pair.split("|")
    frows.append(dict(pooled_p05=fpool[r.arm], own_p05_a=fper.loc[(r.arm, a), "within_p05"], own_p05_b=fper.loc[(r.arm, b), "within_p05"],
                      below_0p7=r.between_median < 0.7, below_pooled_p05=r.between_median < fpool[r.arm],
                      below_both_own_p05=r.between_median < min(fper.loc[(r.arm, a), "within_p05"], fper.loc[(r.arm, b), "within_p05"]),
                      below_both_own_median=r.between_median < min(fper.loc[(r.arm, a), "within_median"], fper.loc[(r.arm, b), "within_median"])))
FB = pd.concat([FB, pd.DataFrame(frows)], axis=1)
FB.to_csv(os.path.join(T, "surrogate_shap_pairs.csv"), index=False)
pd.set_option("display.width", 250)
print(FB.round(4).to_string(index=False))
print(per.round(4).to_string(index=False)); print(pooled.round(4).to_string(index=False)); print(B.round(4).to_string(index=False))
print(B.groupby(["variant", "arm"])[["below_0p7", "below_pooled_p05", "below_both_own_p05", "below_both_own_median"]].sum())
print(P[["variant","arm","kind","site","rep","status"]].to_string(index=False)); print(pm.round(4).T.to_string())
