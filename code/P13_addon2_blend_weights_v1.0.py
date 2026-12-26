# P13_addon2_blend_weights_v1.0.py  (add-on job 2, CPU only; exploratory, added after the results were seen; disclosed)
# Purpose: the FULL run saved the metrics of the leakage-safe random split (protocol "safe", 30 seeds) but not the fitted blend
# weights, the chosen cut or the per-row test predictions. This job refits exactly that protocol and saves them.
#   - same 30 seeds, same split (StratifiedShuffleSplit(1, test_size=168/918, random_state=seed) on all 918 rows),
#     same leakage-safe recipe (fwc_fit_predict(..., iqr="train", mi_cols=None)), same 11 learners at the same settings,
#     as-published table. The pipeline source is executed up to block B4 and its own functions are reused; nothing is re-implemented
#     except a read-only copy of the validation step, used to record the validation accuracy (asserted equal to the pipeline's choice).
#   - saved per seed: blend weight of each of the 11 learners, kind of the chosen weight vector (single learner, equal weights, Dirichlet draw),
#     chosen cut, validation accuracy at 0.5 (the selection criterion) and at the chosen cut, test metrics at the chosen cut and at 0.5.
#   - saved per test row: seed, row position in the 918-row Kaggle file (0-based), outcome, blend probability, prediction at the chosen cut
#     and at 0.5, and the probability of each of the 11 learners.
#   - self-check (stops the job): for every seed the test accuracy at the chosen cut, AUC, Brier score and log loss must equal the saved
#     FULL values in protocol_inflation.csv (protocol "safe") within 1e-9, with the same n_train and n_test.
# Weights and cut are chosen on the validation split inside the training rows only; test rows are never used for any choice.
# Reads: the FULL pipeline source and the saved FULL protocol table. Writes ONLY under MI10_P13/addon2_26dec/ . No earlier file is modified.
import os, sys, time, json
from pathlib import Path
T0 = time.time()
os.environ["P13_MODE"] = "FULL_PAPER_RUN"          # profile for settings; forced, never inherited
LOCAL = os.environ.get("P13_LOCAL_DUMMY") == "1"
if not LOCAL and os.path.exists("/content"): os.environ.setdefault("P13_IN_COLAB", "1")
src_path = Path(os.environ.get("P13_PIPELINE", "/content/p13_repo/code/P13_pipeline.py"))
src = src_path.read_text(encoding="utf-8")
cut = src.index("# ## B5 · Leakage-safe nested CV"); cut = src.rfind("# %% [markdown]", 0, cut); pre = src[:cut]
assert "ROOT = Path(P13_FOLDER)" in pre and 'ROOT = Path("./MI10_P13_local")' in pre
pre = pre.replace("ROOT = Path(P13_FOLDER)", "ROOT = Path(P13_FOLDER) / 'addon2_26dec'").replace('ROOT = Path("./MI10_P13_local")', 'ROOT = Path("./MI10_P13_local") / "addon2_26dec"')
G = {"__name__": "p13_prefix", "__file__": str(src_path)}
exec(compile(pre, str(src_path), "exec"), G)
g = G.get
np, pd, st = g("np"), g("pd"), g("st")
MODE, MODEL_VERSION, P, SUB, ROOT, D, REP, y_all = (g(k) for k in ("MODE", "MODEL_VERSION", "P", "SUB", "ROOT", "D", "REP", "y_all"))
arm_frame, fwc_fit_predict, metrics, HOLDOUT, VAL_FRAC = (g(k) for k in ("arm_frame", "fwc_fit_predict", "metrics", "HOLDOUT", "VAL_FRAC"))
iqr_keep, Featurizer, make_learner, StratifiedShuffleSplit, f1_score = (g(k) for k in ("iqr_keep", "Featurizer", "make_learner", "StratifiedShuffleSplit", "f1_score"))
import sklearn
OUTD = SUB["tables"]; FULL_ROOT = ROOT.parent
SAVED = Path(os.environ.get("P13_SAVED_PROTOCOL", str(FULL_ROOT / "project_outputs" / "tables" / "protocol_inflation.csv")))
SAVED_LR = Path(os.environ.get("P13_SAVED_LR", str(FULL_ROOT / "addon_26dec" / "project_outputs" / "tables" / "lr_random_split.csv")))
TOL = 1e-9
LOG = []
def say(m):
    line = f"[{time.time()-T0:7.0f}s] {m}"; print(line, flush=True); LOG.append(line)
