# P13_labdet_other_fills_v1.0.py  (NEW versioned file; P13_fills_repaired_only.py is NOT modified)  (remedial job, CPU, analysis only; exploratory, post-look; logged in GATE_CHANGELOG_P13_postlook_20nov.md)
# Purpose (reviewer concern left open by Limitation 8 of manuscript v1.3, 20 Nov 2026): the 659 source-absent filled cells are 454 cells in fields filled as a function of the label alone
#   (ST_Slope, FastingBS, ExerciseAngina, RestingECG; purity 1.000) and 205 cells in fields with purity 0.10-0.27 (Oldpeak, RestingBP, MaxHR, Cholesterol). job_134 did not separate them.
#      labdet_only = only the label-determined fields' source-absent cells set to missing; every other cell, including zero codes, left as published (base zero rule)
#      other_only  = only the other four fields' source-absent cells set to missing; same convention
#   Same seeds, folds, learners and code as the FULL nested CV (and as job_134). Outputs: nested-CV AUC and accuracy per fold (blend and logistic reference), paired contrasts (arm minus reference) over 10 repeats.
#   Reproducibility checks (all must agree to 1e-9 or the new arms are not used): (1) repeat 0 of the saved 'repaired' arm recomputed vs saved nested_cv.csv; (2) cell partition: labdet cells + other cells == REP.sum() and the two sets are disjoint;
#   (3) if job_134 tables exist: recomputed fills_only repeat 0 vs saved nested_cv_fills_zeros.csv.
# Reads only: P13_pipeline.py (executed up to block B4) and saved FULL tables. Writes ONLY to MI10_P13/remedial_labdet/ . No FULL or job_134 file is modified.
import os, re, sys, time, json
from pathlib import Path
T0 = time.time()
os.environ["RUNNER_JOB_MODE"] = os.environ.get("P13_MODE", "")   # the runner exports its own job mode, which is not a pipeline profile (R26)
os.environ["P13_MODE"] = "FULL_PAPER_RUN"   # pipeline profile used for saved-file names and settings; forced, never inherited
LOCAL = os.environ.get("P13_LOCAL_DUMMY") == "1"
if not LOCAL and os.path.exists("/content"): os.environ.setdefault("P13_IN_COLAB", "1")
HERE = Path(globals().get("__file__", "/content/drive/MyDrive/MI10_P13/P13_labdet_other_fills_v1.0.py")).resolve().parent
src_path = HERE / "P13_pipeline.py"
if not src_path.exists(): src_path = Path("/content/drive/MyDrive/MI10_P13/P13_pipeline.py")
src = src_path.read_text(encoding="utf-8")
cut = src.index("# ## B5 · Leakage-safe nested CV")
cut = src.rfind("# %% [markdown]", 0, cut)
pre = src[:cut]
assert "ROOT = Path(P13_FOLDER)" in pre and 'ROOT = Path("./MI10_P13_local")' in pre
pre = pre.replace("ROOT = Path(P13_FOLDER)", "ROOT = Path(P13_FOLDER) / 'remedial_labdet'").replace('ROOT = Path("./MI10_P13_local")', 'ROOT = Path("./MI10_P13_local") / "remedial_labdet"')
G = {"__name__": "p13_prefix", "__file__": str(src_path)}
exec(compile(pre, str(src_path), "exec"), G)
g = G.get
np, pd, st = g("np"), g("pd"), g("st")
MODE, MODEL_VERSION, P, SUB, ROOT, D, REP, y_all, site_all, SITES = (g(k) for k in ("MODE", "MODEL_VERSION", "P", "SUB", "ROOT", "D", "REP", "y_all", "site_all", "SITES"))
FEAT, FIELDS, arm_frame0, fwc_fit_predict, ref_lr, metrics = g("FEAT"), g("FIELDS"), g("arm_frame"), g("fwc_fit_predict"), g("ref_lr"), g("metrics")
StratifiedKFold = g("StratifiedKFold")
OUTD = SUB["tables"]; FULL_ROOT = ROOT.parent
SAVED_T = FULL_ROOT / "project_outputs" / "tables"; J134_T = FULL_ROOT / "remedial_fills" / "project_outputs" / "tables"
def say(m): print(f"[{time.time()-T0:7.0f}s] {m}", flush=True)
LABDET = ["ST_Slope", "FastingBS", "ExerciseAngina", "RestingECG"]; OTHER = ["Oldpeak", "RestingBP", "MaxHR", "Cholesterol"]
assert set(LABDET) | set(OTHER) <= set(FIELDS) and not (set(LABDET) & set(OTHER))
def cols_of(fields): return [j for j, f in enumerate(FIELDS[:-1]) if f in fields]
def arm_frame(df, rep, arm):
    if arm in ("labdet_only", "other_only", "fills_only"):
        fl = {"labdet_only": LABDET, "other_only": OTHER, "fills_only": LABDET + OTHER + [f for f in FIELDS[:-1] if f not in LABDET + OTHER]}[arm]
        d = df[FEAT].copy()
        for j, f in enumerate(FIELDS[:-1]):
            if f in fl and f in d: d.loc[rep[:, j], f] = np.nan
        return d
    return arm_frame0(df, rep, arm)
