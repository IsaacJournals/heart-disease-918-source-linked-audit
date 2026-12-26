# P13_addon_blend_shap_lr_split_v1.0.py  (add-on job, CPU only; exploratory, added after the results were seen; disclosed)
# Three additions, each with the SAME seeds, splits, folds, learners and code as the FULL run (the pipeline source is executed up to block B4 and reused):
#  (1) logistic reference under the random-split protocol: the 30 seeds of the leakage-safe split
#      (StratifiedShuffleSplit(1, test_size=168/918, random_state=seed) on all 918 rows, as for protocol "safe"), cut 0.5.
#      Check: the blend of protocol "safe" is refitted for the first seed and compared with the saved protocol table.
#  (2) fold-level nested-CV table for the fills_only and zeros_only arms (10 repeats x 5 folds; blend and logistic).
#      A saved fold table from the earlier remedial job is reused only if repeat 0 recomputed here agrees with it to 1e-9; otherwise all folds are recomputed.
#      Corrected resampled t intervals (variance factor 1/J + n_test/n_train, J = 50 folds) against the saved as_published arm.
#  (3) attribution on the 11-learner blend itself (not the gradient-boosting surrogate of block B8):
#      for each hospital and each bootstrap sample of its patients (the same bootstrap samples as B8: default_rng(3), drawn in the same order),
#      the full blend recipe (fwc_fit_predict, seed = draw index) is fitted on the bootstrap sample and scored on the hospital's original rows.
#      Importance of a raw predictor = mean over patients and over N_PERM permutations of |p(original row) - p(row with that predictor permuted
#      within the hospital)|. This is a permutation measure of how much the predicted probability depends on the predictor; it is not SHAP.
#      Between-hospital and within-hospital Spearman agreement of the 11 importances are computed exactly as in B8.
#      One blend fitted on all 918 rows is also attributed per hospital (kind "pooled_model").
#      Two variants: "recipe" (the recipe as in the FULL run, outlier filter fitted on the training rows) and "no_outlier_filter" (the same recipe
#      without the 1.5 x IQR filter). The second exists because the filter removes every row of a hospital whose cholesterol is zero or missing
#      for all patients (Switzerland), so the recipe as it stands cannot be fitted on that hospital alone.
# Reads: the FULL pipeline source and saved FULL tables. Writes ONLY under MI10_P13/addon_26dec/ . No FULL file is modified.
import os, sys, time, json
from pathlib import Path
T0 = time.time()
os.environ["P13_MODE"] = "FULL_PAPER_RUN"          # profile for saved-file names and settings; forced, never inherited
LOCAL = os.environ.get("P13_LOCAL_DUMMY") == "1"
if not LOCAL and os.path.exists("/content"): os.environ.setdefault("P13_IN_COLAB", "1")
src_path = Path(os.environ.get("P13_PIPELINE", "/content/p13_repo/code/P13_pipeline.py"))
src = src_path.read_text(encoding="utf-8")
cut = src.index("# ## B5 · Leakage-safe nested CV"); cut = src.rfind("# %% [markdown]", 0, cut); pre = src[:cut]
assert "ROOT = Path(P13_FOLDER)" in pre and 'ROOT = Path("./MI10_P13_local")' in pre
pre = pre.replace("ROOT = Path(P13_FOLDER)", "ROOT = Path(P13_FOLDER) / 'addon_26dec'").replace('ROOT = Path("./MI10_P13_local")', 'ROOT = Path("./MI10_P13_local") / "addon_26dec"')
G = {"__name__": "p13_prefix", "__file__": str(src_path)}
exec(compile(pre, str(src_path), "exec"), G)
g = G.get
np, pd, st = g("np"), g("pd"), g("st")
MODE, MODEL_VERSION, P, SUB, ROOT, D, REP, y_all, site_all, SITES = (g(k) for k in ("MODE", "MODEL_VERSION", "P", "SUB", "ROOT", "D", "REP", "y_all", "site_all", "SITES"))
FEAT, FIELDS, arm_frame0, fwc_fit_predict, ref_lr, metrics, HOLDOUT = (g(k) for k in ("FEAT", "FIELDS", "arm_frame", "fwc_fit_predict", "ref_lr", "metrics", "HOLDOUT"))
StratifiedKFold, StratifiedShuffleSplit = g("StratifiedKFold"), g("StratifiedShuffleSplit")
import sklearn
from sklearn.metrics import log_loss
OUTD = SUB["tables"]; CKP = SUB["checkpoints"]; FULL_ROOT = ROOT.parent
SAVED_T = FULL_ROOT / "project_outputs" / "tables"
OLD_FILLS = FULL_ROOT / "remedial_fills" / "project_outputs" / "tables" / "nested_cv_fills_zeros.csv"
N_PERM = int(os.environ.get("P13_ADDON_NPERM", "5"))
BUDGET_S = float(os.environ.get("P13_ADDON_ATTR_BUDGET_S", str(2.2 * 3600)))     # time allowed for part 3
B_DESIGN = P["shap_boot"]                                                         # 50 in the FULL profile (as in B8)
LOG = []
def say(m):
    line = f"[{time.time()-T0:7.0f}s] {m}"; print(line, flush=True); LOG.append(line)
