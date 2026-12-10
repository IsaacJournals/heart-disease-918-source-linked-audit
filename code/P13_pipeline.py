# %% [markdown]
# # Paper 13 — How much of a published Kaggle-918 heart-disease result is leakage, hospital mix and data-entry shortcut? Source-linked meta-audit of FWC-TabXAI++ with leave-one-hospital-out calibration transport
#
# **REFRAMED after red-team review — approved by the user 12 Nov 2026 (primary headline).** The Kaggle card already states that the 918 rows merge Cleveland, Hungarian, Switzerland, VA Long Beach and Statlog, and leave-one-site-out analyses of the four UCI cohorts exist (Jin & Zhao 2024; Gedik 2026 Sci Rep; Aliyu et al. 2026 preprint; Takada et al. 2021 internal–external CV; Abolghasemi & Salehi 2026 Zenodo provenance audit of the 1,190-row parent). The contribution is therefore not "finding" the hospitals but linking each Kaggle-918 row to its documented UCI source row and using that link to audit a published Kaggle-918 result.
#
# **Question.** FWC-TabXAI++ (Discover Artificial Intelligence 6:1642, 2026, doi:10.1007/s44163-026-02360-3) reports 91.07% accuracy / AUC 0.940 on the 918-row table with IQR outlier removal before the split, MI top-k ≤ 60 on pairwise interaction features, an 11-learner Dirichlet blend and one 168-row test set. Decomposition: reported → base-style recipe → leakage-safe → unseen hospital → without the cholesterol-zero / filled-cell channels; plus whether the unseen-hospital miscalibration is a prevalence shift (intercept) or a case-mix shift (slope) and how many local patients each recalibration needs.
#
# **Hypotheses (approved Stage 1 design, revised per red-team MUST-FIX; gates provisional until PHASE0, changes in GATE_CHANGELOG).**
# - H1 (site Δ): random-split (out-of-fold nested CV) AUC minus leave-one-site-out AUC ≥ 0.05 with CI > 0 at ≥ 2 hospitals; AUC is gated only at hospitals with ≥ 20 negatives and ≥ 20 positives (Switzerland is reported by calibration and net benefit).
# - H2 (headline part, calibration transport): ≥ 2 unseen hospitals have |slope − 1| ≥ 0.3 or |CITL| ≥ 0.1, and at ≥ 1 hospital the case-mix (slope) share of the recalibratable excess log loss is ≥ 30% with n = 40 logistic recalibration beating intercept-only (paired CI) — i.e. the error is not just prevalence arithmetic.
# - H3 (shortcut Δ, replaces "zero codes predict site", which passes by construction): dropping cholesterol (the zero-code channel) changes leave-one-site-out AUC by ≥ 0.03 with CI excluding 0 at ≥ 1 AUC-eligible hospital (PARTIAL: Brier difference with CI excluding 0 at a non-eligible hospital).
# - H4 (leakage Δ): the base-style recipe (global IQR removal + global MI + one split) exceeds the leakage-safe split in accuracy by ≥ 0.02 (paired CI > 0); also reported under LOSO.
# - H5 (explanation transport): between-hospital Spearman ρ of global TreeSHAP importance < 0.7 for ≥ 1 pair AND below the within-hospital bootstrap 5th percentile.
# - Audit A1 (linkage): ≥ 95% of rows link to exactly one hospital, ≤ 2% ambiguous; one-to-many links, source rows never linked (272 expected removals; the 2 non-Statlog ones identified), Statlog ⊂ Cleveland check. Audit A2: as-published vs repaired table AUC gap under nested CV.
#
# **Novelty-to-evidence matrix.** Meta-audit (headline) → tables/meta_audit_stages.csv, tables/meta_audit_decomposition.csv; N1/A1 → tables/linkage_summary.csv, tables/linkage_audit.csv, data_audit/linkage.csv, data_audit/source_rows_linkage.csv; H1 → tables/site_gap.csv, tables/loso_bootstrap.csv, tables/site_profile.csv; N3/H2 → tables/recal_decomposition.csv, tables/recalibration.csv, tables/recal_summary.csv; N2/H3/A2 → tables/shortcut_transport.csv, tables/shortcut_audit.csv, tables/source_absent_cells.csv, tables/site_predictability.csv, tables/arm_tests.csv; A0/H4 → tables/protocol_inflation.csv, tables/protocol_tests.csv, tables/nested_cv.csv; N4/H5 → tables/shap_importance.csv, tables/shap_stability.csv.
#
# **Baselines.** FWC-TabXAI++ re-implementation (zero → train mean of non-zero values, 1.5×IQR filter, one-hot + standardise, pairwise products, MI top-k ≤ 60, 11-learner Dirichlet blend, validation-tuned threshold, refit on train+validation); plain logistic regression on the 11 clinical variables (reference); gradient boosting (TreeSHAP surrogate, the blend is not a tree model).
#
# **Threats to validity.** Switzerland has ≈ 8 non-disease rows (wide CIs, AUC flagged); Statlog rows duplicate Cleveland patients (mapped to Cleveland); the base paper does not state its exact k, blend members, weights or repeat count (choices documented in CONFIG); source-absent cells cannot be recovered, only set to missing; all sites are 1980s angiography cohorts (no modern external site).
#
# > **Reproducibility warning.** SMOKE_TEST and PHASE0 outputs are NOT FOR PUBLICATION. Only FULL_PAPER_RUN on real data may fill manuscript tables. Run on the Google account recorded in CONFIG. CPU-only notebook (a GPU runtime is not needed).

# %%
# ===================== CONFIG (edit MODE only) =====================
import os as _os
MODE = _os.environ.get("P13_MODE", "STANDARD_RUN")      # "PHASE0" | "SMOKE_TEST" | "STANDARD_RUN" | "FULL_PAPER_RUN"
RUN_ACCOUNT = ""
DATASETS_CONFIRMED = {"date": "2026-11-12", "by": "user (per coordinator brief, 09:30 IST update)", "datasets": [
    "Kaggle fedesoriano/heart-failure-prediction heart.csv (918 rows; Kaggle licence field: 'Database: Open Database, Contents: (c) Original Authors')",
    "UCI Heart Disease id 45 processed.{cleveland,hungarian,switzerland,va}.data (CC BY 4.0, doi:10.24432/C52P4X)",
    "UCI Statlog (Heart) id 145 heart.dat (CC BY 4.0, doi:10.24432/C57303)"]}
USE_DRIVE = True
P13_FOLDER = "/content/drive/MyDrive/MI10_P13"
MODEL_VERSION = "p13-v1.1"
ALL_LEARNERS = ["LR", "SVM_RBF", "SVM_LIN", "KNN", "DT", "RF", "ET", "GB", "ADA", "GNB", "MLP"]   # 11 learners (base names 11 baselines)
PROFILES = {
    "PHASE0":         dict(repeats=2, outer=5, seeds=[0, 1], learners=["LR", "RF", "GB", "GNB", "KNN"], n_trees=200, blend_cand=500,
                           proto_seeds=list(range(6)), recal_n=[0, 10, 20, 40, 80], recal_reps=30, va_reps=10, boot=300, shap_boot=10, arms=["as_published", "repaired", "chol_dropped", "missing_indicator"]),
    "SMOKE_TEST":     dict(repeats=1, outer=3, seeds=[0], learners=["LR", "RF", "GNB"], n_trees=30, blend_cand=100,
                           proto_seeds=[0, 1], recal_n=[0, 20], recal_reps=5, va_reps=3, boot=50, shap_boot=4, arms=["as_published", "repaired", "chol_dropped"]),
    "STANDARD_RUN":   dict(repeats=3, outer=5, seeds=[0, 1, 2], learners=["LR", "SVM_RBF", "KNN", "DT", "RF", "GB", "GNB", "MLP"], n_trees=300, blend_cand=1000,
                           proto_seeds=list(range(10)), recal_n=[0, 10, 20, 40, 80], recal_reps=100, va_reps=30, boot=1000, shap_boot=20, arms=["as_published", "repaired", "chol_dropped", "missing_indicator"]),
    "FULL_PAPER_RUN": dict(repeats=10, outer=5, seeds=[0, 1, 2, 3, 4], learners=ALL_LEARNERS, n_trees=500, blend_cand=2000,
                           proto_seeds=list(range(30)), recal_n=[0, 5, 10, 20, 40, 80, 120], recal_reps=200, va_reps=50, boot=2000, shap_boot=50, arms=["as_published", "repaired", "chol_dropped", "missing_indicator"]),
}
P = PROFILES[MODE]
K_MAX = 60                     # base: MI top-k capped at 60
HOLDOUT = 168 / 918            # base: 534/134/168 split
VAL_FRAC = 134 / (534 + 134)
RECAL_N_GATE = 40
MIN_NEG_AUC = 20               # red-team MUST-FIX 3: no AUC gate at a held-out hospital with fewer negatives (calibration / net benefit there instead)
GATES = dict(H1_DROP_MIN=0.05, H1_MIN_SITES=2, H2_SLOPE_DEV=0.3, H2_CITL_MIN=0.1, H2_MIN_SITES=2, H2_SLOPE_SHARE_MIN=0.3, H3_DAUC_MIN=0.03,
             H4_INFL_MIN=0.02, H4_BASE_REPORTED_ACC=0.9107, H5_RHO_MAX=0.7, H5_NOISE_Q=0.05, A1_UNIQUE_MIN=0.95, A1_AMBIG_MAX=0.02, A2_GAP_MIN=0.02, ALPHA_FAMILY=0.05)
GATE_CHANGELOG = [("2026-11-12", "design (Stage 1) by Paper 13 agent", "design", "provisional gates; PHASE0 pending"),
                  ("2026-11-12", "red-team MUST-FIX 2-4", "H3 replaced (falsifiable shortcut-transport test); AUC gated only at hospitals with >= 20 negatives; H2 split into prevalence vs case-mix", "provisional; PHASE0 pending")]

# %%
# ===================== SETUP =====================
import os, sys, json, time, zipfile, shutil, io, re, random, subprocess, platform, warnings, urllib.request
from pathlib import Path
warnings.filterwarnings("ignore")
IN_COLAB = ("google.colab" in sys.modules) or os.environ.get("P13_IN_COLAB") == "1"
LOCAL_DUMMY = os.environ.get("P13_LOCAL_DUMMY") == "1"
if LOCAL_DUMMY:
    MODE = os.environ.get("P13_DUMMY_MODE", "SMOKE_TEST"); P = PROFILES[MODE]; USE_DRIVE = False
def _pip(pkgs): subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + pkgs, check=False)
if IN_COLAB: _pip(["kagglehub>=0.4.1", "shap", "statsmodels"])
import numpy as np, pandas as pd
import scipy.stats as st
import sklearn
from sklearn.model_selection import StratifiedKFold, StratifiedShuffleSplit, cross_val_predict
from sklearn.metrics import roc_auc_score, accuracy_score, f1_score, balanced_accuracy_score, brier_score_loss, log_loss
from sklearn.feature_selection import mutual_info_classif
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, GradientBoostingClassifier, AdaBoostClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from statsmodels.stats.multitest import multipletests
import shap
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def set_seed(s): random.seed(s); np.random.seed(s)
set_seed(0)
print(f"MODE={MODE} | sklearn={sklearn.__version__} | shap={shap.__version__} | CPU-only")
print("Manuscript eligibility:", "ELIGIBLE (if all gates PASS)" if MODE == "FULL_PAPER_RUN" and not LOCAL_DUMMY else "NOT FOR PUBLICATION")

# %%
# ===================== DRIVE / DIRECTORIES =====================
if IN_COLAB and USE_DRIVE:
    if not os.path.exists("/content/drive/MyDrive"):
        from google.colab import drive; drive.mount("/content/drive")
    ROOT = Path(P13_FOLDER)
else:
    ROOT = Path("./MI10_P13_local")
