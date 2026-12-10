# P13_fills_repaired_only.py  (remedial job, CPU, analysis only; exploratory, post-look; logged in GATE_CHANGELOG as disclosed)
# Purpose (pre-submission audit items 9 and 10, 19 Nov 2026):
#  (A) split the 'repaired' arm of the FULL run into its two components, with the SAME seeds, folds, learners and code as the FULL nested CV:
#        fills_only  = cells present in the Kaggle row but absent from the linked source row (659 cells) set to missing; zero cholesterol and zero blood pressure left under the base zero rule
#        zeros_only  = zero cholesterol and zero resting blood pressure set to missing; source-absent filled cells left as published
#      Outputs: nested-CV AUC and accuracy per fold (blend and logistic reference), paired contrasts against the saved as_published and repaired arms (10 repeats).
#      Reproducibility check: repeat 0 of the saved 'repaired' arm is recomputed and compared with the saved nested_cv.csv (must agree to 1e-9).
#  (B) SHAP surrogate fidelity: agreement between the gradient-boosting surrogate (11 raw predictors) and the saved blend out-of-fold / LOSO probabilities, as_published and repaired arms.
# Reads only: the FULL pipeline source (P13_pipeline.py, executed up to block B4) and saved FULL predictions/tables. Writes ONLY to MI10_P13/remedial_fills/ . No FULL file is modified.
import os, re, sys, time, json
from pathlib import Path
T0 = time.time()
os.environ["RUNNER_JOB_MODE"] = os.environ.get("P13_MODE", "")   # the runner exports its own job mode (REMEDIAL_FILLS), which is not a pipeline profile
os.environ["P13_MODE"] = "FULL_PAPER_RUN"   # pipeline profile used for the saved-file names and settings; forced, never inherited
LOCAL = os.environ.get("P13_LOCAL_DUMMY") == "1"
if not LOCAL and os.path.exists("/content"): os.environ.setdefault("P13_IN_COLAB", "1")   # the pipeline prefix reads Drive paths when this is set
HERE = Path(globals().get("__file__", "/content/drive/MyDrive/MI10_P13/P13_fills_repaired_only.py")).resolve().parent
src_path = HERE / "P13_pipeline.py"
if not src_path.exists(): src_path = Path("/content/drive/MyDrive/MI10_P13/P13_pipeline.py")
src = src_path.read_text(encoding="utf-8")
cut = src.index("# ## B5 · Leakage-safe nested CV")
cut = src.rfind("# %% [markdown]", 0, cut)
pre = src[:cut]
# redirect outputs so that no FULL file is touched
assert "ROOT = Path(P13_FOLDER)" in pre and 'ROOT = Path("./MI10_P13_local")' in pre
pre = pre.replace("ROOT = Path(P13_FOLDER)", "ROOT = Path(P13_FOLDER) / 'remedial_fills'").replace('ROOT = Path("./MI10_P13_local")', 'ROOT = Path("./MI10_P13_local") / "remedial_fills"')
G = {"__name__": "p13_prefix", "__file__": str(src_path)}
exec(compile(pre, str(src_path), "exec"), G)
g = G.get
np, pd, st = g("np"), g("pd"), g("st")
MODE, MODEL_VERSION, P, SUB, ROOT, D, REP, y_all, site_all, SITES = (g(k) for k in ("MODE", "MODEL_VERSION", "P", "SUB", "ROOT", "D", "REP", "y_all", "site_all", "SITES"))
FEAT, FIELDS, arm_frame0, fwc_fit_predict, ref_lr, metrics = g("FEAT"), g("FIELDS"), g("arm_frame"), g("fwc_fit_predict"), g("ref_lr"), g("metrics")
Featurizer = g("Featurizer"); StratifiedKFold = g("StratifiedKFold"); GradientBoostingClassifier = g("GradientBoostingClassifier"); multipletests = g("multipletests")
from sklearn.metrics import roc_auc_score
OUTD = SUB["tables"]; FULL_ROOT = ROOT.parent   # MI10_P13 (or the local dummy root)
SAVED_T = FULL_ROOT / "project_outputs" / "tables"; SAVED_P = FULL_ROOT / "project_outputs" / "predictions"
if LOCAL: SAVED_T, SAVED_P = FULL_ROOT / "project_outputs" / "tables", FULL_ROOT / "project_outputs" / "predictions"
def say(m): print(f"[{time.time()-T0:7.0f}s] {m}", flush=True)

def arm_frame(df, rep, arm):
    if arm == "fills_only":
        d = df[FEAT].copy()
        for j, f in enumerate(FIELDS[:-1]):
            if f in d: d.loc[rep[:, j], f] = np.nan
        return d
    if arm == "zeros_only":
        d = df[FEAT].copy(); d.loc[d.Cholesterol == 0, "Cholesterol"] = np.nan; d.loc[d.RestingBP == 0, "RestingBP"] = np.nan
        return d
    return arm_frame0(df, rep, arm)