say(f"mode {MODE} | model version {MODEL_VERSION} | sklearn {sklearn.__version__} | rows {len(D)} | local dummy {LOCAL}")
assert len(D) == len(y_all) == len(site_all)
if not LOCAL: assert len(D) == 918, "the Kaggle table must have 918 rows"

def corrected(d, ratio):
    d = np.asarray(d, float); J = len(d); m = d.mean(); sd = d.std(ddof=1); t = st.t.ppf(0.975, J - 1)
    se_n, se_c = sd / np.sqrt(J), sd * np.sqrt(1 / J + ratio)
    return dict(J=J, ratio_test_train=ratio, mean=m, sd=sd, naive_lo=m - t * se_n, naive_hi=m + t * se_n, corr_lo=m - t * se_c, corr_hi=m + t * se_c,
                corr_p=float(2 * st.t.sf(abs(m / se_c), J - 1)) if sd > 0 else np.nan)

# ===================== (1) logistic reference, random split =====================
f1 = OUTD / "lr_random_split.csv"
dA = arm_frame0(D, REP, "as_published")
if f1.exists() and not LOCAL: LR1 = pd.read_csv(f1); say("part 1: reused lr_random_split.csv")
else:
    rows = []
    for s in P["proto_seeds"]:
        idx = np.arange(len(dA)); tr, te = next(StratifiedShuffleSplit(1, test_size=HOLDOUT, random_state=s).split(idx, y_all[idx]))
        p, thr, _ = ref_lr(dA.iloc[tr], y_all[tr], dA.iloc[te], s)
        m_ = metrics(y_all[te], p, thr)
        rows.append(dict(seed=s, protocol="safe_split", model="ref_lr", n_train=len(tr), n_test=len(te), **m_))
    LR1 = pd.DataFrame(rows); LR1.to_csv(f1, index=False); say(f"part 1: logistic random split done ({len(LR1)} seeds)")
chk1 = dict(check="blend 'safe' seed 0 refitted vs saved protocol table", status="NOT RUN", max_abs_diff=np.nan)
fp = SAVED_T / "protocol_inflation.csv"
if fp.exists():
    sv = pd.read_csv(fp); s0 = P["proto_seeds"][0]; idx = np.arange(len(dA))
    tr, te = next(StratifiedShuffleSplit(1, test_size=HOLDOUT, random_state=s0).split(idx, y_all[idx]))
    p, thr, _ = fwc_fit_predict(dA.iloc[tr], y_all[tr], dA.iloc[te], s0, P["learners"], iqr="train", mi_cols=None)
    m_ = metrics(y_all[te], p, thr); r_ = sv[(sv.protocol == "safe") & (sv.seed == s0)].iloc[0]
    dmax = max(abs(m_[k] - r_[k]) for k in ("acc", "auc", "brier", "logloss") if k in m_ and k in r_.index); same_n = int(r_.n_test) == len(te) and int(r_.n_train) == len(tr)
    chk1 = dict(check=chk1["check"], status="PASS" if (dmax < 1e-9 and same_n) else "FAIL", max_abs_diff=float(dmax)); say(f"part 1 check: {chk1}")
    # the logistic test rows are the test rows of the saved 'safe' protocol if the per-seed prevalence and n agree
    pv = sv[sv.protocol == "safe"].set_index("seed").prevalence; LR1c = LR1.set_index("seed").prevalence
    chk1["split_prevalence_max_abs_diff"] = float((pv - LR1c.loc[pv.index]).abs().max())