DATA = Path("/content/p13_data") if IN_COLAB else ROOT / "data"
OUT = ROOT / "project_outputs"
SUB = {k: OUT / k for k in ["config", "data_audit", "checkpoints", "predictions", "tables", "figures", "models", "logs"]}
for p_ in [DATA, *SUB.values()]: p_.mkdir(parents=True, exist_ok=True)
lock = ROOT / f"RUN_LOCK_{MODE}.txt"
if lock.exists() and (time.time() - lock.stat().st_mtime) < 600: print("WARNING: another session wrote here in the last 10 min. Run one notebook at a time.")
lock.write_text(time.ctime())
print(f"outputs: {OUT} | free {shutil.disk_usage(str(ROOT)).free/1e9:.1f} GB")
print({"PHASE0": "Est. ~15-25 min (CPU)", "SMOKE_TEST": "Est. ~5 min (CPU)", "STANDARD_RUN": "Est. ~40-60 min (CPU)", "FULL_PAPER_RUN": "Est. ~2-3 h (CPU; finished blocks are reused after a disconnect)"}[MODE])
def save_csv(df, path): df.to_csv(path, index=False); print(f"saved {path} shape={df.shape}")
def save_text(txt, path): Path(path).write_text(txt, encoding="utf-8"); print(f"saved {path}")
STATUS = ROOT / "P13_STATUS.md"
def status(msg):
    line = f"- {time.strftime('%Y-%m-%d %H:%M:%S')} | {MODE} | {msg}"; print(line, flush=True)
    for _k in range(3):
        try:
            with open(STATUS, "a") as f: f.write(line + "\n")
            break
        except OSError: time.sleep(2)
def cached(name, fn):
    """resumable block: a finished table is stored under predictions/ with MODE + MODEL_VERSION in its name and reused after a disconnect."""
    f = SUB["predictions"] / f"{name}_{MODE}_{MODEL_VERSION}.parquet"
    if f.exists() and not LOCAL_DUMMY: status(f"{name}: reused {f.name}"); return pd.read_parquet(f)
    df = fn(); df.to_parquet(f); return df
status("START"); TIMES = {}

# %% [markdown]
# ## B1 · Downloads: Kaggle 918 (kagglehub, secret never printed), UCI processed files (zip → legacy URLs → raw 76-attribute files), Statlog