def nested(arms, repeats):
    rows = []
    for arm in arms:
        dA = arm_frame(D, REP, arm)
        for r in repeats:
            for f, (tr, te) in enumerate(StratifiedKFold(P["outer"], shuffle=True, random_state=100 + r).split(dA, y_all)):
                for model, fn in (("fwc_blend", lambda: fwc_fit_predict(dA.iloc[tr], y_all[tr], dA.iloc[te], 1000 * r + f, P["learners"])),
                                  ("ref_lr", lambda: ref_lr(dA.iloc[tr], y_all[tr], dA.iloc[te], r))):
                    p, thr, _ = fn(); rows.append(dict(arm=arm, model=model, repeat=r, fold=f, **metrics(y_all[te], p, thr)))
            say(f"nested {arm} repeat {r} done")
    return pd.DataFrame(rows)

def paired(a, b, label):
    j = a.index.intersection(b.index); d = (a.loc[j] - b.loc[j]).values; m = d.mean(); sd = d.std(ddof=1) if len(d) > 1 else np.nan
    h = st.t.ppf(0.975, len(d) - 1) * sd / np.sqrt(len(d)) if len(d) > 1 else np.nan
    return dict(contrast=label, diff=m, sd=sd, ci_lo=m - h, ci_hi=m + h, n=len(d), p=st.ttest_1samp(d, 0).pvalue if len(d) > 1 and sd > 0 else np.nan)

# ---- (A) arms
saved = pd.read_csv(SAVED_T / "nested_cv.csv")
nrep = P["repeats"]
new = nested(["fills_only", "zeros_only"], range(nrep))
chk = nested(["repaired"], [0])
s0 = saved[(saved.arm == "repaired") & (saved.repeat == 0)].set_index(["model", "fold"]).auc
c0 = chk.set_index(["model", "fold"]).auc
repro = float((s0 - c0.loc[s0.index]).abs().max())
say(f"reproducibility check, repaired repeat 0: max |saved AUC - recomputed AUC| = {repro:.2e}")
new.to_csv(OUTD / "nested_cv_fills_zeros.csv", index=False)
allr = pd.concat([saved[saved.arm.isin(["as_published", "repaired"])], new])
ra = allr.groupby(["arm", "model", "repeat"]).auc.mean(); rc = allr.groupby(["arm", "model", "repeat"]).acc.mean()
summ = pd.DataFrame([dict(arm=a, model=m, auc=ra.loc[(a, m)].mean(), acc=rc.loc[(a, m)].mean(), n_repeats=len(ra.loc[(a, m)])) for a in ["as_published", "fills_only", "zeros_only", "repaired"] for m in ("fwc_blend", "ref_lr")])
summ.to_csv(OUTD / "nested_cv_summary_4arms.csv", index=False)
T = []
for m in ("fwc_blend", "ref_lr"):
    for a in ("fills_only", "zeros_only", "repaired"):
        T.append(dict(model=m, metric="auc", **paired(ra.loc[("as_published", m)], ra.loc[(a, m)], f"as_published - {a}")))
    T.append(dict(model=m, metric="auc", **paired(ra.loc[("repaired", m)], ra.loc[("fills_only", m)], "repaired - fills_only")))
    T.append(dict(model=m, metric="auc", **paired(ra.loc[("repaired", m)], ra.loc[("zeros_only", m)], "repaired - zeros_only")))
T = pd.DataFrame(T); T.to_csv(OUTD / "arm_tests_fills_zeros.csv", index=False)
fills_cells = int(REP.sum()); zero_chol = int((D.Cholesterol == 0).sum()); zero_bp = int((D.RestingBP == 0).sum())
rows_fill = set(np.where(REP.any(1))[0]); rows_zero = set(np.where(((D.Cholesterol == 0) | (D.RestingBP == 0)).values)[0])
counts = dict(source_absent_cells=fills_cells, rows_with_source_absent=len(rows_fill), rows_zero_chol=zero_chol, rows_zero_bp=zero_bp,
              rows_zero_chol_or_bp=len(rows_zero), rows_in_both=len(rows_fill & rows_zero), cells_zero_chol_bp=zero_chol + zero_bp,
              cells_in_both=int(sum(1 for j, f in enumerate(FIELDS[:-1]) if f in ("Cholesterol", "RestingBP") for i in np.where(REP[:, j])[0] if D[f].iloc[i] == 0)))
pd.DataFrame([counts]).to_csv(OUTD / "fills_zeros_counts.csv", index=False)
say(f"counts {counts}")

# ---- (B) SHAP surrogate fidelity against the saved blend
def load_saved(prefix):
    f = SAVED_P / f"{prefix}_{MODE}_{MODEL_VERSION}.parquet"
    return pd.read_parquet(f) if f.exists() else None