LEARNERS = list(P["learners"]); M = len(LEARNERS)
say(f"mode {MODE} | model version {MODEL_VERSION} | sklearn {sklearn.__version__} | rows {len(D)} | learners {M} | local dummy {LOCAL}")
if not LOCAL: assert len(D) == 918 and M == 11, "the Kaggle table must have 918 rows and the FULL profile 11 learners"

def validation_choice(dtr, ytr, seed):
    """Read-only copy of the validation step of fwc_fit_predict (iqr='train', mi_cols=None). Returns the chosen weights, the chosen cut,
    the index of the chosen candidate and the validation accuracies. Used only to RECORD what the pipeline chose; the fit itself is the pipeline's."""
    rng = np.random.default_rng(seed)
    k_ = iqr_keep(dtr); dtr, ytr = dtr[k_], ytr[k_]
    a, v = next(StratifiedShuffleSplit(1, test_size=VAL_FRAC, random_state=seed).split(dtr, ytr))
    fz = Featurizer(seed=seed, mi_cols=None); Xa = fz.fit_transform(dtr.iloc[a], ytr[a]); Xv = fz.transform(dtr.iloc[v])
    Pv = np.column_stack([make_learner(L, seed).fit(Xa, ytr[a]).predict_proba(Xv)[:, 1] for L in LEARNERS])
    W = np.vstack([np.eye(M), np.full((1, M), 1 / M), rng.dirichlet(np.ones(M), P["blend_cand"])])
    pb = Pv @ W.T; yv = ytr[v]; pred = pb >= 0.5
    acc = (pred == yv[:, None]).mean(0); tp = (pred & (yv[:, None] == 1)).sum(0); f1 = 2 * tp / (pred.sum(0) + yv.sum() + 1e-9)
    j = int(np.lexsort((f1, acc))[-1]); w = W[j]; pvb = Pv @ w
    grid = np.round(np.arange(0.30, 0.701, 0.01), 2); sc = [((pvb >= t) == yv).mean() + 1e-3 * f1_score(yv, pvb >= t, zero_division=0) for t in grid]
    thr = float(grid[int(np.argmax(sc))])
    kind = "single learner" if j < M else ("equal weights" if j == M else "Dirichlet draw")
    return dict(w=w, thr=thr, cand=j, kind=kind, n_fit=int(len(a)), n_val=int(len(v)), n_train_after_filter=int(k_.sum()),
                val_acc_at_0p5=float(acc[j]), val_acc_at_cut=float(((pvb >= thr) == yv).mean()), val_acc_best_single=float(acc[:M].max()), val_acc_equal=float(acc[M]))

dA = arm_frame(D, REP, "as_published")
fW, fP = OUTD / "blend_weights_by_seed.csv", OUTD / "blend_random_split_predictions.csv"
rowsW, rowsP = [], []
for s in P["proto_seeds"]:
    idx = np.arange(len(dA)); tr, te = next(StratifiedShuffleSplit(1, test_size=HOLDOUT, random_state=s).split(idx, y_all[idx])); tr, te = idx[tr], idx[te]
    vc = validation_choice(dA.iloc[tr], y_all[tr], s)
    p, thr, w, Pt = fwc_fit_predict(dA.iloc[tr], y_all[tr], dA.iloc[te], s, LEARNERS, iqr="train", mi_cols=None, return_parts=True)
    assert np.array_equal(np.asarray(w), vc["w"]) and float(thr) == vc["thr"], f"seed {s}: recorded validation choice differs from the pipeline's choice"
    assert abs(float(np.sum(w)) - 1) < 1e-9 and (np.asarray(w) >= 0).all()
    mt, m5 = metrics(y_all[te], p, thr), metrics(y_all[te], p, 0.5)
    rowsW.append(dict(seed=s, n_train=len(tr), n_test=len(te), n_train_after_filter=vc["n_train_after_filter"], n_fit=vc["n_fit"], n_val=vc["n_val"], chosen_kind=vc["kind"], chosen_candidate=vc["cand"], cut=thr,
                      val_acc_at_0p5=vc["val_acc_at_0p5"], val_acc_at_cut=vc["val_acc_at_cut"], val_acc_best_single=vc["val_acc_best_single"], val_acc_equal=vc["val_acc_equal"],
                      **{f"w_{L}": float(w[i]) for i, L in enumerate(LEARNERS)}, n_learners_above_0p05=int((np.asarray(w) > 0.05).sum()),
                      test_acc_at_cut=mt["acc"], test_acc_at_0p5=m5["acc"], test_f1_at_0p5=m5["f1"], test_ba_at_0p5=m5.get("ba", np.nan), auc=mt.get("auc", np.nan), brier=mt["brier"], logloss=mt["logloss"], prevalence=mt["prevalence"]))
    for k in range(len(te)):
        rowsP.append(dict(seed=s, row=int(te[k]), y=int(y_all[te][k]), p_blend=float(p[k]), cut=thr, pred_at_cut=int(p[k] >= thr), pred_at_0p5=int(p[k] >= 0.5), **{f"p_{L}": float(Pt[k, i]) for i, L in enumerate(LEARNERS)}))
    say(f"seed {s}: cut {thr:.2f}, {vc['kind']}, test acc at cut {mt['acc']:.4f}, at 0.5 {m5['acc']:.4f}")