# %%
_tb = time.time()
def kaggle_auth():
    if IN_COLAB:
        try:
            from google.colab import userdata
            for name in ["KAGGLE_API_TOKEN", "KAGGLE_USERNAME", "KAGGLE_KEY"]:
                try:
                    v = userdata.get(name)
                    if v: os.environ[name] = v.strip()
                except Exception: pass
        except Exception: pass
    ok = bool(os.environ.get("KAGGLE_API_TOKEN") or (os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY")))
    print("Kaggle auth", "found (value not printed)" if ok else "missing: anonymous kagglehub download of the public dataset is attempted"); return ok
def http_get(url, out, retries=4):
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 research-notebook"})
            with urllib.request.urlopen(req, timeout=120) as r, open(out, "wb") as f:
                first = r.read(1 << 16)
                if first[:15].lower().startswith(b"<!doctype html") or first[:6].lower().startswith(b"<html"): raise RuntimeError("HTML returned instead of data")
                f.write(first); shutil.copyfileobj(r, f)
            return out
        except Exception as e: print(f"  retry {k+1}/{retries}: {type(e).__name__}: {e}"); time.sleep(2 ** k)
    raise RuntimeError(f"Download failed: {url}")
UCI_COLS = ["age", "sex", "cp", "trestbps", "chol", "fbs", "restecg", "thalach", "exang", "oldpeak", "slope", "ca", "thal", "num"]
UCI_ZIP = "https://archive.ics.uci.edu/static/public/45/heart+disease.zip"
UCI_LEGACY = "https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/"
STATLOG_ZIP = "https://archive.ics.uci.edu/static/public/145/statlog+heart.zip"
STATLOG_LEGACY = "https://archive.ics.uci.edu/ml/machine-learning-databases/statlog/heart/heart.dat"
SITES = ["cleveland", "hungarian", "switzerland", "va"]
RAW_IDX = [2, 3, 8, 9, 11, 15, 18, 31, 37, 39, 40, 43, 50, 57]      # 0-based positions of the 14 attributes in the 76-attribute raw files
def parse_processed(text):
    rows = [l.strip().split(",") for l in text.strip().splitlines() if l.strip()]
    df = pd.DataFrame(rows, columns=UCI_COLS).replace("?", np.nan)
    return df.apply(pd.to_numeric, errors="coerce")
def parse_raw76(text):
    toks = re.split(r"\s+", text.strip()); recs, cur = [], []
    for t in toks:
        cur.append(t)
        if t == "name": recs.append(cur); cur = []
    rows = [[float(r[i]) if r[i] not in ("-9", "-9.0") else np.nan for i in RAW_IDX] for r in recs if len(r) >= 76]
    return pd.DataFrame(rows, columns=UCI_COLS)

# ---------- LOCAL_DUMMY synthetic generator (same columns and the same artefacts as the real files; numbers are meaningless) ----------
def make_dummy(dest):
    rng = np.random.default_rng(13); site_n = dict(cleveland=60, hungarian=50, switzerland=30, va=40); out = {}
    for s, n in site_n.items():
        prev = dict(cleveland=0.45, hungarian=0.36, switzerland=0.9, va=0.75)[s]; y = (rng.random(n) < prev).astype(int)
        d = pd.DataFrame(dict(age=rng.integers(30, 77, n), sex=(rng.random(n) < 0.75).astype(int), cp=np.where(y == 1, rng.choice([1, 2, 3, 4], n, p=[.05, .1, .15, .7]), rng.choice([1, 2, 3, 4], n, p=[.1, .35, .35, .2])),
                              trestbps=rng.integers(100, 170, n), chol=rng.integers(150, 330, n), fbs=(rng.random(n) < 0.15).astype(int), restecg=rng.choice([0, 1, 2], n, p=[.6, .2, .2]),
                              thalach=np.where(y == 1, rng.integers(90, 160, n), rng.integers(120, 195, n)), exang=np.where(y == 1, rng.random(n) < .55, rng.random(n) < .15).astype(int),
                              oldpeak=np.round(np.where(y == 1, rng.gamma(2, .7, n), rng.gamma(1, .4, n)), 1), slope=np.where(y == 1, rng.choice([1, 2, 3], n, p=[.25, .65, .1]), rng.choice([1, 2, 3], n, p=[.7, .25, .05])),
                              ca=rng.integers(0, 4, n).astype(float), thal=rng.choice([3, 6, 7], n).astype(float), num=y * rng.integers(1, 5, n))).astype(float)
        if s == "switzerland": d["chol"] = 0.0; d.loc[rng.random(n) < .5, "slope"] = np.nan; d.loc[rng.random(n) < .4, "fbs"] = np.nan
        if s == "va": d.loc[rng.random(n) < .3, "chol"] = np.nan; d.loc[rng.random(n) < .5, "slope"] = np.nan; d.loc[rng.random(n) < .1, "exang"] = np.nan
        if s == "hungarian": d.loc[rng.random(n) < .6, "slope"] = np.nan; d.loc[rng.random(n) < .05, "chol"] = np.nan; d[["ca", "thal"]] = np.nan
        out[s] = d
    stat = out["cleveland"].sample(25, random_state=1).copy(); stat["num"] = np.where(stat.num > 0, 2, 1); stat = stat.rename(columns={"num": "cls"})
    # Kaggle-like table: concat, codes mapped, source-absent cells filled as a function of the label (the documented defect), chol/BP missing -> 0, exact duplicates dropped
    allr = pd.concat([out[s] for s in SITES] + [stat.rename(columns={"cls": "num"}).assign(num=lambda d: (d.num == 2).astype(int))], ignore_index=True)
    hd = (allr.num > 0).astype(int)
    allr.loc[allr.slope.isna(), "slope"] = np.where(hd[allr.slope.isna()] == 1, 2, 1); allr.loc[allr.fbs.isna(), "fbs"] = 0
    allr.loc[allr.exang.isna(), "exang"] = hd[allr.exang.isna()]; allr["chol"] = allr.chol.fillna(0)
    k = uci_to_kaggle(allr).drop_duplicates().reset_index(drop=True)
    k.loc[3, "Oldpeak"] = k.loc[3, "Oldpeak"] + 0.5                       # one perturbed row (tier-2 path)
    k = pd.concat([k, k.iloc[[0]].assign(Age=99, MaxHR=77)], ignore_index=True)   # one row without a source (unmatched path)
    dest.mkdir(parents=True, exist_ok=True); k.to_csv(dest / "heart.csv", index=False)
    for s in SITES: out[s].to_csv(dest / f"processed.{s}.data", header=False, index=False, na_rep="?")
    stat.to_csv(dest / "heart.dat", header=False, index=False, sep=" ")
    return dest
def uci_to_kaggle(d):
    """UCI coding -> Kaggle coding (Sex M/F, ChestPainType TA/ATA/NAP/ASY, RestingECG Normal/ST/LVH, ExerciseAngina Y/N, ST_Slope Up/Flat/Down, HeartDisease num>0)."""
    m = lambda s, mp: s.map(lambda v: mp.get(v, np.nan) if pd.notna(v) else np.nan)
    return pd.DataFrame(dict(Age=d.age, Sex=m(d.sex, {1: "M", 0: "F"}), ChestPainType=m(d.cp, {1: "TA", 2: "ATA", 3: "NAP", 4: "ASY"}), RestingBP=d.trestbps,
                             Cholesterol=d.chol, FastingBS=d.fbs, RestingECG=m(d.restecg, {0: "Normal", 1: "ST", 2: "LVH"}), MaxHR=d.thalach,
                             ExerciseAngina=m(d.exang, {1: "Y", 0: "N"}), Oldpeak=d.oldpeak, ST_Slope=m(d.slope, {1: "Up", 2: "Flat", 3: "Down"}),
                             HeartDisease=(d.num > 0).astype(int)))
def get_data():
    dest = DATA / "raw"
    if LOCAL_DUMMY:
        make_dummy(dest); kag = pd.read_csv(dest / "heart.csv")
        uci = {s: parse_processed((dest / f"processed.{s}.data").read_text()) for s in SITES}
        stat = pd.read_csv(dest / "heart.dat", sep=r"\s+", header=None); src = {"kaggle": "dummy", "uci": "dummy", "statlog": "dummy"}
    else:
        dest.mkdir(parents=True, exist_ok=True); src = {}
        # Kaggle 918
        kag = None
        try:
            import kagglehub; pth = Path(kagglehub.dataset_download("fedesoriano/heart-failure-prediction"))
            f = next(pth.rglob("heart.csv")); kag = pd.read_csv(f); src["kaggle"] = f"kagglehub fedesoriano/heart-failure-prediction -> {f.name} ({len(kag)} rows)"
        except Exception as e: status(f"Kaggle 918 download failed ({type(e).__name__}: {str(e)[:120]})")
        # UCI four sites
        uci = {}
        try:
            z = dest / "uci45.zip"
            if not z.exists(): http_get(UCI_ZIP, z)
            with zipfile.ZipFile(z) as zf:
                names = zf.namelist()
                for s in SITES:
                    nm = next((n for n in names if n.endswith(f"processed.{s}.data")), None)
                    if nm: uci[s] = parse_processed(zf.read(nm).decode("latin-1"))
                    else:
                        nm = next((n for n in names if n.endswith({"va": "long-beach-va.data"}.get(s, f"{s}.data")) and "processed" not in n and "new" not in n), None)
                        if nm: uci[s] = parse_raw76(zf.read(nm).decode("latin-1")); src[f"uci_{s}"] = f"zip raw file {nm} (76-attribute parser)"
            src["uci"] = f"{UCI_ZIP} ({len(names)} files in zip)"
        except Exception as e: status(f"UCI zip failed ({type(e).__name__}: {str(e)[:120]}); trying legacy URLs")
        for s in SITES:
            if s in uci: continue
            try:
                f = dest / f"processed.{s}.data"
                if not f.exists(): http_get(UCI_LEGACY + f"processed.{s}.data", f)
                uci[s] = parse_processed(f.read_text(encoding="latin-1")); src[f"uci_{s}"] = UCI_LEGACY + f"processed.{s}.data"
            except Exception as e: status(f"UCI {s} legacy failed ({type(e).__name__})")
        # Statlog
        stat = None
        try:
            z = dest / "statlog145.zip"
            if not z.exists(): http_get(STATLOG_ZIP, z)
            with zipfile.ZipFile(z) as zf:
                nm = next(n for n in zf.namelist() if n.endswith("heart.dat")); stat = pd.read_csv(io.BytesIO(zf.read(nm)), sep=r"\s+", header=None)
            src["statlog"] = STATLOG_ZIP
        except Exception:
            try:
                f = dest / "heart.dat"
                if not f.exists(): http_get(STATLOG_LEGACY, f)
                stat = pd.read_csv(f, sep=r"\s+", header=None); src["statlog"] = STATLOG_LEGACY
            except Exception as e: status(f"Statlog download failed ({type(e).__name__})")
    return kag, uci, stat, src
KAGGLE_OK = False if LOCAL_DUMMY else kaggle_auth()
KAG, UCI, STAT, SRC = get_data()
missing_req = ([] if KAG is not None else ["Kaggle 918"]) + [f"UCI {s}" for s in SITES if s not in UCI]
if missing_req:
    msg = f"Required dataset(s) missing: {missing_req}. Fix: add the Kaggle secret (KAGGLE_API_TOKEN) or re-run when archive.ics.uci.edu is reachable."
    if MODE == "FULL_PAPER_RUN" and not LOCAL_DUMMY: raise RuntimeError(msg + " Stopping early so the job can be re-queued.")
    raise RuntimeError(msg)
KAG = KAG[["Age", "Sex", "ChestPainType", "RestingBP", "Cholesterol", "FastingBS", "RestingECG", "MaxHR", "ExerciseAngina", "Oldpeak", "ST_Slope", "HeartDisease"]].reset_index(drop=True)
SRCDF = pd.concat([uci_to_kaggle(UCI[s]).assign(site=s, src_row=np.arange(len(UCI[s]))) for s in SITES], ignore_index=True)
if STAT is not None:
    sd = STAT.iloc[:, :14].copy(); sd.columns = UCI_COLS[:13] + ["cls"]; sd["num"] = (sd.cls == 2).astype(int)
    SRCDF = pd.concat([SRCDF, uci_to_kaggle(sd).assign(site="statlog", src_row=np.arange(len(sd)))], ignore_index=True)
prov = ["# DATA_PROVENANCE (Paper 13)", f"run {time.ctime()} | mode {MODE} | account {RUN_ACCOUNT} | LOCAL_DUMMY={LOCAL_DUMMY}",
        *[f"- {k}: {v}" for k, v in SRC.items()],
        "Kaggle fedesoriano/heart-failure-prediction: Kaggle API licence field 'Database: Open Database, Contents: (c) Original Authors' (v1, 2021-09-10); cite Soriano F. (2021).",
        "UCI Heart Disease (id 45): CC BY 4.0, doi:10.24432/C52P4X; cite Janosi, Steinbrunn, Pfisterer, Detrano (1989).",
        "UCI Statlog (Heart) (id 145): CC BY 4.0, doi:10.24432/C57303.",
        f"rows: Kaggle {len(KAG)}; UCI " + ", ".join(f"{s} {len(UCI[s])}" for s in SITES) + f"; Statlog {0 if STAT is None else len(STAT)}"]
save_text("\n".join(prov), SUB["data_audit"] / "DATA_PROVENANCE.md")
status(f"data: Kaggle {len(KAG)} rows; sources {SRCDF.site.value_counts().to_dict()}")
TIMES["B1_data"] = time.time() - _tb

# %% [markdown]
# ## B2 · Record linkage (N1/H1): every Kaggle row against every source row; tiers by number of disagreeing fields; hospital = site of the best tier (Statlog → Cleveland); source-absent cells and their dependence on the label

# %%
_tb = time.time()
FIELDS = ["Age", "Sex", "ChestPainType", "RestingBP", "Cholesterol", "FastingBS", "RestingECG", "MaxHR", "ExerciseAngina", "Oldpeak", "ST_Slope", "HeartDisease"]
CODES = {"Sex": ["F", "M"], "ChestPainType": ["TA", "ATA", "NAP", "ASY"], "RestingECG": ["Normal", "ST", "LVH"], "ExerciseAngina": ["N", "Y"], "ST_Slope": ["Up", "Flat", "Down"]}
def to_num(df, zero_missing=True):
    a = np.full((len(df), len(FIELDS)), np.nan)
    for j, c in enumerate(FIELDS):
        v = df[c]
        if c in CODES: a[:, j] = v.map({k: i for i, k in enumerate(CODES[c])}).astype(float).values
        else: a[:, j] = pd.to_numeric(v, errors="coerce").astype(float).values
        if zero_missing and c in ("Cholesterol", "RestingBP"): a[a[:, j] == 0, j] = np.nan    # 0 = missing in both Kaggle and the Switzerland/VA source files
    return a
Kn, Sn = to_num(KAG), to_num(SRCDF)
TOL = np.array([0.5 if f != "Oldpeak" else 0.051 for f in FIELDS])
mism = np.zeros((len(Kn), len(Sn)), np.int16); wild = np.zeros((len(Kn), len(Sn)), np.int16)
for j in range(len(FIELDS)):
    kc, sc = Kn[:, j][:, None], Sn[:, j][None, :]; kn_, sn_ = np.isnan(kc), np.isnan(sc)
    mism += ((~kn_ & ~sn_ & (np.abs(kc - sc) > TOL[j])) | (kn_ & ~sn_)).astype(np.int16)
    wild += (~kn_ & sn_).astype(np.int16)
label_j = FIELDS.index("HeartDisease"); age_j, sex_j = FIELDS.index("Age"), FIELDS.index("Sex")
best = mism.min(1)
site_of = SRCDF.site.replace({"statlog": "cleveland"}).values
lk = []
for i in range(len(Kn)):
    c = np.where(mism[i] == best[i])[0]
    # among equally good candidates prefer the one with fewest source-absent cells (most informative source row)
    c = c[wild[i, c] == wild[i, c].min()]
    sites = sorted(set(site_of[c])); raw_sites = sorted(set(SRCDF.site.values[c]))
    lab_ok = bool(np.all(np.abs(Kn[i, label_j] - Sn[c, label_j]) < 0.5))
    tier = 1 if best[i] == 0 else (2 if best[i] == 1 else (3 if (best[i] == 2 and lab_ok and np.all(np.abs(Kn[i, [age_j, sex_j]] - Sn[c][:, [age_j, sex_j]]) < 0.5)) else 0))
    lk.append(dict(row=i, tier=tier, n_mismatch=int(best[i]), n_candidates=len(c), sites="|".join(sites), raw_sites="|".join(raw_sites),
                   site=(sites[0] if (tier > 0 and len(sites) == 1) else ("ambiguous" if tier > 0 else "unmatched")), statlog_only=raw_sites == ["statlog"],
                   n_source_absent=int(wild[i, c[0]]), best_src=int(c[0])))
LK = pd.DataFrame(lk); save_csv(LK, SUB["data_audit"] / "linkage.csv")
LSUM = pd.DataFrame([dict(rows=len(LK), tier1_exact=int((LK.tier == 1).sum()), tier2_one_field=int((LK.tier == 2).sum()), tier3_two_fields=int((LK.tier == 3).sum()),
                          unmatched=int((LK.tier == 0).sum()), unique_site=int(LK.site.isin(SITES).sum()), ambiguous=int((LK.site == "ambiguous").sum()),
                          unique_rate=float(LK.site.isin(SITES).mean()), ambiguous_rate=float((LK.site == "ambiguous").mean()), statlog_only=int(LK.statlog_only.sum()),
                          **{f"n_{s}": int((LK.site == s).sum()) for s in SITES})])
save_csv(LSUM, SUB["tables"] / "linkage_summary.csv")
# linkage audit (red-team MUST-FIX 5 / SHOULD-FIX 2): 1-to-1, one Kaggle row -> several source rows, several Kaggle rows -> one source row,
# source rows never linked (= removed as duplicates or lost), Statlog rows that coincide with a Cleveland row, duplicate removals not explained by Statlog
best_rows = [np.where((mism[i] == best[i]) & (wild[i] == wild[i][mism[i] == best[i]].min()))[0] for i in range(len(Kn))]
linked_src = np.zeros(len(Sn), int)
for i, c in enumerate(best_rows):
    if LK.tier[i] > 0: linked_src[c] += 1
st_ = SRCDF.site.values == "statlog"; cl_ = SRCDF.site.values == "cleveland"
src_eq = lambda A, B: ((np.isnan(A[:, None, :]) & np.isnan(B[None, :, :])) | (np.abs(A[:, None, :] - B[None, :, :]) <= TOL)).all(2)
stat_in_clev = src_eq(Sn[st_], Sn[cl_]).any(1) if st_.any() else np.zeros(0, bool)
LAUD = pd.DataFrame([dict(kaggle_rows=len(LK), source_rows=len(Sn), source_rows_expected_removed=len(Sn) - len(LK),
                          kaggle_one_to_one=int(((LK.tier > 0) & (LK.n_candidates == 1)).sum()), kaggle_one_to_many=int(((LK.tier > 0) & (LK.n_candidates > 1)).sum()),
                          kaggle_one_to_many_beyond_statlog=int(sum(1 for i, c in enumerate(best_rows) if LK.tier[i] > 0 and len(set(SRCDF.site.values[c]) - {"statlog"}) and sum(SRCDF.site.values[c] != "statlog") > 1)),
                          kaggle_ambiguous_site=int((LK.site == "ambiguous").sum()), kaggle_unmatched=int((LK.tier == 0).sum()),
                          source_rows_never_linked=int((linked_src == 0).sum()), source_rows_linked_by_several=int((linked_src > 1).sum()),
                          statlog_rows=int(st_.sum()), statlog_equal_to_a_cleveland_row=int(stat_in_clev.sum()),
                          statlog_never_linked=int((linked_src[st_] == 0).sum()), non_statlog_never_linked=int((linked_src[~st_] == 0).sum()),
                          **{f"never_linked_{s}": int((linked_src[SRCDF.site.values == s] == 0).sum()) for s in SITES})])
save_csv(LAUD, SUB["tables"] / "linkage_audit.csv")
SRCDF.assign(times_linked=linked_src).to_csv(SUB["data_audit"] / "source_rows_linkage.csv", index=False)
# source-absent cells: filled in the Kaggle table although missing in the linked source row; purity = share of filled cells explained by the label alone
sa = []
for j, f in enumerate(FIELDS[:-1]):
    rows_ = [(i, Kn[i, j]) for i, r in LK.iterrows() if r.tier > 0 and np.isnan(Sn[r.best_src, j]) and not np.isnan(Kn[i, j])]
    if not rows_: sa.append(dict(field=f, n_filled=0)); continue
    ii = np.array([r[0] for r in rows_]); vv = np.array([r[1] for r in rows_]); yy = KAG.HeartDisease.values[ii]
    pur = sum(pd.Series(vv[yy == c]).value_counts().iloc[0] for c in (0, 1) if (yy == c).any()) / len(vv)
    sa.append(dict(field=f, n_filled=len(vv), purity_given_label=float(pur), share_pos=float(yy.mean()),
                   by_site=json.dumps(LK.loc[ii, "site"].value_counts().to_dict())))
SA = pd.DataFrame(sa); save_csv(SA, SUB["tables"] / "source_absent_cells.csv")
KAG["site"] = LK.site.values
# repaired-table mask: cells absent from the linked source row (unmatched rows untouched)
REPAIR = np.zeros((len(KAG), len(FIELDS) - 1), bool)
for i, r in LK.iterrows():
    if r.tier > 0: REPAIR[i] = np.isnan(Sn[r.best_src, :-1]) & ~np.isnan(Kn[i, :-1])
status(f"linkage: unique {LSUM.unique_rate[0]:.3f}, ambiguous {LSUM.ambiguous_rate[0]:.3f}, unmatched {int(LSUM.unmatched[0])}; sites {LK.site.value_counts().to_dict()}")
TIMES["B2_linkage"] = time.time() - _tb

# %% [markdown]
# ## B3 · Shortcut audit (N2): cholesterol-0 by hospital and label, identifiability of the base paper's mean-imputed constant, hospital predictability from the 11 features

# %%
_tb = time.time()
D = KAG[KAG.site.isin(SITES)].reset_index(drop=True); REP = REPAIR[KAG.site.isin(SITES).values]
y_all = D.HeartDisease.values.astype(int); site_all = D.site.values
c0 = (D.Cholesterol == 0).values
sh = [dict(site="all", n=len(D), prevalence=y_all.mean(), chol0_rate=c0.mean(), p_hd_chol0=y_all[c0].mean() if c0.any() else np.nan,
           p_hd_cholpos=y_all[~c0].mean(), auc_chol0_indicator=roc_auc_score(y_all, c0) if len(np.unique(y_all)) > 1 else np.nan,
           source_absent_cells=int(REP.sum()), rows_with_source_absent=int(REP.any(1).sum()))]
for s in SITES:
    m = site_all == s
    sh.append(dict(site=s, n=int(m.sum()), prevalence=y_all[m].mean(), chol0_rate=c0[m].mean(), p_hd_chol0=y_all[m & c0].mean() if (m & c0).any() else np.nan,
                   p_hd_cholpos=y_all[m & ~c0].mean() if (m & ~c0).any() else np.nan, source_absent_cells=int(REP[m].sum()), rows_with_source_absent=int(REP[m].any(1).sum())))
imp_mean = D.Cholesterol[~c0].mean(); sh[0]["rows_equal_imputed_constant_after_base_imputation"] = int(c0.sum())   # all chol-0 rows share one value after mean imputation
SH = pd.DataFrame(sh); save_csv(SH, SUB["tables"] / "shortcut_audit.csv")
SPROF = pd.DataFrame([dict(site=s, n=int((site_all == s).sum()), positives=int(y_all[site_all == s].sum()), negatives=int((y_all[site_all == s] == 0).sum()),
                           prevalence=float(y_all[site_all == s].mean()) if (site_all == s).any() else np.nan, auc_eligible=bool((y_all[site_all == s] == 0).sum() >= MIN_NEG_AUC and y_all[site_all == s].sum() >= MIN_NEG_AUC))
                      for s in SITES]); save_csv(SPROF, SUB["tables"] / "site_profile.csv"); print(SPROF.to_string(index=False))
AUC_OK = set(SPROF[SPROF.auc_eligible].site)

# %% [markdown]
# ### Featuriser = base-paper preprocessing per arm (fit on training rows only)

# %%
NUM = ["Age", "RestingBP", "Cholesterol", "MaxHR", "Oldpeak"]; CAT = ["Sex", "ChestPainType", "FastingBS", "RestingECG", "ExerciseAngina", "ST_Slope"]
FEAT = NUM + CAT
def arm_frame(df, rep, arm):
    """as_published: Kaggle values (0 = base zero rule). repaired: source-absent cells and chol/BP 0 -> NaN. chol_dropped: no Cholesterol. missing_indicator: chol0 flag + base rule."""
    d = df[FEAT].copy()
    if arm == "repaired":
        for j, f in enumerate(FIELDS[:-1]):
            if f in d: d.loc[rep[:, j], f] = np.nan
        d.loc[d.Cholesterol == 0, "Cholesterol"] = np.nan; d.loc[d.RestingBP == 0, "RestingBP"] = np.nan
    if arm == "chol_dropped": d = d.drop(columns=["Cholesterol"])
    if arm == "missing_indicator": d["chol_missing"] = (df.Cholesterol.values == 0).astype(float)
    return d
class Featurizer:
    def __init__(s, expand=True, k=K_MAX, seed=0, mi_cols=None): s.expand, s.k, s.seed, s.mi_cols = expand, k, seed, mi_cols
    def _base(s, d, fit):
        d = d.copy()
        num = [c for c in NUM if c in d] + (["chol_missing"] if "chol_missing" in d else []); cat = [c for c in CAT if c in d]
        if fit:
            s.num, s.cat = num, cat
            s.zmean = {c: d.loc[(d[c] != 0) & d[c].notna(), c].mean() for c in ("RestingBP", "Cholesterol") if c in d}     # base: zero -> mean of non-zero (train)
            s.med = {c: (d[c].median() if d[c].notna().any() else 0.0) for c in num}       # all-missing column in a small site -> 0 (then constant)
            s.mode = {c: (d[c].mode(dropna=True).iloc[0] if d[c].notna().any() else "missing") for c in cat}
            s.levels = {c: sorted(d[c].dropna().astype(str).unique()) for c in cat}
        for c, mval in s.zmean.items(): d.loc[d[c] == 0, c] = mval
        for c in s.num: d[c] = d[c].fillna(s.med[c])
        for c in s.cat: d[c] = d[c].fillna(s.mode[c]).astype(str)
        X = [d[s.num].values.astype(float)]; names = list(s.num)
        for c in s.cat:
            for lv in s.levels[c]: X.append((d[c].values == lv).astype(float)[:, None]); names.append(f"{c}={lv}")
        X = np.hstack(X)
        if fit: s.mu, s.sd = X.mean(0), X.std(0) + 1e-9
        return (X - s.mu) / s.sd, names
    def _expand(s, X, names):
        if not s.expand: return X, names
        i, j = np.triu_indices(X.shape[1], 1)
        return np.hstack([X, X[:, i] * X[:, j]]), names + [f"{names[a]}*{names[b]}" for a, b in zip(i, j)]
    def fit_transform(s, d, y):
        X, nm = s._expand(*s._base(d, True)); s.names = nm
        if s.k is None or s.k >= X.shape[1]: s.keep = np.arange(X.shape[1])
        elif s.mi_cols is not None: s.keep = np.array([nm.index(c) for c in s.mi_cols if c in nm])
        else: s.keep = np.sort(np.argsort(-mutual_info_classif(X, y, random_state=s.seed))[:s.k])
        return X[:, s.keep]
    def transform(s, d): X, _ = s._expand(*s._base(d, False)); return X[:, s.keep]
    def orig_of(s):
        """original clinical variable of each kept column (products split equally between their two parents)."""
        out = []
        for n in np.array(s.names)[s.keep]: out.append([p.split("=")[0] for p in n.split("*")])
        return out
def iqr_keep(d, ref=None):
    ref = d if ref is None else ref; keep = np.ones(len(d), bool)
    for c in ("RestingBP", "Cholesterol", "MaxHR", "Oldpeak"):
        if c not in d: continue
        r = ref[c].replace(0, np.nan) if c in ("RestingBP", "Cholesterol") else ref[c]
        r = r.fillna(r.mean()); q1, q3 = np.nanpercentile(r, [25, 75]); lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
        v = d[c].replace(0, np.nan).fillna(r.mean()) if c in ("RestingBP", "Cholesterol") else d[c]
        keep &= ((v >= lo) & (v <= hi)).fillna(True).values
    return keep
def make_learner(name, seed):
    nt = 30 if LOCAL_DUMMY else P["n_trees"]
    return {"LR": lambda: LogisticRegression(max_iter=3000), "SVM_RBF": lambda: SVC(probability=True, random_state=seed),
            "SVM_LIN": lambda: SVC(kernel="linear", probability=True, random_state=seed), "KNN": lambda: KNeighborsClassifier(15),
            "DT": lambda: DecisionTreeClassifier(max_depth=5, random_state=seed), "RF": lambda: RandomForestClassifier(nt, random_state=seed, n_jobs=-1),
            "ET": lambda: ExtraTreesClassifier(nt, random_state=seed, n_jobs=-1), "GB": lambda: GradientBoostingClassifier(random_state=seed),
            "ADA": lambda: AdaBoostClassifier(random_state=seed), "GNB": lambda: GaussianNB(),
            "MLP": lambda: MLPClassifier((64, 32), max_iter=600, early_stopping=True, random_state=seed)}[name]()
def site_predictability():
    rows = []
    for arm in ["as_published", "repaired"]:
        X = Featurizer(expand=False, k=None).fit_transform(arm_frame(D, REP, arm), y_all)
        for excl in ([None, "Cholesterol"]):
            Xi = X if excl is None else Featurizer(expand=False, k=None).fit_transform(arm_frame(D, REP, arm).drop(columns=[excl]), y_all)
            pr = cross_val_predict(RandomForestClassifier(30 if LOCAL_DUMMY else 300, random_state=0, n_jobs=-1), Xi, site_all, cv=StratifiedKFold(3 if LOCAL_DUMMY else 5, shuffle=True, random_state=0), method="predict_proba")
            cls = sorted(np.unique(site_all)); yb = np.stack([site_all == c for c in cls], 1)
            rows.append(dict(arm=arm, excluded=excl or "none", macro_auc_ovr=float(np.mean([roc_auc_score(yb[:, k], pr[:, k]) for k in range(len(cls))])),
                             **{f"auc_{c}": float(roc_auc_score(yb[:, k], pr[:, k])) for k, c in enumerate(cls)}))
    zc = np.column_stack([(D.Cholesterol.values == 0), (D.RestingBP.values == 0)]).astype(float)       # H3: the zero codes alone
    cls = sorted(np.unique(site_all)); yb = np.stack([site_all == c for c in cls], 1)
    pr = cross_val_predict(LogisticRegression(max_iter=2000), zc, site_all, cv=StratifiedKFold(3 if LOCAL_DUMMY else 5, shuffle=True, random_state=0), method="predict_proba")
    rows.append(dict(arm="zero_codes_only", excluded="all_but_zero_codes", macro_auc_ovr=float(np.mean([roc_auc_score(yb[:, k], pr[:, k]) for k in range(len(cls))])),
                     **{f"auc_{c}": float(roc_auc_score(yb[:, k], pr[:, k])) for k, c in enumerate(cls)}, auc_outcome_from_zero_codes=float(roc_auc_score(y_all, LogisticRegression().fit(zc, y_all).predict_proba(zc)[:, 1])) if zc.std() > 0 else np.nan))
    return pd.DataFrame(rows)
SP = site_predictability(); save_csv(SP, SUB["tables"] / "site_predictability.csv")
status(f"shortcut audit: chol0 rate {c0.mean():.3f}, P(HD|chol0) {SH.p_hd_chol0[0]:.3f}, site predictability macro AUC {SP.macro_auc_ovr.iloc[0]:.3f}")
TIMES["B3_shortcut"] = time.time() - _tb

# %% [markdown]
# ## B4 · FWC-TabXAI++ re-implementation: inner validation split → learners → Dirichlet simplex blend (accuracy, F1 tie-break) → tuned threshold → refit on train+validation

# %%
def logit(p): p = np.clip(p, 1e-6, 1 - 1e-6); return np.log(p / (1 - p))
def sigm(z): return 1 / (1 + np.exp(-z))
def fwc_fit_predict(dtr, ytr, dte, seed, learners, iqr="train", mi_cols=None, return_parts=False):
    """leakage-safe by default: IQR bounds, imputation means, scaling and MI from training rows only; test rows are never removed."""
    rng = np.random.default_rng(seed)
    if iqr == "train": k_ = iqr_keep(dtr); dtr, ytr = dtr[k_], ytr[k_]
    a, v = next(StratifiedShuffleSplit(1, test_size=VAL_FRAC, random_state=seed).split(dtr, ytr))
    fz = Featurizer(seed=seed, mi_cols=mi_cols); Xa = fz.fit_transform(dtr.iloc[a], ytr[a]); Xv = fz.transform(dtr.iloc[v])
    Pv = np.column_stack([make_learner(L, seed).fit(Xa, ytr[a]).predict_proba(Xv)[:, 1] for L in learners])
    M = len(learners); W = np.vstack([np.eye(M), np.full((1, M), 1 / M), rng.dirichlet(np.ones(M), P["blend_cand"])])
    pb = Pv @ W.T; yv = ytr[v]; pred = pb >= 0.5
    acc = (pred == yv[:, None]).mean(0); tp = (pred & (yv[:, None] == 1)).sum(0); f1 = 2 * tp / (pred.sum(0) + yv.sum() + 1e-9)
    w = W[np.lexsort((f1, acc))[-1]]; pvb = Pv @ w
    grid = np.round(np.arange(0.30, 0.701, 0.01), 2); sc = [((pvb >= t) == yv).mean() + 1e-3 * f1_score(yv, pvb >= t, zero_division=0) for t in grid]
    thr = float(grid[int(np.argmax(sc))])
    fz2 = Featurizer(seed=seed, mi_cols=mi_cols); Xtr = fz2.fit_transform(dtr, ytr); Xte = fz2.transform(dte)
    Pt = np.column_stack([make_learner(L, seed).fit(Xtr, ytr).predict_proba(Xte)[:, 1] for L in learners])
    p = Pt @ w
    return (p, thr, w, Pt) if return_parts else (p, thr, w)
def ref_lr(dtr, ytr, dte, seed):
    fz = Featurizer(expand=False, k=None); X = fz.fit_transform(dtr, ytr)
    return LogisticRegression(max_iter=3000).fit(X, ytr).predict_proba(fz.transform(dte))[:, 1], 0.5, None
def fit_logit(x, y, offset=None, slope=True, ridge=1e-3, iters=100):
    """Damped Newton-Raphson for logit(P(y)) = a + b*x (+offset); tiny ridge toward (0, 1) for small or one-class samples.
    p13-v1.1 (14 Nov 2026 review): step-halving on the penalised log-likelihood and NO clipping of the returned (a, b).
    v1.0 clipped (a, b) to [-10, 10] after an undamped Newton run, which mis-centred the refit when the true slope exceeded 10
    (PHASE0: Cleveland oracle logistic log loss 2.796 vs 0.726 uncalibrated). The identity (0, 1) is the start point, so the
    fitted penalised loss can never exceed the uncalibrated one."""
    off = np.zeros_like(x) if offset is None else offset; prior = np.array([0.0, 1.0])
    Xd = np.column_stack([np.ones_like(x), x]) if slope else np.ones((len(x), 1)); prior = prior[:Xd.shape[1]]; th = prior.copy()
    nll = lambda t: float(np.sum(np.logaddexp(0, Xd @ t + off) - y * (Xd @ t + off)) + 0.5 * ridge * np.sum((t - prior) ** 2))
    f_ = nll(th)
    for _ in range(iters):
        pz = sigm(Xd @ th + off); g = Xd.T @ (pz - y) + ridge * (th - prior); H = (Xd * (pz * (1 - pz))[:, None]).T @ Xd + ridge * np.eye(len(th))
        step = np.linalg.solve(H, g); s_ = 1.0
        while s_ > 1e-10:
            tn = th - s_ * step; fn = nll(tn)
            if fn <= f_: break
            s_ /= 2
        else: break
        done = np.abs(s_ * step).max() < 1e-8; th, f_ = tn, fn
        if done: break
    return th
def cal_metrics(y, p):
    out = dict(n=len(y), prevalence=float(y.mean()), mean_pred=float(p.mean()), brier=float(brier_score_loss(y, p)), logloss=float(log_loss(y, np.clip(p, 1e-6, 1 - 1e-6), labels=[0, 1])))
    out["citl"] = float(fit_logit(np.zeros(len(y)), y, offset=logit(p), slope=False)[0])
    out["slope"] = float(fit_logit(logit(p), y)[1]) if len(np.unique(y)) > 1 else np.nan
    b = np.minimum((p * 10).astype(int), 9); out["ece"] = float(sum(abs(y[b == k].mean() - p[b == k].mean()) * (b == k).mean() for k in range(10) if (b == k).any()))
    return out
def metrics(y, p, thr=0.5):
    pred = (p >= thr).astype(int); out = dict(acc=float(accuracy_score(y, pred)), f1=float(f1_score(y, pred, zero_division=0)))
    if len(np.unique(y)) > 1: out.update(auc=float(roc_auc_score(y, p)), ba=float(balanced_accuracy_score(y, pred)))
    out.update(cal_metrics(y, p)); return out

# %% [markdown]
# ## B5 · Leakage-safe nested CV per arm (H2) and protocol decomposition of the base-style evaluation (H3a)

# %%
_tb = time.time()
def run_nested():
    rows, oof = [], []
    for arm in P["arms"]:
        dA = arm_frame(D, REP, arm)
        for r in range(P["repeats"]):
            for f, (tr, te) in enumerate(StratifiedKFold(P["outer"], shuffle=True, random_state=100 + r).split(dA, y_all)):
                for model, fn in (("fwc_blend", lambda: fwc_fit_predict(dA.iloc[tr], y_all[tr], dA.iloc[te], 1000 * r + f, P["learners"])),
                                  ("ref_lr", lambda: ref_lr(dA.iloc[tr], y_all[tr], dA.iloc[te], r))):
                    p, thr, _ = fn(); rows.append(dict(arm=arm, model=model, repeat=r, fold=f, **metrics(y_all[te], p, thr)))
                    oof.append(pd.DataFrame(dict(arm=arm, model=model, repeat=r, idx=te, y=y_all[te], p=p)))
            print(f"  nested {arm} repeat {r} done", flush=True)
    pd.concat(oof).to_parquet(SUB["predictions"] / f"nested_oof_{MODE}_{MODEL_VERSION}.parquet")
    return pd.DataFrame(rows)
NCV = cached("nested_cv", run_nested); save_csv(NCV, SUB["tables"] / "nested_cv.csv")
def paired_test(a, b, label):
    j = a.index.intersection(b.index); d = (a.loc[j] - b.loc[j]).values; m = d.mean(); sd = d.std(ddof=1) if len(d) > 1 else np.nan
    h = st.t.ppf(0.975, len(d) - 1) * sd / np.sqrt(len(d)) if len(d) > 1 else np.nan
    return dict(contrast=label, diff=m, sd=sd, ci_lo=m - h, ci_hi=m + h, n=len(d), p=st.ttest_1samp(d, 0).pvalue if len(d) > 1 and sd > 0 else np.nan, d_z=m / sd if sd and sd > 0 else np.nan)
rep_auc = NCV.groupby(["arm", "model", "repeat"]).auc.mean()
AT = []
for model in ("fwc_blend", "ref_lr"):
    for arm in [a for a in P["arms"] if a != "as_published"]:
        AT.append(dict(model=model, metric="auc", **paired_test(rep_auc.loc[("as_published", model)], rep_auc.loc[(arm, model)], f"as_published - {arm}")))
AT.append(dict(model="fwc_blend vs ref_lr", metric="auc", **paired_test(rep_auc.loc[("as_published", "fwc_blend")], rep_auc.loc[("as_published", "ref_lr")], "blend - logistic (as_published)")))
AT = pd.DataFrame(AT)
ok = AT.p.notna()
if ok.any(): AT.loc[ok, "p_holm"] = multipletests(AT.p[ok], method="holm")[1]
save_csv(AT, SUB["tables"] / "arm_tests.csv"); print(AT.round(4).to_string(index=False))

def run_protocol():
    """single stratified hold-out (base 168/918) with four protocols, paired by seed:
       safe (train-only IQR + train-only MI), global_iqr (rows removed from the whole table before the split), global_mi (MI on all rows incl. test), global_both (= base-style)."""
    dA = arm_frame(D, REP, "as_published"); rows = []
    keep_all = iqr_keep(dA); fz_all = Featurizer(seed=0); fz_all.fit_transform(dA[keep_all], y_all[keep_all]); mi_global = list(np.array(fz_all.names)[fz_all.keep])
    for s in P["proto_seeds"]:
        for proto in ("safe", "global_iqr", "global_mi", "global_both"):
            idx = np.where(keep_all)[0] if proto in ("global_iqr", "global_both") else np.arange(len(dA))
            tr, te = next(StratifiedShuffleSplit(1, test_size=HOLDOUT, random_state=s).split(idx, y_all[idx])); tr, te = idx[tr], idx[te]
            p, thr, _ = fwc_fit_predict(dA.iloc[tr], y_all[tr], dA.iloc[te], s, P["learners"], iqr="train" if proto in ("safe", "global_mi") else "none",
                                        mi_cols=mi_global if proto in ("global_mi", "global_both") else None)
            rows.append(dict(seed=s, protocol=proto, n_train=len(tr), n_test=len(te), **metrics(y_all[te], p, thr)))
            if proto == "safe":   # same safe model scored only on the test rows the global IQR filter would have kept (population effect vs leak)
                kk = keep_all[te]; rows.append(dict(seed=s, protocol="safe_on_filtered_test", n_train=len(tr), n_test=int(kk.sum()), **metrics(y_all[te][kk], p[kk], thr)))
        print(f"  protocol seed {s} done", flush=True)
    return pd.DataFrame(rows)
PROTO = cached("protocol", run_protocol); save_csv(PROTO, SUB["tables"] / "protocol_inflation.csv")
pa = PROTO.set_index(["protocol", "seed"])
PT = pd.DataFrame([dict(metric=m, **paired_test(pa.loc["global_both", m], pa.loc["safe", m], f"global_both - safe ({m})")) for m in ("acc", "auc")] +
                  [dict(metric="acc", **paired_test(pa.loc[c, "acc"], pa.loc["safe", "acc"], f"{c} - safe (acc)")) for c in ("global_iqr", "global_mi", "safe_on_filtered_test")])
save_csv(PT, SUB["tables"] / "protocol_tests.csv"); print(PT.round(4).to_string(index=False))
status(f"nested CV + protocol done ({len(NCV)} + {len(PROTO)} rows)"); TIMES["B5_nested_protocol"] = time.time() - _tb

# %% [markdown]
# ## B6 · Leave-one-site-out transport (H3b): train on three hospitals, test on the fourth; per-arm, per-seed; patient bootstrap CIs

# %%
_tb = time.time()
def run_loso():
    rows, preds = [], []
    for arm in P["arms"]:
        dA = arm_frame(D, REP, arm)
        for s in SITES:
            tr, te = np.where(site_all != s)[0], np.where(site_all == s)[0]
            if len(te) == 0: continue
            for seed in P["seeds"]:
                for model, fn in (("fwc_blend", lambda: fwc_fit_predict(dA.iloc[tr], y_all[tr], dA.iloc[te], seed, P["learners"])), ("ref_lr", lambda: ref_lr(dA.iloc[tr], y_all[tr], dA.iloc[te], seed))):
                    if model == "ref_lr" and seed != P["seeds"][0]: continue
                    p, thr, _ = fn(); rows.append(dict(arm=arm, model=model, held_out=s, seed=seed, **metrics(y_all[te], p, thr)))
                    preds.append(pd.DataFrame(dict(arm=arm, model=model, held_out=s, seed=seed, idx=te, y=y_all[te], p=p)))
            if arm == "as_published":     # base-paper recipe under LOSO: IQR rows removed from the whole table (incl. the held-out hospital) and MI fitted on all kept rows
                keep_all = iqr_keep(dA); fzg = Featurizer(seed=0); fzg.fit_transform(dA[keep_all], y_all[keep_all]); mig = list(np.array(fzg.names)[fzg.keep])
                trk, tek = tr[keep_all[tr]], te[keep_all[te]]
                for seed in P["seeds"]:
                    p, thr, _ = fwc_fit_predict(dA.iloc[trk], y_all[trk], dA.iloc[tek], seed, P["learners"], iqr="none", mi_cols=mig)
                    rows.append(dict(arm=arm, model="fwc_basestyle", held_out=s, seed=seed, **metrics(y_all[tek], p, thr)))
                    preds.append(pd.DataFrame(dict(arm=arm, model="fwc_basestyle", held_out=s, seed=seed, idx=tek, y=y_all[tek], p=p)))
            print(f"  LOSO {arm} -> {s} done", flush=True)
    pd.concat(preds).to_parquet(SUB["predictions"] / f"loso_preds_{MODE}_{MODEL_VERSION}.parquet")
    return pd.DataFrame(rows)
LOSO = cached("loso", run_loso); save_csv(LOSO, SUB["tables"] / "loso.csv")
LP = pd.read_parquet(SUB["predictions"] / f"loso_preds_{MODE}_{MODEL_VERSION}.parquet")
# seed-averaged LOSO probabilities (used for bootstrap CIs and recalibration)
LPM = LP.groupby(["arm", "model", "held_out", "idx"]).agg(y=("y", "first"), p=("p", "mean")).reset_index()
rng_b = np.random.default_rng(7); bci = []
for (arm, model, s), g in LPM.groupby(["arm", "model", "held_out"]):
    y_, p_ = g.y.values, g.p.values; aucs = []
    for _ in range(P["boot"]):
        b = rng_b.integers(0, len(y_), len(y_))
        if len(np.unique(y_[b])) > 1: aucs.append(roc_auc_score(y_[b], p_[b]))
    m_ = metrics(y_, p_); nb = lambda t: float(((p_ >= t) & (y_ == 1)).mean() - ((p_ >= t) & (y_ == 0)).mean() * t / (1 - t))
    bci.append(dict(arm=arm, model=model, held_out=s, n=len(y_), n_neg=int((y_ == 0).sum()), prevalence=float(y_.mean()), mean_pred=float(p_.mean()), auc_eligible=s in AUC_OK,
                    auc=m_.get("auc", np.nan), auc_lo=np.percentile(aucs, 2.5) if aucs else np.nan, auc_hi=np.percentile(aucs, 97.5) if aucs else np.nan,
                    acc=m_["acc"], citl=m_["citl"], slope=m_["slope"], brier=m_["brier"], logloss=m_["logloss"], ece=m_["ece"],
                    net_benefit_t02=nb(0.2), net_benefit_t05=nb(0.5), treat_all_t02=float(y_.mean() - (1 - y_.mean()) * 0.25), treat_all_t05=float(2 * y_.mean() - 1)))
LOSO_CI = pd.DataFrame(bci); save_csv(LOSO_CI, SUB["tables"] / "loso_bootstrap.csv"); print(LOSO_CI.round(3).to_string(index=False))
# H1: per-hospital random-split AUC (out-of-fold nested-CV predictions on that hospital's rows) vs leave-one-site-out AUC, paired patient bootstrap of the difference
OOF = pd.read_parquet(SUB["predictions"] / f"nested_oof_{MODE}_{MODEL_VERSION}.parquet").groupby(["arm", "model", "idx"]).agg(y=("y", "first"), p=("p", "mean")).reset_index()
gap = []
for (arm, model, s), g in LPM.groupby(["arm", "model", "held_out"]):
    o = OOF[(OOF.arm == arm) & (OOF.model == model)].set_index("idx").reindex(g.idx.values)
    y_, pl, pr_ = g.y.values, g.p.values, o.p.values
    if len(np.unique(y_)) < 2 or np.isnan(pr_).any(): gap.append(dict(arm=arm, model=model, site=s, n=len(y_), auc_random=np.nan, auc_loso=np.nan, auc_drop=np.nan)); continue
    d_ = []
    for _ in range(P["boot"]):
        b = rng_b.integers(0, len(y_), len(y_))
        if len(np.unique(y_[b])) > 1: d_.append(roc_auc_score(y_[b], pr_[b]) - roc_auc_score(y_[b], pl[b]))
    ar, al = roc_auc_score(y_, pr_), roc_auc_score(y_, pl)
    gap.append(dict(arm=arm, model=model, site=s, n=len(y_), n_neg=int((y_ == 0).sum()), auc_random=ar, auc_loso=al, auc_drop=ar - al,
                    drop_lo=np.percentile(d_, 2.5) if d_ else np.nan, drop_hi=np.percentile(d_, 97.5) if d_ else np.nan))
SGAP = pd.DataFrame(gap); SGAP["auc_eligible"] = SGAP.site.isin(AUC_OK); save_csv(SGAP, SUB["tables"] / "site_gap.csv")
# H3 (falsifiable replacement): does removing the cholesterol / zero-code channel change transport? paired patient bootstrap per held-out hospital
sht, rng_s = [], np.random.default_rng(17)
for alt in [a for a in ("chol_dropped", "repaired", "missing_indicator") if a in P["arms"]]:
    for s in SITES:
        A = LPM[(LPM.arm == "as_published") & (LPM.model == "fwc_blend") & (LPM.held_out == s)].set_index("idx")
        B = LPM[(LPM.arm == alt) & (LPM.model == "fwc_blend") & (LPM.held_out == s)].set_index("idx").reindex(A.index)
        if len(A) == 0 or B.p.isna().any(): continue
        y_, pa_, pb_ = A.y.values, A.p.values, B.p.values; da, db = [], []
        for _ in range(P["boot"]):
            b = rng_s.integers(0, len(y_), len(y_)); db.append(brier_score_loss(y_[b], pb_[b]) - brier_score_loss(y_[b], pa_[b]))
            if len(np.unique(y_[b])) > 1: da.append(roc_auc_score(y_[b], pb_[b]) - roc_auc_score(y_[b], pa_[b]))
        sht.append(dict(alt_arm=alt, held_out=s, auc_eligible=s in AUC_OK, n=len(y_), d_auc=(roc_auc_score(y_, pb_) - roc_auc_score(y_, pa_)) if len(np.unique(y_)) > 1 else np.nan,
                        d_auc_lo=np.percentile(da, 2.5) if da else np.nan, d_auc_hi=np.percentile(da, 97.5) if da else np.nan,
                        d_brier=brier_score_loss(y_, pb_) - brier_score_loss(y_, pa_), d_brier_lo=np.percentile(db, 2.5), d_brier_hi=np.percentile(db, 97.5)))
SHT = pd.DataFrame(sht); save_csv(SHT, SUB["tables"] / "shortcut_transport.csv")
TIMES["B6_loso"] = time.time() - _tb

# %% [markdown]
# ## B7 · Recalibration budget (N4/H4): n target-site patients (stratified) recalibrate the LOSO model; methods none / intercept / logistic / isotonic / Venn-Abers (IVAP); evaluated on the remaining target patients

# %%
_tb = time.time()
def ivap(sc, yc, st_):
    out = np.empty(len(st_))
    for i, s in enumerate(st_):
        p = []
        for lab in (0, 1):
            ir = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(np.r_[sc, s], np.r_[yc, lab]); p.append(ir.predict([s])[0])
        out[i] = p[1] / (1 - p[0] + p[1] + 1e-12)
    return out
def recalibrate(method, pc, yc, pt):
    two = len(np.unique(yc)) > 1
    if method == "none" or len(yc) == 0: return pt
    if method == "intercept": return sigm(logit(pt) + fit_logit(np.zeros(len(yc)), yc, offset=logit(pc), slope=False)[0])
    if method == "logistic":
        if not two: return recalibrate("intercept", pc, yc, pt)
        a, b = fit_logit(logit(pc), yc); return sigm(a + b * logit(pt))
    if not two: return pt
    if method == "isotonic": return np.clip(IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(logit(pc), yc).predict(logit(pt)), 1e-4, 1 - 1e-4)
    if method == "venn_abers": return np.clip(ivap(logit(pc), yc, logit(pt)), 1e-4, 1 - 1e-4)
METHODS = ["none", "intercept", "logistic", "isotonic", "venn_abers"]
def run_recal():
    rows = []; rng = np.random.default_rng(11)
    for (arm, model, s), g in LPM[(LPM.model == "fwc_blend") & LPM.arm.isin(["as_published", "repaired"])].groupby(["arm", "model", "held_out"]):
        y_, p_ = g.y.values.astype(int), g.p.values
        for n in P["recal_n"]:
            if n >= len(y_) - 10: continue
            for r in range(P["recal_reps"] if n > 0 else 1):
                if n == 0: cal, te = np.array([], int), np.arange(len(y_))
                else:
                    try: cal, te = next(StratifiedShuffleSplit(1, train_size=n, random_state=r).split(y_, y_))
                    except ValueError: perm = rng.permutation(len(y_)); cal, te = perm[:n], perm[n:]
                for meth in METHODS:
                    if meth == "venn_abers" and r >= P["va_reps"]: continue
                    if n == 0 and meth != "none": continue
                    pt = recalibrate(meth, p_[cal], y_[cal], p_[te]); m_ = metrics(y_[te], pt)
                    rows.append(dict(arm=arm, held_out=s, n_cal=n, rep=r, method=meth, **{k: m_.get(k, np.nan) for k in ("auc", "brier", "logloss", "citl", "slope", "ece", "n")}))
        print(f"  recalibration {arm} {s} done", flush=True)
    return pd.DataFrame(rows)
RC = cached("recalibration", run_recal); save_csv(RC, SUB["tables"] / "recalibration.csv")
RC["abs_citl"] = RC.citl.abs()
RS = RC.groupby(["arm", "held_out", "n_cal", "method"]).agg(abs_citl=("abs_citl", "mean"), brier=("brier", "mean"), ece=("ece", "mean"), slope=("slope", "median"), reps=("rep", "nunique")).reset_index()
save_csv(RS, SUB["tables"] / "recal_summary.csv")
# red-team MUST-FIX 4: split the miscalibration at each unseen hospital into a prevalence part (intercept-only refit on the whole hospital)
# and a case-mix part (extra gain from the slope); oracle = fitted on all target patients (upper bound), then the finite-n paired test
dec = []
for (arm, s), g in LPM[(LPM.model == "fwc_blend") & LPM.arm.isin(["as_published", "repaired"])].groupby(["arm", "held_out"]):
    y_, p_ = g.y.values.astype(int), g.p.values; ll = lambda q: log_loss(y_, np.clip(q, 1e-6, 1 - 1e-6), labels=[0, 1])
    l0, li = ll(p_), ll(recalibrate("intercept", p_, y_, p_)); lg = ll(recalibrate("logistic", p_, y_, p_)) if len(np.unique(y_)) > 1 else li
    tot = l0 - lg
    if lg > l0 + 1e-6: print(f"WARNING oracle logistic worse than none at {arm}/{s}: {lg:.4f} > {l0:.4f}", flush=True)
    dec.append(dict(arm=arm, held_out=s, n=len(y_), prevalence=float(y_.mean()), mean_pred=float(p_.mean()), logloss_none=l0, logloss_oracle_intercept=li, logloss_oracle_logistic=lg,
                    excess_total=tot, share_prevalence=(l0 - li) / tot if tot > 1e-9 else np.nan, share_casemix=(li - lg) / tot if tot > 1e-9 else np.nan))
RDEC = pd.DataFrame(dec)
ng_ = RECAL_N_GATE if RECAL_N_GATE in set(RC.n_cal) else max(RC.n_cal); lvi = []
for (arm, s), g in RC[(RC.n_cal == ng_) & RC.method.isin(["intercept", "logistic"])].groupby(["arm", "held_out"]):
    w = g.pivot(index="rep", columns="method", values="logloss").dropna()
    if len(w) > 1:
        d_ = (w.logistic - w.intercept).values; m, sd = d_.mean(), d_.std(ddof=1)
        lvi.append(dict(arm=arm, held_out=s, n_cal=ng_, d_logloss_logistic_minus_intercept=m, ci_lo=m - 1.96 * sd / np.sqrt(len(d_)), ci_hi=m + 1.96 * sd / np.sqrt(len(d_)), reps=len(d_)))
RDEC = RDEC.merge(pd.DataFrame(lvi) if lvi else pd.DataFrame(columns=["arm", "held_out"]), on=["arm", "held_out"], how="left")
save_csv(RDEC, SUB["tables"] / "recal_decomposition.csv"); print(RDEC.round(3).to_string(index=False))
TIMES["B7_recal"] = time.time() - _tb

# %% [markdown]
# ## B8 · TreeSHAP transport (N5/H5): gradient-boosting surrogate on the 11 clinical variables; site-specific bootstrap models (within-site noise floor vs between-site agreement) and one pooled model attributed per site

# %%
_tb = time.time()
def shap_vec(model, X, orig, feats):
    sv = shap.TreeExplainer(model).shap_values(X)
    sv = sv[1] if isinstance(sv, list) else (sv[..., 1] if sv.ndim == 3 else sv)
    v = np.abs(sv).mean(0); out = dict.fromkeys(feats, 0.0)
    for k, parents in enumerate(orig):
        for pa_ in parents: out[pa_] += v[k] / len(parents)
    return out
def run_shap():
    rows = []
    for arm in ["as_published", "repaired"]:
        dA = arm_frame(D, REP, arm); feats = [c for c in dA.columns]
        # pooled model, attribution per site
        fz = Featurizer(expand=False, k=None); X = fz.fit_transform(dA, y_all); gb = GradientBoostingClassifier(random_state=0).fit(X, y_all)
        for s in SITES:
            m = site_all == s
            if m.sum() < 5: continue
            rows.append(dict(arm=arm, kind="pooled_model", site=s, rep=0, **shap_vec(gb, X[m], fz.orig_of(), feats)))
        # site-specific bootstrap refits
        rng = np.random.default_rng(3)
        for s in SITES:
            ii = np.where(site_all == s)[0]
            if len(ii) < 20: continue
            for b in range(P["shap_boot"]):
                bi = rng.choice(ii, len(ii), replace=True)
                if len(np.unique(y_all[bi])) < 2: continue
                fzb = Featurizer(expand=False, k=None); Xb = fzb.fit_transform(dA.iloc[bi], y_all[bi])
                g_ = GradientBoostingClassifier(random_state=b).fit(Xb, y_all[bi])
                rows.append(dict(arm=arm, kind="site_model", site=s, rep=b, **shap_vec(g_, fzb.transform(dA.iloc[ii]), fzb.orig_of(), feats)))
        print(f"  SHAP {arm} done", flush=True)
    return pd.DataFrame(rows)
SHI = cached("shap_importance", run_shap); save_csv(SHI, SUB["tables"] / "shap_importance.csv")
stab = []
for arm, g in SHI[SHI.kind == "site_model"].groupby("arm"):
    feats = [c for c in g.columns if c not in ("arm", "kind", "site", "rep") and g[c].notna().all()]
    V = {(r.site, r.rep): r[feats].values.astype(float) for _, r in g.iterrows()}
    sites_ = sorted(set(k[0] for k in V)); top3 = lambda v: set(np.argsort(-v)[:3])
    for i, a in enumerate(sites_):
        ra = sorted(r for s_, r in V if s_ == a)
        for x in range(len(ra)):
            for z in range(x + 1, len(ra)):
                va, vb = V[(a, ra[x])], V[(a, ra[z])]; stab.append(dict(arm=arm, kind="within", pair=f"{a}|{a}", rho=st.spearmanr(va, vb)[0], tau=st.kendalltau(va, vb)[0], top3_jaccard=len(top3(va) & top3(vb)) / len(top3(va) | top3(vb))))
        for b_ in sites_[i + 1:]:
            rb = sorted(r for s_, r in V if s_ == b_)
            for x in range(min(len(ra), len(rb))):
                va, vb = V[(a, ra[x])], V[(b_, rb[x])]; stab.append(dict(arm=arm, kind="between", pair=f"{a}|{b_}", rho=st.spearmanr(va, vb)[0], tau=st.kendalltau(va, vb)[0], top3_jaccard=len(top3(va) & top3(vb)) / len(top3(va) | top3(vb))))
STAB = pd.DataFrame(stab); save_csv(STAB, SUB["tables"] / "shap_stability.csv")
if len(STAB): print(STAB.groupby(["arm", "kind", "pair"])[["rho", "tau"]].median().round(3).to_string())
TIMES["B8_shap"] = time.time() - _tb

# %% [markdown]
# ## B9 · Gates H1–H5, traffic lights, RESULTS_AUDIT.md (PHASE0 also writes PHASE0_EFFECT_SIZES.md)

# %%
_tb = time.time(); LIGHT = {"PASS": "🟢", "PARTIAL": "🟡", "FAIL": "🔴", "N/A": "⚪"}; gate = []
def ci_pos(r): return bool(pd.notna(r.ci_lo) and r.ci_lo > 0)
# headline meta-audit table: reported -> base-style -> leakage-safe -> unseen hospital -> without shortcut channels
def loso_mean(arm, model, col):
    t_ = LOSO_CI[(LOSO_CI.arm == arm) & (LOSO_CI.model == model)]
    if col == "auc": t_ = t_[t_.auc_eligible]
    return float(t_[col].mean()) if len(t_) else np.nan
stage = [("reported (base paper, one split)", GATES["H4_BASE_REPORTED_ACC"], 0.9401),
         ("base-style recipe, random split", PROTO[PROTO.protocol == "global_both"].acc.mean(), PROTO[PROTO.protocol == "global_both"].auc.mean()),
         ("leakage-safe, random split", PROTO[PROTO.protocol == "safe"].acc.mean(), PROTO[PROTO.protocol == "safe"].auc.mean()),
         ("leakage-safe, nested CV", NCV[(NCV.arm == "as_published") & (NCV.model == "fwc_blend")].acc.mean(), NCV[(NCV.arm == "as_published") & (NCV.model == "fwc_blend")].auc.mean()),
         ("base-style recipe, LOSO", loso_mean("as_published", "fwc_basestyle", "acc"), loso_mean("as_published", "fwc_basestyle", "auc")),
         ("leakage-safe, LOSO", loso_mean("as_published", "fwc_blend", "acc"), loso_mean("as_published", "fwc_blend", "auc"))]
stage += [(f"leakage-safe, LOSO, {a_}", loso_mean(a_, "fwc_blend", "acc"), loso_mean(a_, "fwc_blend", "auc")) for a_ in P["arms"] if a_ != "as_published"]
stage += [("logistic reference, LOSO", loso_mean("as_published", "ref_lr", "acc"), loso_mean("as_published", "ref_lr", "auc"))]
DEC = pd.DataFrame(stage, columns=["stage", "accuracy", "auc_eligible_sites"]); dd = DEC.set_index("stage")
DEC_D = pd.DataFrame([dict(component=c, d_accuracy=dd.loc[a_, "accuracy"] - dd.loc[b_, "accuracy"], d_auc=dd.loc[a_, "auc_eligible_sites"] - dd.loc[b_, "auc_eligible_sites"])
                      for c, a_, b_ in [("leakage (random split)", "base-style recipe, random split", "leakage-safe, random split"),
                                        ("leakage (LOSO)", "base-style recipe, LOSO", "leakage-safe, LOSO"),
                                        ("site (nested CV -> LOSO)", "leakage-safe, nested CV", "leakage-safe, LOSO")] +
                      [(f"shortcut ({a_})", "leakage-safe, LOSO", f"leakage-safe, LOSO, {a_}") for a_ in P["arms"] if a_ != "as_published"]])
save_csv(DEC, SUB["tables"] / "meta_audit_stages.csv"); save_csv(DEC_D, SUB["tables"] / "meta_audit_decomposition.csv"); print(DEC.round(3).to_string(index=False)); print(DEC_D.round(3).to_string(index=False))
# H1 transport (only hospitals with >= MIN_NEG_AUC negatives and positives)
g1 = SGAP[(SGAP.arm == "as_published") & (SGAP.model == "fwc_blend") & SGAP.auc_eligible].dropna(subset=["auc_drop"])
n1 = int((g1.auc_drop >= GATES["H1_DROP_MIN"]).sum()); n1ci = int(((g1.auc_drop >= GATES["H1_DROP_MIN"]) & (g1.drop_lo > 0)).sum())
gate.append(dict(H="H1", question="Does an unseen hospital lower AUC compared with a random split? (AUC-eligible hospitals only)", value="; ".join(f"{r.site}: {r.auc_drop:+.3f} (CI {r.drop_lo:.3f} to {r.drop_hi:.3f})" for r in g1.itertuples()) or f"no hospital with >= {MIN_NEG_AUC} negatives",
                 verdict="PASS" if n1ci >= min(GATES["H1_MIN_SITES"], max(len(g1), 1)) and n1ci >= 1 else ("PARTIAL" if n1 >= 1 else ("N/A" if len(g1) == 0 else "FAIL"))))
# H2 headline part: miscalibration, and is it more than a prevalence shift?
lc = LOSO_CI[(LOSO_CI.arm == "as_published") & (LOSO_CI.model == "fwc_blend")].set_index("held_out")
bad = [s for s in lc.index if (abs(lc.loc[s, "slope"] - 1) >= GATES["H2_SLOPE_DEV"] if pd.notna(lc.loc[s, "slope"]) else False) or abs(lc.loc[s, "citl"]) >= GATES["H2_CITL_MIN"]]
rd = RDEC[RDEC.arm == "as_published"].set_index("held_out")
casemix = [s for s in rd.index if pd.notna(rd.loc[s, "share_casemix"]) and rd.loc[s, "share_casemix"] >= GATES["H2_SLOPE_SHARE_MIN"]
           and pd.notna(rd.loc[s].get("ci_hi", np.nan)) and rd.loc[s, "ci_hi"] < 0]
v2 = (f"miscalibrated hospitals: {bad}; prevalence share of excess log loss " + ", ".join(f"{s} {rd.loc[s, 'share_prevalence']:.2f}" for s in rd.index if pd.notna(rd.loc[s, 'share_prevalence'])) +
      f"; hospitals where slope (case-mix) share >= {GATES['H2_SLOPE_SHARE_MIN']} and n={ng_} logistic beats intercept-only (CI): {casemix}")
gate.append(dict(H="H2", question="Is an unseen hospital miscalibrated beyond a prevalence shift, so a few local patients must refit the slope too?", value=v2,
                 verdict="PASS" if (len(bad) >= GATES["H2_MIN_SITES"] and len(casemix) >= 1) else ("PARTIAL" if len(bad) >= GATES["H2_MIN_SITES"] else "FAIL")))
# H3 (replaces 'zero codes predict site', which passes by construction): does removing the cholesterol channel change transport?
h3, v3 = "N/A", "chol_dropped arm not run"
if len(SHT) and (SHT.alt_arm == "chol_dropped").any():
    t3 = SHT[SHT.alt_arm == "chol_dropped"]
    hit_auc = t3[t3.auc_eligible & (t3.d_auc.abs() >= GATES["H3_DAUC_MIN"]) & ((t3.d_auc_lo > 0) | (t3.d_auc_hi < 0))]
    hit_brier = t3[(~t3.auc_eligible) & ((t3.d_brier_lo > 0) | (t3.d_brier_hi < 0))]
    v3 = ("; ".join(f"{r.held_out}: dAUC {r.d_auc:+.3f} [{r.d_auc_lo:.3f},{r.d_auc_hi:.3f}], dBrier {r.d_brier:+.4f} [{r.d_brier_lo:.4f},{r.d_brier_hi:.4f}]" for r in t3.itertuples())
          + f" | zero codes -> hospital macro AUC {SP[SP.arm == 'zero_codes_only'].macro_auc_ovr.iloc[0]:.3f} (descriptive)")
    h3 = "PASS" if len(hit_auc) >= 1 else ("PARTIAL" if len(hit_brier) >= 1 else "FAIL")
gate.append(dict(H="H3", question="Does dropping cholesterol (the zero-code channel) change performance at an unseen hospital?", value=v3, verdict=h3))
# H4 leakage-safe reproduction
infl = PT[PT.contrast == "global_both - safe (acc)"].iloc[0]; safe_acc = PROTO[PROTO.protocol == "safe"].acc.mean()
gate.append(dict(H="H4", question="Does the leakage-safe protocol lower the base-style accuracy?", value=f"base-style minus safe accuracy {infl['diff']:+.3f} (CI {infl.ci_lo:.3f} to {infl.ci_hi:.3f}); safe accuracy {safe_acc:.3f} vs reported {GATES['H4_BASE_REPORTED_ACC']:.4f}",
                 verdict="PASS" if (infl["diff"] >= GATES["H4_INFL_MIN"] and ci_pos(infl)) else ("PARTIAL" if (ci_pos(infl) or safe_acc <= GATES["H4_BASE_REPORTED_ACC"] - GATES["H4_INFL_MIN"]) else "FAIL")))
# H5 SHAP transport against the within-hospital bootstrap noise floor
h5, v5 = "N/A", "not run"
if len(STAB) and {"within", "between"} <= set(STAB[STAB.arm == "as_published"].kind):
    sa_ = STAB[STAB.arm == "as_published"]; floor = sa_[sa_.kind == "within"].rho.quantile(GATES["H5_NOISE_Q"]); bmed = sa_[sa_.kind == "between"].groupby("pair").rho.median()
    low = bmed[bmed < GATES["H5_RHO_MAX"]]; below = low[low < floor]
    v5 = f"between-hospital median rho min {bmed.min():.3f} ({bmed.idxmin()}); pairs < {GATES['H5_RHO_MAX']}: {list(low.index)}; also below within-site 5th pct {floor:.3f}: {list(below.index)}"
    h5 = "PASS" if len(below) >= 1 else ("PARTIAL" if len(low) >= 1 else "FAIL")
gate.append(dict(H="H5", question="Do SHAP explanations change between hospitals beyond refit noise?", value=v5, verdict=h5))
# audits
u, am = float(LSUM.unique_rate[0]), float(LSUM.ambiguous_rate[0])
gate.append(dict(H="A1", question="Does every Kaggle-918 row link to one documented UCI source row?", value=f"unique hospital {u:.3f}, ambiguous {am:.3f}, unmatched {int(LSUM.unmatched[0])}; one-to-many {int(LAUD.kaggle_one_to_many[0])}; non-Statlog source rows never linked {int(LAUD.non_statlog_never_linked[0])}; Statlog rows equal to a Cleveland row {int(LAUD.statlog_equal_to_a_cleveland_row[0])}/{int(LAUD.statlog_rows[0])}",
                 verdict="PASS" if (u >= GATES["A1_UNIQUE_MIN"] and am <= GATES["A1_AMBIG_MAX"]) else ("PARTIAL" if u >= 0.85 else "FAIL")))
r2 = AT[(AT.model == "fwc_blend") & (AT.contrast == "as_published - repaired")]
if len(r2):
    r2 = r2.iloc[0]
    gate.append(dict(H="A2", question="Do zero codes and label-dependent fills inflate pooled AUC?", value=f"AUC gap {r2['diff']:+.3f} (CI {r2.ci_lo:.3f} to {r2.ci_hi:.3f}, n={int(r2.n)} repeats)",
                     verdict="PASS" if (r2["diff"] >= GATES["A2_GAP_MIN"] and ci_pos(r2)) else ("PARTIAL" if ci_pos(r2) else "FAIL")))
GATE = pd.DataFrame(gate); GATE["light"] = GATE.verdict.map(LIGHT); save_csv(GATE, SUB["tables"] / "gates.csv")
head = GATE.set_index("H").verdict.reindex(["H2", "H3", "H4"]).tolist()     # reframed headline: meta-audit (leakage, shortcut) + calibration transport
overall = ("🟢 GO-Q1: headline claims supported" if head.count("PASS") == 3 else "🟡 IMPROVE/REFRAME: lead with the claims that hold" if "PASS" in head else "🔴 REDESIGN: headline claims not supported")
if MODE != "FULL_PAPER_RUN": overall += f" (from {MODE}; confirmatory only after FULL_PAPER_RUN)"
print("\n" + "=" * 90 + f"\n{overall}\n" + "=" * 90)
for g_ in gate: print(f"{LIGHT[g_['verdict']]} {g_['H']}: {g_['question']}\n     {g_['value']}")
def md_table(df):
    if df is None or len(df) == 0: return "_none_"
    rows = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    for _, r_ in df.iterrows(): rows.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, (float, np.floating)) else str(v) for v in r_.values) + " |")
    return "\n".join(rows)
