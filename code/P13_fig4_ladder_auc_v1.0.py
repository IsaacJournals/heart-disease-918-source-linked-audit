#!/usr/bin/env python3
"""Fig. 4 of the manuscript: AUC at each step of the ladder, blend and logistic reference.

Reads only saved result tables of this repository (no model is fitted):
  results/recalc_26dec/ladder_unified.csv                      (blend, all steps; logistic, nested CV and held-out steps)
  results/addon_26dec/tables/lr_random_split_summary.csv       (logistic, random split; add-on run of 26 December 2026)
Writes fig4.csv (values as drawn, three decimals), fig4.png (300 dpi), fig4.svg, fig4.pdf and fig4_source.json.

Usage: python3 code/P13_fig4_ladder_auc_v1.0.py [output_folder]
"""
import hashlib, json, os, sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results", "addon_26dec", "figures")
os.makedirs(OUT, exist_ok=True)
L = pd.read_csv(os.path.join(ROOT, "results", "recalc_26dec", "ladder_unified.csv"))
S = pd.read_csv(os.path.join(ROOT, "results", "addon_26dec", "tables", "lr_random_split_summary.csv")).set_index("metric")

def lad(step, arm, model):
    r = L[(L.step == step) & (L.arm == arm) & (L.model == model) & (L.metric == "auc")]
    assert len(r) == 1, (step, arm, model, len(r))
    r = r.iloc[0]
    return float(r.value), float(r.lo), float(r.hi)

rows = [
    ("Random split", "Blend") + lad("random_split", "as_published", "fwc_safe"),
    ("Random split", "Logistic", float(S.loc["auc", "mean"]), float(S.loc["auc", "naive_lo"]), float(S.loc["auc", "naive_hi"])),
    ("Nested CV", "Blend") + lad("nested_cv", "as_published", "fwc_blend"),
    ("Nested CV", "Logistic") + lad("nested_cv", "as_published", "ref_lr"),
    ("Held-out hospital", "Blend") + lad("loso_pooled_918", "as_published", "fwc_blend"),
    ("Held-out hospital", "Logistic") + lad("loso_pooled_918", "as_published", "ref_lr"),
    ("Held-out repaired", "Blend") + lad("loso_pooled_918", "repaired", "fwc_blend"),
    ("Held-out repaired", "Logistic") + lad("loso_pooled_918", "repaired", "ref_lr"),
]
D = pd.DataFrame(rows, columns=["step", "model", "auc", "lo", "hi"])
D[["auc", "lo", "hi"]] = D[["auc", "lo", "hi"]].round(3)
csv_path = os.path.join(OUT, "fig4.csv")
D.to_csv(csv_path, index=False)

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"], "font.size": 10})
fig, ax = plt.subplots(figsize=(6.5, 3.6))
steps = list(dict.fromkeys(D.step)); models = ["Blend", "Logistic"]; colours = {"Blend": "#1F4E79", "Logistic": "#009E73"}
w = 0.37
for j, m in enumerate(models):
    d = D[D.model == m].set_index("step").loc[steps]
    x = [i + (j - 0.5) * (w + 0.03) for i in range(len(steps))]
    ax.bar(x, d.auc, width=w, color=colours[m], edgecolor="black", linewidth=0.6, label=m, zorder=2)
    ax.errorbar(x, d.auc, yerr=[d.auc - d.lo, d.hi - d.auc], fmt="none", ecolor="black", elinewidth=1, capsize=2.5, zorder=3)
    for xi, v, h in zip(x, d.auc, d.hi):
        ax.text(xi, h + 0.02, f"{v:.3f}", ha="center", va="bottom", fontsize=8)
ax.set_xticks(range(len(steps))); ax.set_xticklabels(steps); ax.set_ylabel("AUC"); ax.set_ylim(0, 1.08)
ax.yaxis.grid(True, alpha=0.25, zorder=0); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False, fontsize=8)
fig.tight_layout()
for ext in ("png", "svg", "pdf"):
    fig.savefig(os.path.join(OUT, "fig4." + ext), dpi=300)
json.dump({"csv": "fig4.csv", "sha256": hashlib.sha256(open(csv_path, "rb").read()).hexdigest(),
           "x": "step", "y": "auc", "group": "model",
           "values": [{"x": r.step, "group": r.model, "value": r.auc, "lo": r.lo, "hi": r.hi} for r in D.itertuples()]},
          open(os.path.join(OUT, "fig4_source.json"), "w"), indent=1)
print(D.to_string(index=False))