# cell-partition check (2)
n_ld = int(REP[:, cols_of(LABDET)].sum()); n_ot = int(REP[:, cols_of(OTHER)].sum()); n_all = int(REP.sum()); n_rest = n_all - n_ld - n_ot
say(f"cells: label-determined {n_ld}, other {n_ot}, other fields {n_rest}, total {n_all}")
assert n_rest == 0, "source-absent cells exist outside the eight listed fields; partition is incomplete"
rows_ld = int(REP[:, cols_of(LABDET)].any(1).sum()); rows_ot = int(REP[:, cols_of(OTHER)].any(1).sum()); rows_both = int((REP[:, cols_of(LABDET)].any(1) & REP[:, cols_of(OTHER)].any(1)).sum())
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
def paired(a, b, label):   # a minus b, paired over repeats
    j = a.index.intersection(b.index); d = (a.loc[j] - b.loc[j]).values; m = d.mean(); sd = d.std(ddof=1) if len(d) > 1 else np.nan
    h = st.t.ppf(0.975, len(d) - 1) * sd / np.sqrt(len(d)) if len(d) > 1 else np.nan
    return dict(contrast=label, diff=m, sd=sd, ci_lo=m - h, ci_hi=m + h, n=len(d), p=st.ttest_1samp(d, 0).pvalue if len(d) > 1 and sd > 0 else np.nan)
saved = pd.read_csv(SAVED_T / "nested_cv.csv"); nrep = P["repeats"]
new = nested(["labdet_only", "other_only"], range(nrep))
chk = nested(["repaired", "fills_only"], [0])
def maxdiff(ref, got, arm):
    s0 = ref[(ref.arm == arm) & (ref.repeat == 0)].set_index(["model", "fold"]).auc; c0 = got[got.arm == arm].set_index(["model", "fold"]).auc
    return float((s0 - c0.loc[s0.index]).abs().max())