OOF = load_saved("nested_oof"); LP = load_saved("loso_preds")
fid = []
def agree(a, b):
    from scipy.stats import spearmanr
    return dict(spearman=float(spearmanr(a, b)[0]), mean_abs_diff=float(np.abs(a - b).mean()), label_agreement_at_0p5=float(((a >= .5) == (b >= .5)).mean()))
for arm in ("as_published", "repaired"):
    dA = arm_frame(D, REP, arm)
    if OOF is not None:
        for r in range(nrep):
            O = OOF[(OOF.arm == arm) & (OOF.model == "fwc_blend") & (OOF.repeat == r)].set_index("idx")
            for f, (tr, te) in enumerate(StratifiedKFold(P["outer"], shuffle=True, random_state=100 + r).split(dA, y_all)):
                fz = Featurizer(expand=False, k=None); X = fz.fit_transform(dA.iloc[tr], y_all[tr]); gb = GradientBoostingClassifier(random_state=0).fit(X, y_all[tr])
                pg = gb.predict_proba(fz.transform(dA.iloc[te]))[:, 1]; pb = O.loc[te, "p"].values
                fid.append(dict(protocol="nested_cv", arm=arm, repeat=r, fold=f, auc_surrogate=float(roc_auc_score(y_all[te], pg)), auc_blend=float(roc_auc_score(y_all[te], pb)), **agree(pg, pb)))
    if LP is not None:
        L = LP[(LP.arm == arm) & (LP.model == "fwc_blend")].groupby(["held_out", "idx"]).agg(y=("y", "first"), p=("p", "mean")).reset_index()
        for s in SITES:
            te = np.where(site_all == s)[0]; tr = np.where(site_all != s)[0]
            fz = Featurizer(expand=False, k=None); X = fz.fit_transform(dA.iloc[tr], y_all[tr]); gb = GradientBoostingClassifier(random_state=0).fit(X, y_all[tr])
            pg = gb.predict_proba(fz.transform(dA.iloc[te]))[:, 1]; Ls = L[L.held_out == s].set_index("idx"); pb = Ls.loc[te, "p"].values
            ok = len(np.unique(y_all[te])) > 1
            fid.append(dict(protocol="loso", arm=arm, site=s, auc_surrogate=float(roc_auc_score(y_all[te], pg)) if ok else np.nan, auc_blend=float(roc_auc_score(y_all[te], pb)) if ok else np.nan, **agree(pg, pb)))
    say(f"surrogate fidelity {arm} done")
FID = pd.DataFrame(fid); FID.to_csv(OUTD / "shap_surrogate_fidelity.csv", index=False)
FS = FID.groupby(["protocol", "arm"])[["spearman", "label_agreement_at_0p5", "mean_abs_diff", "auc_surrogate", "auc_blend"]].agg(["mean", "min", "max"]) if len(FID) else FID

# ---- audit text
def md(df, nd=4):
    if df is None or len(df) == 0: return "_none_"
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f": d[c] = d[c].round(nd)
    h = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
    return h + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in d.values.tolist())
txt = ["# P13 FILLS_REPAIRED_ONLY audit (exploratory, post-look; disclosed in GATE_CHANGELOG)", f"mode {MODE}, model version {MODEL_VERSION}, {nrep} repeats x {P['outer']} folds, same seeds and folds as the FULL nested CV. Runtime {time.time()-T0:.0f} s.",
       f"Reproducibility check (repaired, repeat 0 vs saved nested_cv.csv): max abs AUC difference {repro:.2e} " + ("(PASS)" if repro < 1e-6 else "(FAIL: do not use the new arms)"),
       "", "## Counts", md(pd.DataFrame([counts])), "", "## Nested-CV AUC and accuracy, four arms (mean over repeats)", md(summ), "",
       "## Paired contrasts over repeats (AUC; first minus second)", md(T), "",
       "## SHAP surrogate fidelity (surrogate vs saved blend probabilities)", md(FID.groupby(['protocol', 'arm'])[['spearman', 'label_agreement_at_0p5', 'mean_abs_diff', 'auc_surrogate', 'auc_blend']].mean().reset_index()) if len(FID) else "_no saved predictions found_"]
(OUTD.parent / "REMEDIAL_FILLS_AUDIT.md").write_text("\n".join(txt), encoding="utf-8")
expected = [OUTD / n for n in ("nested_cv_fills_zeros.csv", "nested_cv_summary_4arms.csv", "arm_tests_fills_zeros.csv", "fills_zeros_counts.csv", "shap_surrogate_fidelity.csv")] + [OUTD.parent / "REMEDIAL_FILLS_AUDIT.md"]
miss = [str(p) for p in expected if not p.exists()]
print("missing outputs:", "none" if not miss else miss)