audit = ["# RESULTS_AUDIT — Paper 13 (Kaggle 918 hidden hospitals, FWC-TabXAI++ re-evaluation)", f"Mode **{MODE}** | {MODEL_VERSION} | {time.ctime()} | account {RUN_ACCOUNT}",
         "**LOCAL_DUMMY: synthetic plumbing test. No number here is a result.**" if LOCAL_DUMMY else "", "", "## Traffic-light verdict",
         "| Question | Light | Why (one line) |", "|---|---|---|"] + [f"| {g_['H']}: {g_['question']} | {LIGHT[g_['verdict']]} | {g_['value']} |" for g_ in gate]
audit += ["", f"**Overall: {overall}**", "", "## Meta-audit: reported -> leakage-safe -> unseen hospital -> without shortcut", md_table(DEC), md_table(DEC_D),
          "", "## Per-hospital profile", md_table(SPROF), "", "## Linkage", md_table(LSUM), md_table(LAUD), "", "## Shortcut transport (H3)", md_table(SHT), "", "## Miscalibration decomposition (H2)", md_table(RDEC), "", "## Source-absent cells", md_table(SA), "", "## Shortcut audit", md_table(SH),
          "", "## Site predictability", md_table(SP), "", "## Nested CV (mean over folds and repeats)", md_table(NCV.groupby(["arm", "model"])[["auc", "acc", "brier", "citl"]].mean().reset_index()),
          "", "## Arm tests", md_table(AT), "", "## Protocol decomposition", md_table(PROTO.groupby("protocol")[["acc", "auc", "n_test"]].mean().reset_index()), md_table(PT),
          "", "## LOSO (seed-averaged, bootstrap CI)", md_table(LOSO_CI), "", "## Recalibration (n=0 and gate n)", md_table(RS[RS.n_cal.isin([0, RECAL_N_GATE])]),
          "", "## Per-hospital random-split vs LOSO AUC", md_table(SGAP),
          "", "## SHAP stability (median Spearman rho / Kendall tau)", md_table(STAB.groupby(["arm", "kind", "pair"])[["rho", "tau"]].median().reset_index()) if len(STAB) else "_not run_",
          "", "## Gate changelog"] + [f"- {a} | {b} | {c} | {e}" for a, b, c, e in GATE_CHANGELOG]