if chk1["status"] == "FAIL" and os.environ.get("P13_ADDON_FORCE") != "1":
    pd.DataFrame([chk1]).to_csv(OUTD / "addon_checks.csv", index=False)
    raise SystemExit(f"STOP: the saved FULL result is not reproduced in this environment ({chk1}). Parts 2 and 3 would not be comparable with the FULL run. Fix the package versions (requirements.txt of the release) and run again.")
ratio1 = float((LR1.n_test / LR1.n_train).mean())
S1 = pd.DataFrame([dict(metric=k, **corrected(LR1[k], ratio1)) for k in ("acc", "auc", "brier", "logloss") if k in LR1])
S1.to_csv(OUTD / "lr_random_split_summary.csv", index=False)
if fp.exists():
    bl = pd.read_csv(fp); bl = bl[bl.protocol == "safe"].set_index("seed"); l1 = LR1.set_index("seed")
    C1 = pd.DataFrame([dict(contrast=f"blend - logistic ({k}, same test rows per seed)", **corrected(bl.loc[l1.index, k] - l1[k], ratio1)) for k in ("acc", "auc", "brier", "logloss") if k in bl and k in l1])
    C1.to_csv(OUTD / "lr_random_split_blend_minus_lr.csv", index=False)

# ===================== (2) fold-level fills_only / zeros_only =====================
def arm_frame(df, rep, arm):          # identical to P13_fills_repaired_only.py
    if arm == "fills_only":
        d = df[FEAT].copy()
        for j, f in enumerate(FIELDS[:-1]):
            if f in d: d.loc[rep[:, j], f] = np.nan
        return d
    if arm == "zeros_only":
        d = df[FEAT].copy(); d.loc[d.Cholesterol == 0, "Cholesterol"] = np.nan; d.loc[d.RestingBP == 0, "RestingBP"] = np.nan
        return d
    return arm_frame0(df, rep, arm)
def nested(arms, repeats, tag):
    out = []
    for arm in arms:
        dX = arm_frame(D, REP, arm)
        for r in repeats:
            ck = CKP / f"nested_{tag}_{arm}_r{r}.csv"
            if ck.exists() and not LOCAL: out.append(pd.read_csv(ck)); continue
            rows = []
            for f, (tr, te) in enumerate(StratifiedKFold(P["outer"], shuffle=True, random_state=100 + r).split(dX, y_all)):
                for model, fn in (("fwc_blend", lambda: fwc_fit_predict(dX.iloc[tr], y_all[tr], dX.iloc[te], 1000 * r + f, P["learners"])),
                                  ("ref_lr", lambda: ref_lr(dX.iloc[tr], y_all[tr], dX.iloc[te], r))):
                    p, thr, _ = fn(); rows.append(dict(arm=arm, model=model, repeat=r, fold=f, **metrics(y_all[te], p, thr)))
            df_ = pd.DataFrame(rows); df_.to_csv(ck, index=False); out.append(df_); say(f"part 2: nested {arm} repeat {r} done")
    return pd.concat(out, ignore_index=True)
f2 = OUTD / "nested_cv_fills_zeros.csv"; src2 = "recomputed here"
r0 = nested(["fills_only", "zeros_only"], [0], "chk")
chk2 = dict(check="saved fills/zeros fold table vs repeat 0 recomputed here", status="NOT RUN", max_abs_diff=np.nan)
if OLD_FILLS.exists() and not LOCAL:
    old = pd.read_csv(OLD_FILLS); a = old[old.repeat == 0].set_index(["arm", "model", "fold"]).auc; b = r0.set_index(["arm", "model", "fold"]).auc
    dmax = float((a - b.loc[a.index]).abs().max()); full = len(old) == 2 * 2 * P["repeats"] * P["outer"]
    chk2 = dict(check=chk2["check"], status="PASS" if (dmax < 1e-9 and full) else "FAIL", max_abs_diff=dmax, saved_rows=len(old)); say(f"part 2 check: {chk2}")
    if chk2["status"] == "PASS": NEW = old.copy(); src2 = "saved table of the earlier remedial job, verified on repeat 0"