WT = pd.DataFrame(rowsW); PR = pd.DataFrame(rowsP); WT.to_csv(fW, index=False); PR.to_csv(fP, index=False)

# ---------- self-check against the saved FULL protocol table (stops the job) ----------
chk = dict(check="30 seeds of protocol 'safe' refitted vs saved protocol_inflation.csv (acc at cut, auc, brier, logloss, n_train, n_test)", status="NOT RUN", tolerance=TOL, max_abs_diff=np.nan, seeds_compared=0)
if SAVED.exists():
    sv = pd.read_csv(SAVED); sv = sv[sv.protocol == "safe"].set_index("seed"); wt = WT.set_index("seed")
    common = [s for s in wt.index if s in sv.index]
    pairs = (("test_acc_at_cut", "acc"), ("auc", "auc"), ("brier", "brier"), ("logloss", "logloss"))
    finite = bool(len(common) > 0 and all(np.isfinite(wt.loc[common, a].values).all() and np.isfinite(sv.loc[common, b].values).all() for a, b in pairs))   # a missing value on either side fails the check
    dm = max(float((wt.loc[common, a] - sv.loc[common, b]).abs().max(skipna=False)) for a, b in pairs) if len(common) else np.nan
    same_n = bool(len(common) > 0 and (wt.loc[common, "n_test"] == sv.loc[common, "n_test"]).all() and (wt.loc[common, "n_train"] == sv.loc[common, "n_train"]).all())
    same_seeds = bool(len(common) == len(wt) == len(sv))                    # every refitted seed is in the saved table and the saved table has no other seed
    chk.update(status="PASS" if (finite and dm < TOL and same_n and same_seeds) else "FAIL", max_abs_diff=dm, seeds_compared=len(common), same_n=same_n, all_values_finite=finite, same_seed_set=same_seeds)
say(f"self-check: {chk}")
pd.DataFrame([chk]).to_csv(OUTD / "addon2_checks.csv", index=False)
if chk["status"] != "PASS" and not LOCAL:
    raise SystemExit(f"STOP: the saved FULL result is not reproduced ({chk}). The new files must not be used. Fix the package versions (requirements.txt of the release) and run again.")

# ---------- summaries ----------
def tci(x):
    x = np.asarray(x, float); J = len(x); m = x.mean(); sd = x.std(ddof=1); t = st.t.ppf(0.975, J - 1)
    return m, sd, m - t * sd / np.sqrt(J), m + t * sd / np.sqrt(J), J
ratio = float((WT.n_test / WT.n_train).mean())
def corrected(x):
    m, sd, lo, hi, J = tci(x); t = st.t.ppf(0.975, J - 1); se = sd * np.sqrt(1 / J + ratio)
    return dict(J=J, ratio_test_train=ratio, mean=m, sd=sd, naive_lo=lo, naive_hi=hi, corr_lo=m - t * se, corr_hi=m + t * se)
WS = pd.DataFrame([dict(learner=L, mean=WT[f"w_{L}"].mean(), sd=WT[f"w_{L}"].std(ddof=1), median=WT[f"w_{L}"].median(), min=WT[f"w_{L}"].min(), max=WT[f"w_{L}"].max(),
                        seeds_weight_above_0p10=int((WT[f"w_{L}"] > 0.10).sum()), seeds_largest_weight=int((WT[[f"w_{k}" for k in LEARNERS]].values.argmax(1) == i).sum())) for i, L in enumerate(LEARNERS)])