audit += ["", "## Plain-language summary", "- The 918-row table mixes four hospitals; H1 asks whether each row's hospital can be recovered from the original files.",
          "- H1 asks how much accuracy is lost at a hospital the model never saw; H2 whether its risk percentages are off there and how many local patients fix them.",
          "- H3 asks whether the way missing cholesterol was typed in (as 0) gives the hospital away; H4 how much the published evaluation recipe flatters the result; H5 whether the 'important features' change between hospitals.",
          "- A1 checks that each row's hospital is recovered; A2 how much pooled accuracy rests on data-entry artefacts (zeros, values filled in where the hospital recorded nothing)."]
save_text("\n".join(audit), OUT / "RESULTS_AUDIT.md")
if MODE == "PHASE0":
    sd_rep = NCV[NCV.model == "fwc_blend"].groupby(["arm", "repeat"]).auc.mean().groupby("arm").std()
    save_text("# PHASE0_EFFECT_SIZES (Paper 13)\n\nUse these to fix the gates (H2 gap, H3 inflation/drop, H4 CITL) and the FULL repeat counts.\n\n## Linkage\n" + md_table(LSUM) +
              "\n\n## Arm tests (repeat-level)\n" + md_table(AT) + "\n\nrepeat-level SD of nested AUC per arm:\n" + md_table(sd_rep.reset_index()) +
              "\n\n## Protocol tests\n" + md_table(PT) + "\n\n## LOSO\n" + md_table(LOSO_CI) + "\n\n## Per-hospital gap\n" + md_table(SGAP) + "\n\n## Meta-audit\n" + md_table(DEC) + "\n" + md_table(DEC_D) + "\n\n## Shortcut transport\n" + md_table(SHT) + "\n\n## Miscalibration decomposition\n" + md_table(RDEC) + "\n\n## Linkage audit\n" + md_table(LAUD) + "\n\n## Site predictability\n" + md_table(SP) + "\n\n## Recalibration summary\n" + md_table(RS) +
              "\n\n## Gates as provisionally set\n" + md_table(GATE[["H", "value", "verdict"]]), OUT / "PHASE0_EFFECT_SIZES.md")
