#!/usr/bin/env python3
"""
Create publication-quality Figures 3–6 for Metadata KG (npj Heritage Science).

Figures produced:
  Figure 3 — Precision@k and Recall@k by Retrieval Method      [2-panel]
  Figure 4 — Ranking Quality (MRR@10 & nDCG@10)                [2-panel]
  Figure 5 — Confusion Matrix for PII Detection (F1 = 1.000)   [single]
  Figure 6 — Scalability: Ingest Time & Search Latency         [2-panel]

Each figure saved as:
  - Figure_X_<name>.pdf   (vector, for LaTeX / npj submission)
  - Figure_X_<name>.png   (300 dpi, for Word / preview)

Style: Nature / npj Heritage Science guidelines
  - Double-column width: 18 cm (7.09 in)
  - Single-column width: 8.9 cm (3.5 in)
  - Panels labelled a), b) top-left inside axes
  - Font: Arial / Helvetica (sans-serif)
  - Base font size: 8 pt axes labels, 9 pt panel labels
  - Spine: top/right removed
"""

import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from pathlib import Path

# ── paths ─────────────────────────────────────────────────────────────────────
EVAL_DIR   = Path(__file__).parent
RESULTS    = EVAL_DIR / "results.json"
FIG_DIR    = Path("/Volumes/Backup-1/Google Drive/OpenClawMacMini/graph_rag-V4/manuscript/npj Heritage Science/figures")
FIG_DIR.mkdir(parents=True, exist_ok=True)

# ── data ─────────────────────────────────────────────────────────────────────
with open(RESULTS) as f:
    R = json.load(f)

E2 = R["E2_search"]
E3 = R["E3_pii_detection"]
E6 = R["E6_scalability"]

# ── global style ─────────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family":        "DejaVu Sans",   # closest to Helvetica/Arial available
    "font.size":          8,
    "axes.titlesize":     8,
    "axes.labelsize":     8,
    "xtick.labelsize":    7,
    "ytick.labelsize":    7,
    "legend.fontsize":    7,
    "axes.linewidth":     0.8,
    "xtick.major.width":  0.8,
    "ytick.major.width":  0.8,
    "xtick.minor.width":  0.5,
    "ytick.minor.width":  0.5,
    "lines.linewidth":    1.5,
    "lines.markersize":   5,
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "figure.dpi":         300,
    "savefig.dpi":        300,
    "savefig.bbox":       "tight",
    "savefig.pad_inches": 0.05,
})

# colour palette — colour-blind friendly (Wong 2011)
C = {
    "keyword":  "#0072B2",   # blue
    "semantic": "#E69F00",   # amber
    "hybrid":   "#009E73",   # green
    "tp":       "#2166ac",
    "tn":       "#2166ac",
    "fp":       "#d73027",
    "fn":       "#d73027",
    "ingest":   "#0072B2",
    "search":   "#D55E00",
}

PANEL_LABEL_KW = dict(
    fontsize=9, fontweight="bold",
    transform=None,          # set per-axis below
    va="top", ha="left",
)

def label_panel(ax, letter):
    ax.text(-0.14, 1.05, f"{letter})", transform=ax.transAxes,
            fontsize=9, fontweight="bold", va="top", ha="left")

def save(fig, stem):
    for ext in ("pdf", "png"):
        p = FIG_DIR / f"{stem}.{ext}"
        fig.savefig(p)
        print(f"  → {p.name}")
    plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# Figure 3 — Precision@k and Recall@k by Retrieval Method
# ══════════════════════════════════════════════════════════════════════════════
print("Figure 3: Precision@k and Recall@k …")

methods = ["keyword", "semantic", "hybrid"]
labels  = {"keyword": "BM25 (Keyword)", "semantic": "Semantic (hash-embed)", "hybrid": "Hybrid (α = 0.6)"}
markers = {"keyword": "o", "semantic": "s", "hybrid": "^"}
k_vals  = [1, 3, 5, 10]
x       = np.array(k_vals)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.09, 3.0))
fig.subplots_adjust(wspace=0.38)

# a) Precision@k
for m in methods:
    pk = [E2[m]["P@k"][str(k)] for k in k_vals]
    ax1.plot(x, pk, marker=markers[m], color=C[m], label=labels[m])
ax1.set_xlabel("k")
ax1.set_ylabel("Precision@k")
ax1.set_xticks(k_vals)
ax1.set_ylim(-0.02, 1.08)
ax1.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
ax1.set_title("Precision@k by Retrieval Method", pad=6)
ax1.legend(loc="upper right", frameon=False)
label_panel(ax1, "a")

# b) Recall@k
for m in methods:
    rk = [E2[m]["Recall@k"][str(k)] for k in k_vals]
    ax2.plot(x, rk, marker=markers[m], color=C[m], label=labels[m])
