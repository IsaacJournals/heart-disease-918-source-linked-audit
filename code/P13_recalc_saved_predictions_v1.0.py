# Recomputation on the saved predictions of the full run (no model is fitted). Exploratory, added 26 December 2026.
# Inputs: the three files that P13_pipeline.py writes to project_outputs/predictions in FULL_PAPER_RUN mode
# (loso_preds, nested_oof, protocol), copied to ./in as loso_preds.parquet, nested_oof.parquet, protocol.parquet.
# Outputs: ./out/ladder_unified.csv and ./out/loso_classification.csv (released in results/recalc_26dec).
import pandas as pd, numpy as np, json, sys
from sklearn.metrics import roc_auc_score
from scipy import stats
rng = np.random.default_rng(113); B = 2000
def brier(y, p): return float(np.mean((p - y) ** 2))
def acc(y, p, c=0.5): return float(np.mean((p >= c) == (y == 1)))
def tci(x):
    x = np.asarray(x, float); m = x.mean(); h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)); return m, m - h, m + h
def boot(y, p, f):
    n = len(y); v = []
    for _ in range(B):
        i = rng.integers(0, n, n)
        try: v.append(f(y[i], p[i]))
        except ValueError: pass
    return np.nanpercentile(v, [2.5, 97.5])
out = []
# ---- random split (saved per-seed table) ----
pr = pd.read_parquet('in/protocol.parquet')
for prot in sorted(pr.protocol.unique()):
    g = pr[pr.protocol == prot]
    for met in ('acc', 'auc', 'brier', 'logloss'):
        m, lo, hi = tci(g[met]); out.append(dict(step='random_split', arm='as_published', model='fwc_' + prot, unit='t over 30 seeds', metric=met + ('_tuned_cut' if met == 'acc' else ''), value=m, lo=lo, hi=hi, n=int(g.n_test.iloc[0])))
# ---- nested CV ----
ne = pd.read_parquet('in/nested_oof.parquet')
for (arm, model), g in ne.groupby(['arm', 'model']):
    rows = {k: [] for k in ('auc', 'brier', 'acc_cut0.5')}
    for r, h in g.groupby('repeat'):
        y, p = h.y.values, h.p.values
        rows['auc'].append(roc_auc_score(y, p)); rows['brier'].append(brier(y, p)); rows['acc_cut0.5'].append(acc(y, p))
    for met, v in rows.items():
        m, lo, hi = tci(v); out.append(dict(step='nested_cv', arm=arm, model=model, unit='t over 10 repeats', metric=met, value=m, lo=lo, hi=hi, n=int(g.idx.nunique())))
# ---- LOSO ----
lo_ = pd.read_parquet('in/loso_preds.parquet')
sa = lo_.groupby(['arm', 'model', 'held_out', 'idx'], as_index=False).agg(y=('y', 'first'), p=('p', 'mean'))
cls = []
for (arm, model), g in sa.groupby(['arm', 'model']):
    y, p = g.y.values, g.p.values
    for met, f in (('auc', roc_auc_score), ('brier', brier), ('acc_cut0.5', acc)):
        l, h = boot(y, p, f); out.append(dict(step='loso_pooled_918', arm=arm, model=model, unit='patient bootstrap, no refit', metric=met, value=f(y, p), lo=l, hi=h, n=len(y)))
    hv = {'acc_cut0.5': [], 'brier': []}
    for hosp, k in g.groupby('held_out'):
        yy, pp = k.y.values, k.p.values; pred = pp >= 0.5
        tp = int((pred & (yy == 1)).sum()); fn = int((~pred & (yy == 1)).sum()); tn = int((~pred & (yy == 0)).sum()); fp = int((pred & (yy == 0)).sum())
        hv['acc_cut0.5'].append(acc(yy, pp)); hv['brier'].append(brier(yy, pp))
        sl, sh = boot(yy, pp, lambda a, b: np.mean((b >= 0.5)[a == 1])); pl, ph = boot(yy, pp, lambda a, b: np.mean((b < 0.5)[a == 0]))
        cls.append(dict(arm=arm, model=model, hospital=hosp, n=len(yy), n_pos=tp + fn, n_neg=tn + fp, sensitivity=tp / (tp + fn), sens_lo=sl, sens_hi=sh, specificity=tn / (tn + fp), spec_lo=pl, spec_hi=ph,
                        auc=roc_auc_score(yy, pp) if min(tp + fn, tn + fp) >= 20 else np.nan, brier=brier(yy, pp), acc=acc(yy, pp),
                        **{f'net_benefit_pt{t}': (np.sum((pp >= t) & (yy == 1)) - np.sum((pp >= t) & (yy == 0)) * t / (1 - t)) / len(yy) for t in (0.2, 0.3, 0.5)},
                        **{f'treat_all_pt{t}': (yy.mean() - (1 - yy.mean()) * t / (1 - t)) for t in (0.2, 0.3, 0.5)}))
    for met, v in hv.items(): out.append(dict(step='loso_macro_4_hospitals', arm=arm, model=model, unit='unweighted mean of 4 hospitals', metric=met, value=float(np.mean(v)), lo=np.nan, hi=np.nan, n=len(y)))
L = pd.DataFrame(out); L.to_csv('out/ladder_unified.csv', index=False); C = pd.DataFrame(cls); C.to_csv('out/loso_classification.csv', index=False)
print(L[(L.arm.isin(['as_published', 'repaired']))].round(4).to_string()); print(C[C.arm.isin(['as_published', 'repaired']) & C.model.isin(['fwc_blend', 'ref_lr'])].round(3).to_string())
print('missing outputs: none')
