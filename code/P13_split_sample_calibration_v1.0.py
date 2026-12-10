# P13_split_sample_calibration_v1.0.py  (NEW versioned file; no existing file is modified)  (remedial job, CPU, analysis only; exploratory, post-look; logged in GATE_CHANGELOG_P13_postlook_20nov.md)
# Purpose (Limitation 7 of manuscript v1.3): the prevalence and case-mix shares of excess log loss were computed with the recalibration fitted on ALL patients of the hospital and scored on the same patients (in-sample upper bounds).
#   Here the shares are recomputed with recalibration fitted on one set of patients and scored on patients held apart:
#     (1) split-sample: for n_cal in {20, 40, 80, 120}, 200 stratified random draws (same StratifiedShuffleSplit(train_size=n_cal, random_state=r) as the FULL recalibration block); intercept-only and logistic recalibration fitted on the
#         n_cal patients, log loss of {none, intercept, logistic} on the remaining patients; share_prevalence = (L_none - L_int) / (L_none - L_log), share_casemix = 1 - share_prevalence, computed from the means over draws; the per-draw
#         shares are summarised only for draws with L_none - L_log > 0 (count reported).
#     (2) cross-fitted: 5-fold stratified cross-fitting, 100 repeats; every patient is scored by recalibration fitted on the other four folds (all n scored out-of-sample); shares from pooled log losses per repeat, median and 2.5-97.5 percent range over repeats.
#   Shares are NOT clipped: when logistic recalibration is worse than intercept-only on held-apart patients, share_prevalence exceeds 1 and share_casemix is negative; that is a finding, reported as is.
#   The recalibration CIs describe calibration-sample variation within one hospital, not between-hospital variation. Reproducibility check: the in-sample shares recomputed here must equal the saved recal_decomposition.csv to 1e-6.
# Reads only: saved FULL loso_preds parquet (blend, as_published and repaired arms) and recal_decomposition.csv. Writes ONLY to MI10_P13/remedial_splitcal/ . No pipeline data download is needed.
import os, re, sys, time, json, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
T0 = time.time()
os.environ["RUNNER_JOB_MODE"] = os.environ.get("P13_MODE", "")   # runner job mode is not a pipeline profile (R26); recorded, never used to select anything
os.environ["P13_MODE"] = "FULL_PAPER_RUN"; MODE = "FULL_PAPER_RUN"
LOCAL = os.environ.get("P13_LOCAL_DUMMY") == "1"
if LOCAL: MODE = os.environ.get("P13_DUMMY_MODE", "SMOKE_TEST")
IN_COLAB = (not LOCAL) and os.path.exists("/content")
if IN_COLAB and not os.path.exists("/content/drive/MyDrive"):
    from google.colab import drive; drive.mount("/content/drive")
FULL_ROOT = Path("/content/drive/MyDrive/MI10_P13") if IN_COLAB else Path("./MI10_P13_local")
HERE = Path(globals().get("__file__", "/content/drive/MyDrive/MI10_P13/P13_split_sample_calibration_v1.0.py")).resolve().parent
src_path = HERE / "P13_pipeline.py"
if not src_path.exists(): src_path = Path("/content/drive/MyDrive/MI10_P13/P13_pipeline.py")
src = src_path.read_text(encoding="utf-8")
MODEL_VERSION = re.search(r'MODEL_VERSION = "([^"]+)"', src).group(1); assert MODEL_VERSION == "p13-v1.1", MODEL_VERSION   # saved FULL files carry this version
OUTD = FULL_ROOT / "remedial_splitcal" / "project_outputs" / "tables"; OUTD.mkdir(parents=True, exist_ok=True)
SAVED_T = FULL_ROOT / "project_outputs" / "tables"; SAVED_P = FULL_ROOT / "project_outputs" / "predictions"
import numpy as np, pandas as pd, scipy.stats as st
from sklearn.model_selection import StratifiedShuffleSplit, StratifiedKFold
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import log_loss, brier_score_loss, roc_auc_score, accuracy_score, f1_score, balanced_accuracy_score
# take the function definitions (logit, sigm, fit_logit, cal_metrics, metrics; ivap, recalibrate) verbatim from the FULL pipeline source, without running its data blocks
a0 = src.index("def logit(p)"); a1 = src.index("# ## B5 · Leakage-safe nested CV"); a1 = src.rfind("# %% [markdown]", 0, a1)
b0 = src.index("def ivap("); b1 = src.index("METHODS = [")
G = {"np": np, "pd": pd, "st": st, "IsotonicRegression": IsotonicRegression, "log_loss": log_loss, "brier_score_loss": brier_score_loss, "roc_auc_score": roc_auc_score,
     "accuracy_score": accuracy_score, "f1_score": f1_score, "balanced_accuracy_score": balanced_accuracy_score, "StratifiedShuffleSplit": StratifiedShuffleSplit,
     "VAL_FRAC": 0.0, "K_MAX": 60, "LOCAL_DUMMY": LOCAL}