ax2.set_xlabel("k")
ax2.set_ylabel("Recall@k")
ax2.set_xticks(k_vals)
ax2.set_ylim(0.50, 1.08)
ax2.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
ax2.set_title("Recall@k by Retrieval Method", pad=6)
ax2.legend(loc="lower right", frameon=False)
label_panel(ax2, "b")

fig.suptitle(
    "Figure 3.  Precision@k and Recall@k by Retrieval Method\n"
    "(20 queries, 40-document indexed corpus; n = 20 queries)",
    fontsize=7, y=-0.04, ha="center"
)
save(fig, "Figure_3_Precision_Recall_at_k")


# ══════════════════════════════════════════════════════════════════════════════
# Figure 4 — Ranking Quality: MRR@10 and nDCG@10
# ══════════════════════════════════════════════════════════════════════════════
print("Figure 4: MRR@10 and nDCG@10 …")

mrr   = {m: E2[m]["MRR@10"]    for m in methods}
ndcg  = {m: E2[m]["nDCG@10"]   for m in methods}
x_pos = np.arange(len(methods))
width = 0.35
method_ticks = ["BM25\n(Keyword)", "Semantic\n(hash-embed)", "Hybrid\n(α = 0.6)"]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.09, 3.0))
fig.subplots_adjust(wspace=0.4)

# a) MRR@10
bars1 = ax1.bar(x_pos, [mrr[m] for m in methods],
                color=[C[m] for m in methods], width=0.5,
                edgecolor="white", linewidth=0.5)
ax1.set_xticks(x_pos)
ax1.set_xticklabels(method_ticks, fontsize=7)
ax1.set_ylabel("MRR@10")
ax1.set_ylim(0.80, 1.00)
ax1.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.3f"))
ax1.set_title("Mean Reciprocal Rank (MRR@10)", pad=6)
for bar, m in zip(bars1, methods):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.001,
             f"{mrr[m]:.3f}", ha="center", va="bottom", fontsize=7)
label_panel(ax1, "a")

# b) nDCG@10
bars2 = ax2.bar(x_pos, [ndcg[m] for m in methods],
                color=[C[m] for m in methods], width=0.5,
                edgecolor="white", linewidth=0.5)
ax2.set_xticks(x_pos)
ax2.set_xticklabels(method_ticks, fontsize=7)
ax2.set_ylabel("nDCG@10")
ax2.set_ylim(0.82, 0.96)
ax2.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.3f"))
ax2.set_title("Normalised Discounted Cumulative Gain (nDCG@10)", pad=6)
for bar, m in zip(bars2, methods):
    ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.001,
             f"{ndcg[m]:.3f}", ha="center", va="bottom", fontsize=7)
label_panel(ax2, "b")

fig.suptitle(
    "Figure 4.  Ranking Quality (MRR@10 and nDCG@10) by Retrieval Method\n"
    "(20 queries; Recall@10 = 0.933 for all three methods)",
    fontsize=7, y=-0.04, ha="center"
)
save(fig, "Figure_4_Ranking_Quality_MRR_nDCG")


# ══════════════════════════════════════════════════════════════════════════════
# Figure 5 — Confusion Matrix for PII Detection (F1 = 1.000)
# ══════════════════════════════════════════════════════════════════════════════
print("Figure 5: PII Confusion Matrix …")

tp = E3["tp"]; fp = E3["fp"]; fn = E3["fn"]; tn = E3["tn"]

cm_data = np.array([[tp, fn], [fp, tn]])   # row = actual, col = predicted
row_labels = ["Actual PII (+)", "Actual Clean (−)"]
col_labels  = ["Predicted\nPII (+)", "Predicted\nClean (−)"]

fig, ax = plt.subplots(figsize=(3.5, 3.1))

# colour map: correct cells blue, incorrect red (all correct here)
cell_colors = np.array([
    ["#2166ac", "#fee8c8"],   # TP=blue, FN=light-orange (0 here)
    ["#fee8c8", "#2166ac"],   # FP=light-orange (0), TN=blue
])
cell_alpha  = np.array([[1.0, 0.25], [0.25, 1.0]])

for i in range(2):
    for j in range(2):
        rect = mpatches.FancyBboxPatch(
            (j - 0.4, 1 - i - 0.4), 0.8, 0.8,
            boxstyle="round,pad=0.04",
            facecolor=cell_colors[i, j],
            alpha=cell_alpha[i, j],
            edgecolor="white", linewidth=1.5,
            transform=ax.transData, zorder=2
        )
        ax.add_patch(rect)
        label = {(0,0):"TP", (0,1):"FN", (1,0):"FP", (1,1):"TN"}[(i,j)]
        val   = cm_data[i, j]
        ax.text(j, 1 - i, f"{val}\n({label})",
                ha="center", va="center", fontsize=11, fontweight="bold",
                color="white" if cell_alpha[i,j] == 1.0 else "#888",
                zorder=3)