if src2 == "recomputed here": NEW = nested(["fills_only", "zeros_only"], range(P["repeats"]), "chk")
NEW.to_csv(f2, index=False); say(f"part 2: fold table ready ({len(NEW)} rows; {src2})")
chk2b = dict(check="repaired repeat 0 recomputed vs saved nested_cv.csv", status="NOT RUN", max_abs_diff=np.nan)
T2 = pd.DataFrame()
if (SAVED_T / "nested_cv.csv").exists():
    saved = pd.read_csv(SAVED_T / "nested_cv.csv")
    rp = nested(["repaired"], [0], "chkrep"); a = saved[(saved.arm == "repaired") & (saved.repeat == 0)].set_index(["model", "fold"]).auc; b = rp.set_index(["model", "fold"]).auc
    dmax = float((a - b.loc[a.index]).abs().max()); chk2b = dict(check=chk2b["check"], status="PASS" if dmax < 1e-9 else "FAIL", max_abs_diff=dmax); say(f"part 2 check: {chk2b}")
    ratio2 = float((saved.n / (len(D) - saved.n)).mean())
    ps = saved.pivot_table(index=["repeat", "fold"], columns=["arm", "model"], values="auc"); pn = NEW.pivot_table(index=["repeat", "fold"], columns=["arm", "model"], values="auc")
    rows = []
    for model in ("fwc_blend", "ref_lr"):
        for arm in ("fills_only", "zeros_only"):
            if ("as_published", model) in ps and (arm, model) in pn:
                rows.append(dict(contrast=f"{arm} - as_published ({model})", unit="fold", **corrected(pn[(arm, model)] - ps[("as_published", model)].loc[pn.index], ratio2)))
                rep_d = (pn[(arm, model)] - ps[("as_published", model)].loc[pn.index]).groupby(level=0).mean()
                rows[-1].update(repeat_level_mean=float(rep_d.mean()), repeat_level_lo=float(rep_d.mean() - st.t.ppf(0.975, len(rep_d) - 1) * rep_d.std(ddof=1) / np.sqrt(len(rep_d))) if len(rep_d) > 1 else np.nan,
                                repeat_level_hi=float(rep_d.mean() + st.t.ppf(0.975, len(rep_d) - 1) * rep_d.std(ddof=1) / np.sqrt(len(rep_d))) if len(rep_d) > 1 else np.nan)
    T2 = pd.DataFrame(rows)
T2.to_csv(OUTD / "fills_zeros_corrected_t.csv", index=False)
M2 = NEW.groupby(["arm", "model"])[["auc", "acc"]].mean().reset_index(); M2.to_csv(OUTD / "fills_zeros_means.csv", index=False)

# ===================== (3) attribution on the blend =====================
ARMS3 = ["as_published", "repaired"]
def perm_importance(dtr, ytr, deval, yeval, seed, rseed, iqr="train"):
    """one blend fit; the evaluation frame is the original rows followed by N_PERM permuted copies per predictor (test rows are only transformed, so rows do not interact)."""
    feats = list(deval.columns); n = len(deval); rng = np.random.default_rng(rseed); frames = [deval]
    for c in feats:
        for k in range(N_PERM):
            dp = deval.copy(); dp[c] = deval[c].values[rng.permutation(n)]; frames.append(dp)
    p, thr, _ = fwc_fit_predict(dtr, ytr, pd.concat(frames, ignore_index=True), seed, P["learners"], iqr=iqr)
    p0 = p[:n]; out, out_ll = {}, {}
    ll0 = log_loss(yeval, np.clip(p0, 1e-6, 1 - 1e-6), labels=[0, 1]) if len(np.unique(yeval)) > 1 else np.nan
    for j, c in enumerate(feats):
        blk = p[n + j * N_PERM * n: n + (j + 1) * N_PERM * n].reshape(N_PERM, n)
        out[c] = float(np.abs(blk - p0[None, :]).mean())
        out_ll[c] = float(np.mean([log_loss(yeval, np.clip(b_, 1e-6, 1 - 1e-6), labels=[0, 1]) for b_ in blk]) - ll0) if ll0 == ll0 else np.nan
    return out, out_ll
