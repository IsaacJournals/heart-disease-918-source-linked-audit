# Pooled patient bootstrap of the drop at an unseen hospital (random-split minus leave-one-hospital-out AUC), on SAVED predictions of the full run.
# Derived file: this is the part of the executed job script (remedial-r113-v1.1, 17 November 2026) that belongs to this study. The parts for two other
# studies were removed and the short ending was rewritten for one study; the helper lines and the function p13 are as executed.
# No training, no file of the full run modified. Writes only to <MI10_P13>/project_outputs/remedial/ . Prints 'missing outputs: none' when every expected file exists.
import os, sys, glob, re, time, json, hashlib, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import scipy.stats as st
from sklearn.metrics import roc_auc_score, f1_score, average_precision_score
from sklearn.model_selection import GroupShuffleSplit

VERSION = "remedial-r113-v1.1"
LOCAL = os.environ.get("REMEDIAL_LOCAL_DUMMY") == "1"      # tests on the pipelines' own LOCAL_DUMMY outputs
PRED_MODE = os.environ.get("REMEDIAL_PRED_MODE", "FULL_PAPER_RUN")   # FULL profile forced; override only in the local dummy test
if LOCAL:
    ROOTS = {k: Path(os.environ[f"REMEDIAL_ROOT_{k}"]) for k in ("P13",)}
else:
    ROOTS = {k: Path(f"/content/drive/MyDrive/MI10_{k}") for k in ("P13",)}
    if not os.path.exists("/content/drive/MyDrive"):
        from google.colab import drive; drive.mount("/content/drive")
BOOT = int(os.environ.get("REMEDIAL_BOOT", "2000"))
OUTS = {k: v / "project_outputs" / "remedial" for k, v in ROOTS.items()}
for o in OUTS.values(): o.mkdir(parents=True, exist_ok=True)
EXPECTED, ERRORS = [], []
T0 = time.time()
def say(m): print(f"[{time.time()-T0:6.0f}s] {m}", flush=True)
def save(df, paper, name):
    p = OUTS[paper] / name; df.to_csv(p, index=False); EXPECTED.append(p); say(f"saved {p} shape={df.shape}")
def md(df, nd=4):
    if df is None or len(df) == 0: return "_none_"
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f": d[c] = d[c].round(nd)
    h = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
    return h + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in d.values.tolist())
def pfiles(paper, pattern):
    return sorted(glob.glob(str(ROOTS[paper] / "project_outputs" / "predictions" / pattern)))
def tci(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n == 0: return np.nan, np.nan, np.nan
    m = x.mean()
    if n < 2: return m, np.nan, np.nan
    h = st.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n); return m, m - h, m + h
def auc(y, p): return roc_auc_score(y, p) if len(np.unique(y)) > 1 else np.nan
AUDIT = {}