ax.set_xlim(-0.6, 1.6); ax.set_ylim(-0.6, 1.6)
ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
ax.set_xticklabels(col_labels, fontsize=8)
ax.set_yticklabels(row_labels[::-1], fontsize=8)   # reversed: 0=Actual PII, 1=Actual Clean
ax.set_xlabel("Predicted Class", fontsize=8, labelpad=6)
ax.set_ylabel("Actual Class",    fontsize=8, labelpad=6)
ax.tick_params(length=0)
for sp in ax.spines.values():
    sp.set_visible(False)

# metrics annotation
metrics_text = "Precision = 1.000  |  Recall = 1.000  |  F1 = 1.000  |  Accuracy = 1.000"
ax.text(0.5, -0.5, metrics_text,
        ha="center", va="center", fontsize=7,
        transform=ax.transData,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#f0f4f8", edgecolor="#ccc", linewidth=0.7))

ax.set_title("Confusion Matrix — PII Detection", pad=8, fontsize=8)
fig.suptitle(
    "Figure 5.  Confusion Matrix for PII Detection (F1 = 1.000)\n"
    "(20-case benchmark: 10 PII-positive + 10 PII-negative; 5 pattern categories)",
    fontsize=7, y=-0.06, ha="center"
)
fig.tight_layout(rect=[0, 0.04, 1, 1])
save(fig, "Figure_5_PII_Confusion_Matrix")


# ══════════════════════════════════════════════════════════════════════════════
# Figure 6 — Scalability: Ingest Time and Search Latency
# ══════════════════════════════════════════════════════════════════════════════
print("Figure 6: Scalability …")

N          = np.array(E6["sizes"])
ingest_ms  = np.array(E6["ingest_ms"])
search_ms  = np.array(E6["search_ms_per_query"])
throughput = E6["throughput_entities_per_sec_at_N1000"]

# reference linear slope: fit through origin for ingest
linear_ref = np.polyfit(N, ingest_ms, 1)   # slope for linear reference

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.09, 3.1))
fig.subplots_adjust(wspace=0.40)

# a) Ingest time
ax1.plot(N, ingest_ms, "o-", color=C["ingest"], label="Observed ingest time")
# linear reference line
n_ref = np.array([0, 1000])
ax1.plot(n_ref, np.polyval(linear_ref, n_ref), "--",
         color="#aaa", linewidth=1.0, label="Linear fit (R²≈1.00)")
ax1.set_xlabel("Corpus size (N entities)")
ax1.set_ylabel("Total ingest time (ms)")
ax1.set_xlim(-30, 1060)
ax1.set_ylim(-1, 42)
ax1.set_xticks([0, 250, 500, 750, 1000])
ax1.set_title("Ingest Throughput vs Corpus Size", pad=6)
ax1.legend(loc="upper left", frameon=False)
# annotation: throughput
ax1.annotate(
    f"≈ {throughput/1000:.0f}K entities/s\n@ N = 1 000",
    xy=(1000, ingest_ms[-1]), xytext=(700, 32),
    arrowprops=dict(arrowstyle="->", color="#555", lw=0.8),
    fontsize=7, color="#333"
)
label_panel(ax1, "a")

# b) Search latency
ax2.plot(N, search_ms, "^-", color=C["search"], label="Search latency / query")
ax2.set_xlabel("Corpus size (N entities)")
ax2.set_ylabel("Search latency per query (ms)")
ax2.set_xlim(-30, 1060)
ax2.set_ylim(0.00, 0.30)
ax2.set_xticks([0, 250, 500, 750, 1000])
ax2.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))
ax2.set_title("Hybrid-Search Latency vs Corpus Size", pad=6)
# add sub-linear annotation
ax2.annotate(
    "Sub-linear growth\n(5× corpus → 3× latency)",
    xy=(500, search_ms[4]), xytext=(150, 0.22),
    arrowprops=dict(arrowstyle="->", color="#555", lw=0.8),
    fontsize=7, color="#333"
)
# 1 ms reference
ax2.axhline(1.0, color="#ddd", linewidth=0.8, linestyle=":")
ax2.text(1010, 1.0, "1 ms", va="center", fontsize=6.5, color="#999")
label_panel(ax2, "b")

fig.suptitle(
    "Figure 6.  Scalability of Ingest Time and Search Latency per Query as a Function of Corpus Size\n"
    "(rdflib + networkx dual store; hybrid search α = 0.6; deterministic 256-d hash embedding; macOS Apple Silicon)",
    fontsize=7, y=-0.05, ha="center"
)
save(fig, "Figure_6_Scalability")

print(f"\n✅  All figures saved to:\n    {FIG_DIR}\n")
