# P13_same_rows_recipes_v1.0.py  (NEW versioned file; no existing file is modified)  (remedial job, CPU, analysis only; exploratory, post-look; logged in GATE_CHANGELOG_P13_postlook_20nov.md)
# Purpose (Limitation 2 of manuscript v1.3, audit round 1 item 'paired comparison on different test rows'): in the FULL protocol block the base-style recipe removes IQR outliers from the whole table BEFORE the split
#   (test n 154) and the leakage-safe recipe does not (test n 168), so the paired difference mixes a recipe effect with a test-population effect (seed-wise accuracy correlation 0.02).
#   Here, for each of the same 30 seeds, the TEST ROWS of the base-style split are fixed (te_b) and every recipe is trained on the other rows and scored on exactly te_b:
#      global_both  = base-style recipe (IQR removal on the whole table, MI on all kept rows incl. test rows): training = kept rows not in te_b. This is the saved FULL split, so it must REPRODUCE saved protocol_inflation.csv (acc and auc) to 1e-9.
#      safe         = leakage-safe recipe: training = ALL rows not in te_b (train-only IQR filter and MI inside fwc_fit_predict)
#      global_iqr   = IQR removal before the split only (MI inside the training rows)
#      global_mi    = MI on all kept rows only (training = all rows not in te_b, train-only IQR)
#   Contrasts are arm minus reference (global_both minus safe) over seeds, t interval; equivalence to +/-0.02 is reported descriptively (no gate; H4 gate verdict unchanged).
# Reads only: P13_pipeline.py (executed up to block B4) and the saved FULL table protocol_inflation.csv. Writes ONLY to MI10_P13/remedial_samerows/ .
import os, re, sys, time, json
from pathlib import Path
T0 = time.time()
os.environ["RUNNER_JOB_MODE"] = os.environ.get("P13_MODE", "")   # the runner exports its own job mode, which is not a pipeline profile (R26)
os.environ["P13_MODE"] = "FULL_PAPER_RUN"   # forced, never inherited
LOCAL = os.environ.get("P13_LOCAL_DUMMY") == "1"
if not LOCAL and os.path.exists("/content"): os.environ.setdefault("P13_IN_COLAB", "1")
HERE = Path(globals().get("__file__", "/content/drive/MyDrive/MI10_P13/P13_same_rows_recipes_v1.0.py")).resolve().parent
src_path = HERE / "P13_pipeline.py"
if not src_path.exists(): src_path = Path("/content/drive/MyDrive/MI10_P13/P13_pipeline.py")
src = src_path.read_text(encoding="utf-8")
cut = src.index("# ## B5 · Leakage-safe nested CV"); cut = src.rfind("# %% [markdown]", 0, cut); pre = src[:cut]
assert "ROOT = Path(P13_FOLDER)" in pre and 'ROOT = Path("./MI10_P13_local")' in pre
pre = pre.replace("ROOT = Path(P13_FOLDER)", "ROOT = Path(P13_FOLDER) / 'remedial_samerows'").replace('ROOT = Path("./MI10_P13_local")', 'ROOT = Path("./MI10_P13_local") / "remedial_samerows"')
G = {"__name__": "p13_prefix", "__file__": str(src_path)}
exec(compile(pre, str(src_path), "exec"), G)
g = G.get
np, pd, st = g("np"), g("pd"), g("st")
MODE, MODEL_VERSION, P, SUB, ROOT, D, REP, y_all = (g(k) for k in ("MODE", "MODEL_VERSION", "P", "SUB", "ROOT", "D", "REP", "y_all"))
arm_frame, fwc_fit_predict, metrics, iqr_keep, Featurizer, HOLDOUT = g("arm_frame"), g("fwc_fit_predict"), g("metrics"), g("iqr_keep"), g("Featurizer"), g("HOLDOUT")
StratifiedShuffleSplit = g("StratifiedShuffleSplit")
OUTD = SUB["tables"]; FULL_ROOT = ROOT.parent; SAVED_T = FULL_ROOT / "project_outputs" / "tables"
def say(m): print(f"[{time.time()-T0:7.0f}s] {m}", flush=True)
dA = arm_frame(D, REP, "as_published"); keep_all = iqr_keep(dA)
fz_all = Featurizer(seed=0); fz_all.fit_transform(dA[keep_all], y_all[keep_all]); mi_global = list(np.array(fz_all.names)[fz_all.keep])
rows = []
for s in P["proto_seeds"]:
    idx = np.where(keep_all)[0]
    tr_b, te_b = next(StratifiedShuffleSplit(1, test_size=HOLDOUT, random_state=s).split(idx, y_all[idx])); tr_b, te = idx[tr_b], idx[te_b]    # same call as run_protocol(global_both)
    in_te = np.zeros(len(dA), bool); in_te[te] = True
    tr_all = np.where(~in_te)[0]                                    # every row not in the base-style test set (includes rows the IQR filter would remove)
    assert set(tr_b) == set(idx[~np.isin(idx, te)]) and len(set(tr_all) & set(te)) == 0
    spec = {"global_both": (tr_b, "none", mi_global), "global_iqr": (tr_b, "none", None), "safe": (tr_all, "train", None), "global_mi": (tr_all, "train", mi_global)}
    for proto, (tr, iq, mi) in spec.items():
        p, thr, _ = fwc_fit_predict(dA.iloc[tr], y_all[tr], dA.iloc[te], s, P["learners"], iqr=iq, mi_cols=mi)
        rows.append(dict(seed=s, protocol=proto, n_train=len(tr), n_test=len(te), **metrics(y_all[te], p, thr)))
    say(f"seed {s} done (n_test {len(te)})")