VARIANTS = {"recipe": "train", "no_outlier_filter": "none"}
def site_rows(arm, s, B, bi_list, variant="recipe"):
    """rows for one arm and hospital; bi_list holds the bootstrap samples (fixed before any fit)."""
    dX = arm_frame0(D, REP, arm); ii = np.where(site_all == s)[0]; rows = []
    ck = CKP / f"attr_{variant}_{arm}_{s}.csv"
    done = pd.read_csv(ck) if (ck.exists() and not LOCAL) else pd.DataFrame()
    have = set(done.rep.tolist()) if len(done) else set()
    rows = done.to_dict("records") if len(done) else []
    for b in range(B):
        if b in have: continue
        bi = bi_list[b]; rec = dict(variant=variant, arm=arm, kind="site_model", site=s, rep=b, status="ok", seconds=np.nan)
        t_ = time.time()
        if bi is None: rec["status"] = "skipped: one class in the bootstrap sample (same rule as B8)"
        else:
            try:
                imp, ill = perm_importance(dX.iloc[bi], y_all[bi], dX.iloc[ii], y_all[ii], b, 7000 + b, iqr=VARIANTS[variant])
                rec.update(imp); rec.update({f"ll_{k}": v for k, v in ill.items()})
            except Exception as e: rec["status"] = f"skipped: blend could not be fitted ({type(e).__name__}: {str(e)[:80]})"
        rec["seconds"] = time.time() - t_; rows.append(rec); pd.DataFrame(rows).to_csv(ck, index=False)
    return pd.DataFrame(rows)
# bootstrap samples: the same generator and order as block B8 (default_rng(3) per arm; hospitals in SITES order; shap_boot draws each)
BOOT = {}
for arm in ARMS3:
    rng = np.random.default_rng(3)
    for s in SITES:
        ii = np.where(site_all == s)[0]
        if len(ii) < 20: continue
        lst = []
        for b in range(B_DESIGN):
            bi = rng.choice(ii, len(ii), replace=True); lst.append(bi if len(np.unique(y_all[bi])) >= 2 else None)
        BOOT[(arm, s)] = lst
# timed small case: two draws per hospital in the first arm, then the number of refits is fixed for the whole part
fB = CKP / "attr_design.json"
if fB.exists() and not LOCAL: DES = json.loads(fB.read_text()); say(f"part 3: reused design {DES}")
else:
    t_ = time.time(); n_t = 0
    for variant in VARIANTS:
        for s in SITES:
            if (ARMS3[0], s) in BOOT: site_rows(ARMS3[0], s, min(2, B_DESIGN), BOOT[(ARMS3[0], s)], variant); n_t += min(2, B_DESIGN)
    per = (time.time() - t_) / max(n_t, 1); n_cells = len(BOOT) * len(VARIANTS)
    B_fit = B_DESIGN
    for cand in (B_DESIGN, 40, 30, 20, 10):
        if cand <= B_DESIGN and per * cand * n_cells <= BUDGET_S: B_fit = cand; break
    else: B_fit = min(B_DESIGN, 10)
    if os.environ.get("P13_ADDON_BOOT"): B_fit = min(B_DESIGN, int(os.environ["P13_ADDON_BOOT"]))
    DES = dict(seconds_per_refit_timed=per, timed_refits=n_t, cells=n_cells, budget_s=BUDGET_S, refits_design=B_DESIGN, refits_used=B_fit, n_perm=N_PERM,
               estimated_total_s=per * B_fit * n_cells, reduced=B_fit < B_DESIGN)
    fB.write_text(json.dumps(DES, indent=1)); say(f"part 3 design: {DES}")