WS.to_csv(OUTD / "blend_weights_summary.csv", index=False)
CS = pd.DataFrame([dict(quantity=q, **dict(zip(("mean", "sd", "t_lo", "t_hi", "n_seeds"), tci(WT[q]))), median=float(WT[q].median()), min=float(WT[q].min()), max=float(WT[q].max()))
                   for q in ("cut", "val_acc_at_0p5", "val_acc_at_cut", "n_learners_above_0p05", "n_train_after_filter", "n_val")])
CS.to_csv(OUTD / "blend_cut_summary.csv", index=False)
KD = WT.chosen_kind.value_counts().rename_axis("chosen_kind").reset_index(name="seeds"); KD.to_csv(OUTD / "blend_chosen_kind_counts.csv", index=False)
CUTS = WT.cut.round(2).value_counts().sort_index().rename_axis("cut").reset_index(name="seeds"); CUTS.to_csv(OUTD / "blend_cut_counts.csv", index=False)
A5 = pd.DataFrame([dict(metric=k, **corrected(WT[k])) for k in ("test_acc_at_0p5", "test_acc_at_cut", "auc", "brier", "logloss")]); A5.to_csv(OUTD / "blend_random_split_summary.csv", index=False)
C5 = pd.DataFrame()
if SAVED_LR.exists():
    lr = pd.read_csv(SAVED_LR).set_index("seed"); wt = WT.set_index("seed"); common = [s for s in wt.index if s in lr.index]
    if len(common) == len(wt) and bool((lr.loc[common, "n_test"] == wt.loc[common, "n_test"]).all()):
        C5 = pd.DataFrame([dict(contrast="blend minus logistic, accuracy at cut 0.5, same test rows per seed", **corrected(wt.loc[common, "test_acc_at_0p5"] - lr.loc[common, "acc"]))])
C5.to_csv(OUTD / "blend_minus_lr_acc_at_0p5.csv", index=False)

def md(df, nd=4):
    if df is None or len(df) == 0: return "_none_"
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f": d[c] = d[c].round(nd)
    return "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n" + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in d.values.tolist())
txt = ["# P13 ADD-ON 2 audit: fitted blend weights, chosen cuts and per-row predictions of the leakage-safe random split (exploratory; added after the results were seen; disclosed)" + ("  **LOCAL_DUMMY: synthetic plumbing test. No number here is a result.**" if LOCAL else ""),
       f"mode {MODE}, model version {MODEL_VERSION}, scikit-learn {sklearn.__version__}, runtime {time.time()-T0:.0f} s. Same seeds, split, recipe, learners and code as protocol 'safe' of the FULL run.", "",
       "Weights and cut are chosen on the validation split inside the training rows; the test rows are used only for scoring.", "",
       "## Reproducibility check", md(pd.DataFrame([chk]), 12), "",
       "## Fitted blend weights over the seeds (each row of weights sums to 1)", md(WS), "",
       "## Kind of the chosen weight vector", md(KD), "",
       "## Chosen cut, validation accuracy and counts over the seeds", md(CS), "", "Chosen cut, number of seeds per value:", md(CUTS, 2), "",
       "## Test metrics over the seeds (ordinary t interval and corrected resampled t interval, variance factor 1/J + n_test/n_train)", md(A5), "",
       "## Blend minus logistic reference at a cut of 0.5 (logistic values from the add-on run of 26 December)", md(C5), "",
       "## Files", "blend_weights_by_seed.csv (one row per seed), blend_random_split_predictions.csv (one row per seed and test row; `row` is the 0-based position in the 918-row Kaggle file)."]
(OUTD.parent / "ADDON2_AUDIT.md").write_text("\n".join(txt), encoding="utf-8")
say(f"total runtime {time.time()-T0:.0f} s")
(OUTD.parent / "addon2_log.txt").write_text("\n".join(LOG), encoding="utf-8")
expected = [OUTD / n for n in ("blend_weights_by_seed.csv", "blend_random_split_predictions.csv", "addon2_checks.csv", "blend_weights_summary.csv", "blend_cut_summary.csv", "blend_chosen_kind_counts.csv",
                               "blend_cut_counts.csv", "blend_random_split_summary.csv", "blend_minus_lr_acc_at_0p5.csv")] + [OUTD.parent / "ADDON2_AUDIT.md", OUTD.parent / "addon2_log.txt"]
miss = [str(p_) for p_ in expected if not p_.exists()]
print("missing outputs:", "none" if not miss else miss)