TIMES["B9_gates"] = time.time() - _tb

# %% [markdown]
# ## B10 · Figures from saved tables, compute, environment lock, manifest, ZIP

# %%
_tb = time.time()
def savefig(fig, name): fig.tight_layout(); fig.savefig(SUB["figures"] / f"{name}.png", dpi=300); fig.savefig(SUB["figures"] / f"{name}.pdf"); plt.close(fig)
t = pd.read_csv(SUB["tables"] / "loso_bootstrap.csv")
if len(t):
    g = t[t.model == "fwc_blend"].pivot(index="held_out", columns="arm", values="auc")
    fig, ax = plt.subplots(figsize=(6, 3.5)); g.plot.bar(ax=ax); ax.set_ylabel("AUC at held-out hospital"); ax.set_ylim(0.4, 1.0); ax.legend(frameon=False, fontsize=7); savefig(fig, "fig_loso_auc")
t = pd.read_csv(SUB["tables"] / "recal_summary.csv")
if len(t):
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.5))
    for meth, g in t[t.arm == "as_published"].groupby("method"):
        gg = g.groupby("n_cal")[["abs_citl", "brier"]].mean(); axs[0].plot(gg.index, gg.abs_citl, marker="o", label=meth); axs[1].plot(gg.index, gg.brier, marker="o", label=meth)
    axs[0].set_xlabel("target-site patients used"); axs[0].set_ylabel("|calibration-in-the-large| (logit)"); axs[1].set_xlabel("target-site patients used"); axs[1].set_ylabel("Brier"); axs[1].legend(frameon=False, fontsize=7); savefig(fig, "fig_recal_budget")