B_USE = int(DES["refits_used"])
parts = []
for arm in ARMS3:
    for variant in VARIANTS:
        for s in SITES:
            if (arm, s) in BOOT: parts.append(site_rows(arm, s, B_USE, BOOT[(arm, s)], variant)); say(f"part 3: {variant} {arm} {s} done ({B_USE} draws)")
    # pooled blend, attributed per hospital
    ckp_ = CKP / f"attr_pooled_{arm}.csv"
    if ckp_.exists() and not LOCAL: parts.append(pd.read_csv(ckp_))
    else:
        dX = arm_frame0(D, REP, arm); rows = []
        for s in SITES:
            ii = np.where(site_all == s)[0]
            if len(ii) < 5: continue
            imp, ill = perm_importance(dX, y_all, dX.iloc[ii], y_all[ii], 0, 9000)
            rows.append(dict(variant="recipe", arm=arm, kind="pooled_model", site=s, rep=0, status="ok (fitted on all rows: in-sample attribution)", **imp, **{f"ll_{k}": v for k, v in ill.items()}))
        pd.DataFrame(rows).to_csv(ckp_, index=False); parts.append(pd.DataFrame(rows)); say(f"part 3: pooled blend {arm} done")
ATT = pd.concat(parts, ignore_index=True); ATT = ATT[(ATT.kind != "site_model") | (ATT.rep < B_USE)]
ATT.to_csv(OUTD / "blend_attribution.csv", index=False)
feats11 = [c for c in arm_frame0(D, REP, "as_published").columns]
stab = []
okA = ATT[(ATT.kind == "site_model") & (ATT.status == "ok")]
for (variant, arm), gdf in okA.groupby(["variant", "arm"]):
    feats = [c for c in feats11 if c in gdf and gdf[c].notna().all()]
    V = {(r.site, int(r.rep)): r[feats].values.astype(float) for _, r in gdf.iterrows()}
    sites_ = sorted(set(k[0] for k in V)); top3 = lambda v: set(np.argsort(-v)[:3])
    for i, a in enumerate(sites_):                                   # same pairing rules as block B8
        ra = sorted(r for s_, r in V if s_ == a)
        for x in range(len(ra)):
            for z in range(x + 1, len(ra)):
                va, vb = V[(a, ra[x])], V[(a, ra[z])]; stab.append(dict(variant=variant, arm=arm, kind="within", pair=f"{a}|{a}", rho=st.spearmanr(va, vb)[0], tau=st.kendalltau(va, vb)[0], top3_jaccard=len(top3(va) & top3(vb)) / len(top3(va) | top3(vb))))
        for b_ in sites_[i + 1:]:
            rb = sorted(r for s_, r in V if s_ == b_)
            for x in range(min(len(ra), len(rb))):
                va, vb = V[(a, ra[x])], V[(b_, rb[x])]; stab.append(dict(variant=variant, arm=arm, kind="between", pair=f"{a}|{b_}", rho=st.spearmanr(va, vb)[0], tau=st.kendalltau(va, vb)[0], top3_jaccard=len(top3(va) & top3(vb)) / len(top3(va) | top3(vb))))
STAB = pd.DataFrame(stab); STAB.to_csv(OUTD / "blend_attribution_stability.csv", index=False)
H5 = []; SUM3 = pd.DataFrame(); TOP = []
if len(STAB):
    SUM3 = STAB.groupby(["variant", "arm", "kind", "pair"])[["rho", "tau", "top3_jaccard"]].median().reset_index(); SUM3["n_pairs"] = STAB.groupby(["variant", "arm", "kind", "pair"]).rho.size().values
    for (variant, arm), gs in STAB.groupby(["variant", "arm"]):
        floor = float(gs[gs.kind == "within"].rho.quantile(0.05)); bm = gs[gs.kind == "between"].groupby("pair").rho.median()
        H5.append(dict(variant=variant, arm=arm, hospitals=int(gs[gs.kind == "within"].pair.nunique()), within_5th_percentile=floor, within_median_min=float(gs[gs.kind == "within"].groupby("pair").rho.median().min()), within_median_max=float(gs[gs.kind == "within"].groupby("pair").rho.median().max()),
                       between_median_min=float(bm.min()), between_median_max=float(bm.max()), pairs=int(len(bm)), pairs_below_0p7=int((bm < 0.7).sum()), pairs_below_floor=int((bm < floor).sum()),
                       pairs_below_0p7_and_floor=int(((bm < 0.7) & (bm < floor)).sum())))
    for (variant, arm, s), gdf in okA.groupby(["variant", "arm", "site"]):
        mv = gdf[[c for c in feats11 if c in gdf and gdf[c].notna().all()]].mean().sort_values(ascending=False); TOP.append(dict(variant=variant, arm=arm, site=s, n_refits=len(gdf), top1=mv.index[0], v1=mv.iloc[0], top2=mv.index[1], v2=mv.iloc[1], top3=mv.index[2], v3=mv.iloc[2]))