defs = src[a0:a1]
# keep only top-level function definitions we need (fit_logit, logit, sigm, cal_metrics, metrics); the blend fitter is not needed here
keep = []
for blk in re.split(r"\n(?=def )", defs):
    if re.match(r"def (logit|sigm|fit_logit|cal_metrics|metrics)\(", blk.strip()): keep.append(blk)
exec(compile("\n".join(keep), str(src_path), "exec"), G); exec(compile(src[b0:b1], str(src_path), "exec"), G)
logit, sigm, fit_logit, recalibrate = G["logit"], G["sigm"], G["fit_logit"], G["recalibrate"]
def say(m): print(f"[{time.time()-T0:7.0f}s] {m}", flush=True)
LP = pd.read_parquet(SAVED_P / f"loso_preds_{MODE}_{MODEL_VERSION}.parquet")
LPM = LP.groupby(["arm", "model", "held_out", "idx"]).agg(y=("y", "first"), p=("p", "mean")).reset_index()
LPM = LPM[(LPM.model == "fwc_blend") & LPM.arm.isin(["as_published", "repaired"])]
ll = lambda y, q: log_loss(y, np.clip(q, 1e-6, 1 - 1e-6), labels=[0, 1])
def fit_apply(pc, yc, pt):
    """returns (intercept-recalibrated, logistic-recalibrated) probabilities on pt; same functions as the FULL recalibration block"""
    return recalibrate("intercept", pc, yc, pt), recalibrate("logistic", pc, yc, pt)
# ---- (0) in-sample shares recomputed, checked against the saved decomposition
ins = []
for (arm, s), gg in LPM.groupby(["arm", "held_out"]):
    y_, p_ = gg.y.values.astype(int), gg.p.values; l0 = ll(y_, p_); pi, pl = fit_apply(p_, y_, p_); li = ll(y_, pi); lg = ll(y_, pl) if len(np.unique(y_)) > 1 else li; tot = l0 - lg
    ins.append(dict(arm=arm, held_out=s, n=len(y_), L_none=l0, L_int=li, L_log=lg, share_prevalence=(l0 - li) / tot if tot > 1e-9 else np.nan, share_casemix=(li - lg) / tot if tot > 1e-9 else np.nan))
INS = pd.DataFrame(ins)
sv = pd.read_csv(SAVED_T / "recal_decomposition.csv") if (SAVED_T / "recal_decomposition.csv").exists() else None
repro = None
if sv is not None:
    m = INS.merge(sv[["arm", "held_out", "share_prevalence", "share_casemix"]], on=["arm", "held_out"], suffixes=("", "_saved"))
    repro = float(max((m.share_prevalence - m.share_prevalence_saved).abs().max(), (m.share_casemix - m.share_casemix_saved).abs().max())) if len(m) else None