t = pd.read_csv(SUB["tables"] / "protocol_inflation.csv")
if len(t):
    fig, ax = plt.subplots(figsize=(5, 3.5)); t.groupby("protocol")[["acc", "auc"]].mean().plot.bar(ax=ax); ax.set_ylim(0.5, 1.0); ax.legend(frameon=False); savefig(fig, "fig_protocol")
t = pd.read_csv(SUB["tables"] / "shap_importance.csv")
if len(t):
    g = t[(t.kind == "pooled_model") & (t.arm == "as_published")].set_index("site").drop(columns=["arm", "kind", "rep"]).dropna(axis=1)
    fig, ax = plt.subplots(figsize=(7, 3.5)); (g.T / g.sum(1)).plot.bar(ax=ax); ax.set_ylabel("share of mean |SHAP|"); ax.legend(frameon=False, fontsize=7); savefig(fig, "fig_shap_by_site")
save_csv(pd.DataFrame([dict(block=k, seconds=round(v, 1), device="CPU", mode=MODE) for k, v in TIMES.items()]), SUB["tables"] / "compute.csv")
save_text(json.dumps({"python": sys.version, "sklearn": sklearn.__version__, "shap": shap.__version__, "numpy": np.__version__, "pandas": pd.__version__, "platform": platform.platform()}, indent=1), SUB["config"] / "env_lock.json")
save_text(json.dumps(dict(MODE=MODE, MODEL_VERSION=MODEL_VERSION, P=P, GATES=GATES, K_MAX=K_MAX, HOLDOUT=HOLDOUT, VAL_FRAC=VAL_FRAC, datasets=DATASETS_CONFIRMED), indent=1, default=str), SUB["config"] / "run_config.json")
expected = ["data_audit/linkage.csv", "data_audit/DATA_PROVENANCE.md", "tables/linkage_summary.csv", "tables/source_absent_cells.csv", "tables/shortcut_audit.csv", "tables/site_predictability.csv",
            "tables/nested_cv.csv", "tables/arm_tests.csv", "tables/protocol_inflation.csv", "tables/protocol_tests.csv", "tables/loso.csv", "tables/loso_bootstrap.csv", "tables/site_gap.csv", "tables/linkage_audit.csv", "tables/site_profile.csv", "tables/shortcut_transport.csv",
            "tables/recal_decomposition.csv", "tables/meta_audit_stages.csv", "tables/meta_audit_decomposition.csv",
            "tables/recalibration.csv", "tables/recal_summary.csv", "tables/shap_importance.csv", "tables/shap_stability.csv", "tables/gates.csv", "RESULTS_AUDIT.md"]
if MODE == "PHASE0": expected.append("PHASE0_EFFECT_SIZES.md")
missing = [f for f in expected if not (OUT / f).exists()]
save_csv(pd.DataFrame([dict(file=str(f.relative_to(OUT)), bytes=f.stat().st_size) for f in sorted(OUT.rglob("*")) if f.is_file() and "checkpoints" not in f.parts]), OUT / "RUN_MANIFEST.csv")
zpath = ROOT / f"P13_outputs_{MODE}.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in OUT.rglob("*"):
        if f.is_file() and "checkpoints" not in f.parts: zf.write(f, f.relative_to(OUT.parent))
status(f"DONE {MODE}: {overall} | missing outputs: {missing or 'none'} | ZIP {zpath.name} ({zpath.stat().st_size/1e6:.1f} MB)")