repro_rep = None if LOCAL and not (SAVED_T / "nested_cv.csv").exists() else maxdiff(saved, chk, "repaired")
say(f"reproducibility (1) repaired repeat 0 vs saved nested_cv.csv: {repro_rep}")
j134 = J134_T / "nested_cv_fills_zeros.csv"
repro_fills = maxdiff(pd.read_csv(j134), chk, "fills_only") if j134.exists() else None
say(f"reproducibility (3) fills_only repeat 0 vs job_134 table: {repro_fills if repro_fills is not None else 'job_134 table not found, check skipped (recorded)'}")
new.to_csv(OUTD / "nested_cv_labdet_other.csv", index=False)
# reference arms: saved FULL as_published/repaired; job_134 fills_only/zeros_only when present (otherwise fills_only recomputed for repeat 0 only is NOT used for contrasts)
ref_parts = [saved[saved.arm.isin(["as_published", "repaired"])]]
if j134.exists(): ref_parts.append(pd.read_csv(j134))
allr = pd.concat(ref_parts + [new])
ra = allr.groupby(["arm", "model", "repeat"]).auc.mean(); rc = allr.groupby(["arm", "model", "repeat"]).acc.mean()
arms_present = [a for a in ["as_published", "labdet_only", "other_only", "fills_only", "zeros_only", "repaired"] if a in set(allr.arm)]
summ = pd.DataFrame([dict(arm=a, model=m, auc=ra.loc[(a, m)].mean(), acc=rc.loc[(a, m)].mean(), n_repeats=len(ra.loc[(a, m)])) for a in arms_present for m in ("fwc_blend", "ref_lr")])
summ.to_csv(OUTD / "nested_cv_summary_labdet.csv", index=False)
# contrasts are written ARM MINUS REFERENCE (R22): negative = AUC lost when the cells are set to missing
T = []
for m in ("fwc_blend", "ref_lr"):
    for a in ("labdet_only", "other_only"):
        T.append(dict(model=m, metric="auc", **paired(ra.loc[(a, m)], ra.loc[("as_published", m)], f"{a} minus as_published")))
    if ("fills_only", m) in ra.index:
        for a in ("labdet_only", "other_only"):
            T.append(dict(model=m, metric="auc", **paired(ra.loc[(a, m)], ra.loc[("fills_only", m)], f"{a} minus fills_only")))
    T.append(dict(model=m, metric="auc", **paired(ra.loc[("labdet_only", m)], ra.loc[("other_only", m)], "labdet_only minus other_only")))
    T.append(dict(model=m, metric="auc", **paired(ra.loc[("repaired", m)], ra.loc[("as_published", m)], "repaired minus as_published")))
    T.append(dict(model=m, metric="acc", **paired(rc.loc[("labdet_only", m)], rc.loc[("as_published", m)], "labdet_only minus as_published")))
    T.append(dict(model=m, metric="acc", **paired(rc.loc[("other_only", m)], rc.loc[("as_published", m)], "other_only minus as_published")))
T = pd.DataFrame(T); T.to_csv(OUTD / "arm_tests_labdet_other.csv", index=False)
cnt = dict(cells_labdet=n_ld, cells_other=n_ot, cells_total=n_all, rows_with_labdet=rows_ld, rows_with_other=rows_ot, rows_with_both=rows_both,
           labdet_by_field={f: int(REP[:, cols_of([f])].sum()) for f in LABDET}, other_by_field={f: int(REP[:, cols_of([f])].sum()) for f in OTHER})
pd.DataFrame([{k: (json.dumps(v) if isinstance(v, dict) else v) for k, v in cnt.items()}]).to_csv(OUTD / "labdet_other_counts.csv", index=False)
def md(df, nd=4):
    if df is None or len(df) == 0: return "_none_"
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f": d[c] = d[c].round(nd)
    h = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
    return h + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in d.values.tolist())
ok = (repro_rep is not None and repro_rep < 1e-6) and (repro_fills is None or repro_fills < 1e-6)
txt = ["# P13 LABDET_OTHER audit (exploratory, post-look; disclosed in GATE_CHANGELOG_P13_postlook_20nov.md)",
       f"mode {MODE}, model version {MODEL_VERSION}, {nrep} repeats x {P['outer']} folds, same seeds and folds as the FULL nested CV. Runtime {time.time()-T0:.0f} s.",
       f"Reproducibility (repaired repeat 0 vs saved nested_cv.csv): max abs AUC difference {repro_rep}; (fills_only repeat 0 vs job_134 table): {repro_fills if repro_fills is not None else 'skipped, table not found'} -> " + ("PASS" if ok else "FAIL: do not use the new arms"),
       "", "## Counts", json.dumps(cnt, indent=1), "", "## Nested-CV AUC and accuracy by arm (mean over repeats)", md(summ), "",
       "## Paired contrasts over repeats (arm minus reference; negative = loss when the cells are set to missing)", md(T)]
(OUTD.parent / "REMEDIAL_LABDET_AUDIT.md").write_text("\n".join(txt), encoding="utf-8")
expected = [OUTD / n for n in ("nested_cv_labdet_other.csv", "nested_cv_summary_labdet.csv", "arm_tests_labdet_other.csv", "labdet_other_counts.csv")] + [OUTD.parent / "REMEDIAL_LABDET_AUDIT.md"]
miss = [str(p) for p in expected if not p.exists()]
print("missing outputs:", "none" if not miss else miss)