say(f"reproducibility: in-sample shares vs saved recal_decomposition.csv, max abs difference = {repro}")
# ---- (1) split-sample and (2) cross-fitted
NS = [20, 40, 80, 120]; REPS = 5 if LOCAL else 200; XREPS = 3 if LOCAL else 100
rows1, rows2 = [], []
for (arm, s), gg in LPM.groupby(["arm", "held_out"]):
    y_, p_ = gg.y.values.astype(int), gg.p.values; n = len(y_)
    for nc in NS:
        if nc >= n - 10: continue
        per = []
        for r in range(REPS):
            try: cal, te = next(StratifiedShuffleSplit(1, train_size=nc, random_state=r).split(y_, y_))
            except ValueError:
                perm = np.random.default_rng(r).permutation(n); cal, te = perm[:nc], perm[nc:]
            pi, pl = fit_apply(p_[cal], y_[cal], p_[te]); per.append((ll(y_[te], p_[te]), ll(y_[te], pi), ll(y_[te], pl)))
        a = np.array(per); l0, li, lg = a.mean(0); tot = l0 - lg; d = a[:, 0] - a[:, 2]; okd = d > 1e-9
        sp = (a[okd, 0] - a[okd, 1]) / d[okd] if okd.any() else np.array([np.nan])
        rows1.append(dict(arm=arm, held_out=s, n_hospital=n, n_cal=nc, draws=REPS, L_none=l0, L_int=li, L_log=lg, share_prevalence_of_means=(l0 - li) / tot if tot > 1e-9 else np.nan,
                          share_casemix_of_means=(li - lg) / tot if tot > 1e-9 else np.nan, per_draw_share_prevalence_median=float(np.nanmedian(sp)), per_draw_lo=float(np.nanpercentile(sp, 2.5)), per_draw_hi=float(np.nanpercentile(sp, 97.5)),
                          draws_with_positive_gain=int(okd.sum()), logistic_minus_intercept=float(lg - li),
                          lvi_ci_lo=float((a[:, 2] - a[:, 1]).mean() - 1.96 * (a[:, 2] - a[:, 1]).std(ddof=1) / np.sqrt(REPS)), lvi_ci_hi=float((a[:, 2] - a[:, 1]).mean() + 1.96 * (a[:, 2] - a[:, 1]).std(ddof=1) / np.sqrt(REPS))))
    sh = []
    for r in range(XREPS):
        try: folds = list(StratifiedKFold(5, shuffle=True, random_state=500 + r).split(y_, y_))
        except ValueError: continue
        qi, ql = np.empty(n), np.empty(n)
        for tr, te in folds: qi[te], ql[te] = fit_apply(p_[tr], y_[tr], p_[te])
        l0, li, lg = ll(y_, p_), ll(y_, qi), ll(y_, ql); tot = l0 - lg
        sh.append((l0, li, lg, (l0 - li) / tot if tot > 1e-9 else np.nan))
    if sh:
        a = np.array(sh)
        rows2.append(dict(arm=arm, held_out=s, n_hospital=n, repeats=len(sh), L_none=a[:, 0].mean(), L_int=a[:, 1].mean(), L_log=a[:, 2].mean(), share_prevalence_median=float(np.nanmedian(a[:, 3])),
                          share_prevalence_lo=float(np.nanpercentile(a[:, 3], 2.5)), share_prevalence_hi=float(np.nanpercentile(a[:, 3], 97.5)), repeats_with_positive_gain=int(np.isfinite(a[:, 3]).sum()),
                          logistic_minus_intercept_mean=float((a[:, 2] - a[:, 1]).mean())))
    say(f"{arm} {s} done")
S1, S2 = pd.DataFrame(rows1), pd.DataFrame(rows2)
INS.to_csv(OUTD / "shares_insample_recomputed.csv", index=False); S1.to_csv(OUTD / "shares_split_sample.csv", index=False); S2.to_csv(OUTD / "shares_crossfitted.csv", index=False)
def md(df, nd=3):
    if df is None or len(df) == 0: return "_none_"
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f": d[c] = d[c].round(nd)
    h = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
    return h + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in d.values.tolist())
ok = repro is not None and repro < 1e-6
txt = ["# P13 SPLIT_SAMPLE_CALIBRATION audit (exploratory, post-look; disclosed in GATE_CHANGELOG_P13_postlook_20nov.md)",
       f"mode {MODE}, model version {MODEL_VERSION}; split-sample draws {REPS} per n_cal; cross-fit repeats {XREPS}. Runtime {time.time()-T0:.0f} s.",
       f"Reproducibility (in-sample shares vs saved recal_decomposition.csv): max abs difference {repro} -> " + ("PASS" if ok else "FAIL or table not found: do not use"),
       "", "## In-sample shares (recomputed)", md(INS), "", "## Split-sample shares (fit on n_cal patients, scored on the rest)", md(S1), "", "## Cross-fitted shares (5 folds)", md(S2)]
(OUTD.parent / "REMEDIAL_SPLITCAL_AUDIT.md").write_text("\n".join(txt), encoding="utf-8")
expected = [OUTD / n for n in ("shares_insample_recomputed.csv", "shares_split_sample.csv", "shares_crossfitted.csv")] + [OUTD.parent / "REMEDIAL_SPLITCAL_AUDIT.md"]
miss = [str(p) for p in expected if not p.exists()]
print("missing outputs:", "none" if not miss else miss)