# ============================================================ this study
def p13():
    lf = pfiles("P13", f"loso_preds_{PRED_MODE}_*.parquet"); of = pfiles("P13", f"nested_oof_{PRED_MODE}_*.parquet")
    if not lf or not of: raise FileNotFoundError(f"P13 loso_preds/nested_oof for {PRED_MODE} not found under {ROOTS['P13']}/project_outputs/predictions")
    LP = pd.read_parquet(lf[-1]); OF = pd.read_parquet(of[-1]); say(f"P13 loaded {Path(lf[-1]).name} ({len(LP)}) and {Path(of[-1]).name} ({len(OF)})")
    LPM = LP.groupby(["arm", "model", "held_out", "idx"]).agg(y=("y", "first"), p=("p", "mean")).reset_index()
    OFM = OF.groupby(["arm", "model", "idx"]).agg(y=("y", "first"), p=("p", "mean")).reset_index()
    D = LPM.merge(OFM[["arm", "model", "idx", "p"]].rename(columns={"p": "p_rand"}), on=["arm", "model", "idx"], how="inner")
    D = D.rename(columns={"p": "p_loso"})
    rng = np.random.default_rng(113)
    per_rows, pool_rows = [], []
    for model, gm in D.groupby("model"):
        arms = sorted(gm.arm.unique()); sites = sorted(gm.held_out.unique())
        # arrays aligned on patients common to every arm within site
        A = {}
        for s in sites:
            gs = gm[gm.held_out == s]; common = None
            for a in arms:
                ids = set(gs[gs.arm == a].idx); common = ids if common is None else common & ids
            common = np.array(sorted(common))
            if len(common) < 5: continue
            y = None; PR = {}; PL = {}
            for a in arms:
                g = gs[gs.arm == a].set_index("idx").loc[common]; PR[a] = g.p_rand.values; PL[a] = g.p_loso.values; y = g.y.values
            A[s] = dict(y=y, PR=PR, PL=PL, n=len(common), ok=len(np.unique(y)) > 1 and min((y == 0).sum(), (y == 1).sum()) >= 2)
        sites = [s for s in sites if s in A and A[s]["ok"]]
        if not sites: continue
        def drops(idx_by_site):
            out = {}
            for s in sites:
                ii = idx_by_site[s]; yy = A[s]["y"][ii]
                if len(np.unique(yy)) < 2: return None
                for a in arms: out[(a, s)] = auc(yy, A[s]["PR"][a][ii]) - auc(yy, A[s]["PL"][a][ii])
            return out
        full = drops({s: np.arange(A[s]["n"]) for s in sites})
        draws = []
        for _ in range(BOOT):
            d = drops({s: rng.integers(0, A[s]["n"], A[s]["n"]) for s in sites})
            if d is not None: draws.append(d)
        say(f"P13 {model}: {len(draws)} valid bootstrap draws, sites {sites}, arms {arms}")
        def ci(vals): return (np.percentile(vals, 2.5), np.percentile(vals, 97.5)) if len(vals) else (np.nan, np.nan)
        def rowfor(label, scope, f):
            pt = f(full); v = [f(d) for d in draws]; lo, hi = ci(v)
            pool_rows.append(dict(model=model, scope=scope, pooled_over=label, point=pt, ci_lo=lo, ci_hi=hi, boot=len(v), excludes_zero=bool(lo > 0 or hi < 0)))
        for a in arms:                      # per arm x site (reproduces site_gap.csv logic)
            for s in sites:
                v = [d[(a, s)] for d in draws]; lo, hi = ci(v)
                per_rows.append(dict(model=model, arm=a, site=s, n=A[s]["n"], drop=full[(a, s)], ci_lo=lo, ci_hi=hi, excludes_zero=bool(lo > 0 or hi < 0)))
        for s in sites: rowfor("all arms", s, lambda d, s=s: np.mean([d[(a, s)] for a in arms]))
        for label, ss in (("Hungarian+VA", [s for s in sites if s in ("hungarian", "va")]), ("all AUC-eligible sites (>=20 negatives)", [s for s in sites if (A[s]["y"] == 0).sum() >= 20])):
            if ss: rowfor("arms and sites (equal weight)", label, lambda d, ss=ss: np.mean([d[(a, s)] for a in arms for s in ss]))
            if ss and len(ss) > 1: rowfor("arms and sites (n-weighted)", label, lambda d, ss=ss: np.average([np.mean([d[(a, s)] for a in arms]) for s in ss], weights=[A[s]["n"] for s in ss]))
        for a in arms:
            ss = [s for s in sites if s in ("hungarian", "va")]
            if len(ss) > 1: rowfor(f"arm={a}, sites", "Hungarian+VA", lambda d, a=a, ss=ss: np.mean([d[(a, s)] for s in ss]))
    PER, POOL = pd.DataFrame(per_rows), pd.DataFrame(pool_rows)
    save(PER, "P13", "p13_drop_per_arm_site_recomputed.csv"); save(POOL, "P13", "p13_drop_pooled_bootstrap.csv")
    AUDIT["P13"] = ["## P13 item 1: pooled patient bootstrap CI of the drop (random-split minus LOSO AUC)",
        f"Source: saved `loso_preds_{PRED_MODE}_*.parquet` and `nested_oof_{PRED_MODE}_*.parquet`; seed-averaged probabilities as in the pipeline; {BOOT} patient-bootstrap draws (seed 113); the same patient resample is applied to every arm within a site, so arm-pooled and site-pooled CIs account for the shared patients.",
        "", "### Pooled over arms and sites", md(POOL), "", "### Per arm and site (recomputed, compare with saved site_gap.csv)", md(PER)]

try: p13()
except Exception as e:
    import traceback; traceback.print_exc(); ERRORS.append(f"{type(e).__name__}: {e}"); say(f"FAILED: {e}")

head = [f"# REMEDIAL_AUDIT ({VERSION}, part for this study)", f"Run {time.ctime()} | local dummy: {LOCAL} | predictions profile: {PRED_MODE} | bootstrap draws: {BOOT}", "",
        "Analysis-only on saved predictions; nothing trained, no file of the full run modified, no gate changed.", ""]
if ERRORS: head += ["## Errors", *[f"- {e}" for e in ERRORS], ""]
txt = "\n".join(head) + "\n" + "\n".join(AUDIT.get("P13", ["## NOT RUN (see errors)"])) + "\n"
for nm in ("REMEDIAL_AUDIT_R113.md", "REMEDIAL_AUDIT.md"):
    (OUTS["P13"] / nm).write_text(txt, encoding="utf-8"); EXPECTED.append(OUTS["P13"] / nm)
missing = [str(p) for p in EXPECTED if not p.exists()]
if missing or ERRORS: print("missing outputs:", missing + ERRORS); sys.exit(1)
print("missing outputs: none")