SUM3.to_csv(OUTD / "blend_attribution_summary.csv", index=False); H5 = pd.DataFrame(H5); H5.to_csv(OUTD / "blend_attribution_h5.csv", index=False)
TOP = pd.DataFrame(TOP); TOP.to_csv(OUTD / "blend_attribution_top3.csv", index=False)
SK = ATT[ATT.kind == "site_model"].assign(ok=lambda d: d.status.eq("ok")).groupby(["variant", "arm", "site"]).ok.agg(["sum", "size"]).reset_index().rename(columns={"sum": "refits_ok", "size": "draws"})
SK["first_skip_reason"] = [next(iter(ATT[(ATT.kind == "site_model") & (ATT.variant == r.variant) & (ATT.arm == r.arm) & (ATT.site == r.site) & (ATT.status != "ok")].status.tolist()), "") for r in SK.itertuples()]
SK.to_csv(OUTD / "blend_attribution_counts.csv", index=False)

# ===================== audit text =====================
def md(df, nd=4):
    if df is None or len(df) == 0: return "_none_"
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f": d[c] = d[c].round(nd)
    return "| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n" + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in d.values.tolist())
CH = pd.DataFrame([chk1, chk2, chk2b]); CH.to_csv(OUTD / "addon_checks.csv", index=False)
txt = ["# P13 ADD-ON audit (exploratory; added after the results were seen; disclosed)" + ("  **LOCAL_DUMMY: synthetic plumbing test. No number here is a result.**" if LOCAL else ""),
       f"mode {MODE}, model version {MODEL_VERSION}, scikit-learn {sklearn.__version__}, runtime {time.time()-T0:.0f} s. Same seeds, splits, folds, learners and code as the FULL run.", "",
       "## Reproducibility checks", md(CH, 12), "",
       "## 1. Logistic reference, random split (30 seeds, cut 0.5)", md(S1), "", "Blend minus logistic on the same test rows per seed (blend values from the saved protocol table):", md(C1 if fp.exists() else None), "",
       f"## 2. fills_only and zeros_only, fold level ({src2})", md(M2), "", "Corrected resampled t intervals against the saved as_published arm (AUC):", md(T2), "",
       "## 3. Attribution on the blend (permutation measure; not SHAP, not the surrogate)",
       f"Design: {json.dumps(DES)}", "Differences from block B8: the model is the 11-learner blend refitted per bootstrap sample (B8: gradient boosting on the 11 predictors); the measure is the mean absolute change of the predicted probability when one raw predictor is permuted within the hospital (B8: mean absolute TreeSHAP value); refits per hospital as stated in the design line (B8: 50). Variant 'recipe' keeps the outlier filter of the recipe; variant 'no_outlier_filter' drops it so that a hospital with no usable cholesterol value can be fitted.",
       "", "Draws and usable refits:", md(SK), "", "Spearman agreement (median over pairs):", md(SUM3), "", "Gate H5 reading on the blend:", md(H5), "", "Three leading predictors per hospital (mean over refits):", md(TOP)]
(OUTD.parent / "ADDON_AUDIT.md").write_text("\n".join(txt), encoding="utf-8")
(OUTD.parent / "addon_log.txt").write_text("\n".join(LOG), encoding="utf-8")
expected = [OUTD / n for n in ("lr_random_split.csv", "lr_random_split_summary.csv", "nested_cv_fills_zeros.csv", "fills_zeros_corrected_t.csv", "fills_zeros_means.csv", "blend_attribution.csv",
                               "blend_attribution_stability.csv", "blend_attribution_summary.csv", "blend_attribution_h5.csv", "blend_attribution_top3.csv", "blend_attribution_counts.csv", "addon_checks.csv")] + [OUTD.parent / "ADDON_AUDIT.md"]
miss = [str(p_) for p_ in expected if not p_.exists()]
say(f"total runtime {time.time()-T0:.0f} s")
print("missing outputs:", "none" if not miss else miss)