R = pd.DataFrame(rows); R.to_csv(OUTD / "same_rows_protocol.csv", index=False)
# reproducibility: global_both here == saved FULL protocol_inflation (global_both), same seeds, same rows
sv = pd.read_csv(SAVED_T / "protocol_inflation.csv") if (SAVED_T / "protocol_inflation.csv").exists() else None
repro = None
if sv is not None:
    a = R[R.protocol == "global_both"].set_index("seed"); b = sv[sv.protocol == "global_both"].set_index("seed")
    j = a.index.intersection(b.index); repro = float(max((a.loc[j, "acc"] - b.loc[j, "acc"]).abs().max(), (a.loc[j, "auc"] - b.loc[j, "auc"]).abs().max()))
say(f"reproducibility: global_both vs saved protocol_inflation.csv, max abs difference (acc, auc) = {repro}")
def paired(a, b, label):
    j = a.index.intersection(b.index); d = (a.loc[j] - b.loc[j]).values; m = d.mean(); sd = d.std(ddof=1)
    h = st.t.ppf(0.975, len(d) - 1) * sd / np.sqrt(len(d))
    return dict(contrast=label, diff=m, sd=sd, ci_lo=m - h, ci_hi=m + h, n=len(d), p=st.ttest_1samp(d, 0).pvalue if sd > 0 else np.nan,
                seedwise_corr=float(np.corrcoef(a.loc[j].values, b.loc[j].values)[0, 1]), inside_pm0p02=bool(m - h > -0.02 and m + h < 0.02))
pa = R.set_index(["protocol", "seed"])
T = []
for met in ("acc", "auc"):
    for c in ("global_both", "global_iqr", "global_mi"):
        T.append(dict(metric=met, **paired(pa.loc[c, met], pa.loc["safe", met], f"{c} minus safe ({met}, identical test rows)")))
T = pd.DataFrame(T); T.to_csv(OUTD / "same_rows_tests.csv", index=False)
means = R.groupby("protocol")[["acc", "auc", "n_test", "n_train"]].mean().reset_index(); means.to_csv(OUTD / "same_rows_means.csv", index=False)
def md(df, nd=4):
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f": d[c] = d[c].round(nd)
    h = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
    return h + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in d.values.tolist())
ok = repro is not None and repro < 1e-6
txt = ["# P13 SAME_ROWS audit (exploratory, post-look; disclosed in GATE_CHANGELOG_P13_postlook_20nov.md)",
       f"mode {MODE}, model version {MODEL_VERSION}, {len(P['proto_seeds'])} seeds, identical test rows for all protocols within a seed. Runtime {time.time()-T0:.0f} s.",
       f"Reproducibility (global_both vs saved protocol_inflation.csv, max abs difference over acc and auc): {repro} -> " + ("PASS" if ok else "FAIL or table not found: do not use"),
       "", "## Means by protocol", md(means), "", "## Paired contrasts (arm minus reference; t interval over seeds)", md(T)]
(OUTD.parent / "REMEDIAL_SAMEROWS_AUDIT.md").write_text("\n".join(txt), encoding="utf-8")
expected = [OUTD / n for n in ("same_rows_protocol.csv", "same_rows_tests.csv", "same_rows_means.csv")] + [OUTD.parent / "REMEDIAL_SAMEROWS_AUDIT.md"]
miss = [str(p) for p in expected if not p.exists()]
print("missing outputs:", "none" if not miss else miss)
