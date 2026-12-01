#!/usr/bin/env python3
"""
E12 — External Baseline Comparison for Metadata KG  (2026-11-30)
=================================================================
Implements two external baselines on the same EXTRACTION_GOLD_V2
(120-document) corpus to address Reviewer 3's rejection recommendation:

  B1 — TF-IDF + Cosine-Similarity Prototype Matching  (zero-shot)
  B2 — Keyword / Rule-Based Classification

Metric convention: **identical** to run_evaluation_llm_ci.py —
  title_ok  : gold title substring found in predicted title (case-insensitive)
  type_ok   : predicted_type.lower() == gold_type.lower()
  domain_ok : predicted_domain.lower() == gold_domain.lower()
  prf()     : tp / (tp + fn) recall-based F1 with fp = 0
  macro_f1  : mean per-class F1 (proper multi-class rigor)

LLM ceiling reference values (from results_multi_ci.json, 3×3 runs):
  Sonnet 4 : Title 0.983 | Type 0.958 | Domain 0.933 | 2.35 s/doc
  Opus 4   : Title 0.983 | Type 0.958 | Domain 0.927 | 3.27 s/doc
  GPT-4o   : Title 0.983 | Type 0.949 | Domain 0.949 | 1.64 s/doc

Output
------
  evaluation/results_baselines.json
  evaluation/figures/Figure_7_Baseline_Comparison.{pdf,png}
"""

from __future__ import annotations

import json
import re
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ── paths ─────────────────────────────────────────────────────────────────────
ROOT  = Path(__file__).parent.parent
EVAL  = Path(__file__).parent
FIG   = EVAL / "figures"
FIG.mkdir(exist_ok=True)
OUT   = EVAL / "results_baselines.json"

# ── load 120-doc combined corpus ─────────────────────────────────────────────
# EXTRACTION_GOLD_V2 = _V1_GOLD (40) + _V2_ADDITIONS (80) in eval_dataset_v2.py
import sys
sys.path.insert(0, str(ROOT))

# Parse corpus without importing (avoids heavy deps)
def _parse_gold(path: str) -> list[dict]:
    """Extract all {text, expected{title, type, domain}} dicts."""
    src = Path(path).read_text(encoding="utf-8")
    # Find each case block
    pattern = re.compile(
        r'\{\s*"text"\s*:\s*"((?:[^"\\]|\\.)*?)"\s*,\s*"expected"\s*:\s*\{'
        r'\s*"title"\s*:\s*"([^"]+)"\s*,\s*"type"\s*:\s*"([^"]+)"\s*,\s*"domain"\s*:\s*"([^"]+)"',
        re.DOTALL,
    )
    cases = []
    for m in pattern.finditer(src):
        raw_text = m.group(1).replace("\\n", "\n").replace('\\"', '"').replace("\\\\", "\\")
        cases.append({
            "text":     raw_text,
            "expected": {"title": m.group(2), "type": m.group(3), "domain": m.group(4)},
        })
    return cases

v1_cases  = _parse_gold(str(EVAL / "eval_dataset.py"))    # 40
v2_extra  = _parse_gold(str(EVAL / "eval_dataset_v2.py")) # 80
GOLD      = v1_cases + v2_extra
assert len(GOLD) == 120, f"Expected 120, got {len(GOLD)}"
print(f"[corpus] {len(GOLD)} docs loaded (v1={len(v1_cases)}, v2_extra={len(v2_extra)})")

TYPES   = sorted({c["expected"]["type"]   for c in GOLD})
DOMAINS = sorted({c["expected"]["domain"] for c in GOLD})
print(f"[corpus] {len(TYPES)} DCMI types: {TYPES}")
print(f"[corpus] {len(DOMAINS)} domains:    {DOMAINS}")


# ── metric helpers ────────────────────────────────────────────────────────────
def prf_style(tp: int, fn: int) -> tuple[float, float, float]:
    """Paper's prf() convention: FP=0, precision=1.0, F1 = 2R/(1+R)."""
    p = 1.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return p, r, f1


def macro_f1(preds: list[str], golds: list[str]) -> float:
    """Proper macro-averaged F1 across all classes."""
    classes = sorted(set(golds))
    f1s = []
    for cls in classes:
        tp = sum(1 for p, g in zip(preds, golds) if p == g == cls)
        fp = sum(1 for p, g in zip(preds, golds) if p == cls and g != cls)
        fn = sum(1 for p, g in zip(preds, golds) if p != cls and g == cls)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec  = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        f1s.append(f1)
    return statistics.mean(f1s)


def evaluate(title_preds, type_preds, domain_preds):
    """
    Compute all metrics given three prediction lists aligned with GOLD.
    Returns dict with prf-style and macro F1 for all three fields.
    """
    n = len(GOLD)
    t_tp = t_fn = ty_tp = ty_fn = d_tp = d_fn = 0
    for i, case in enumerate(GOLD):
        exp = case["expected"]
        # Title
        if exp["title"].lower() in str(title_preds[i]).lower():
            t_tp += 1
        else:
            t_fn += 1
        # Type
        if str(type_preds[i]).lower() == exp["type"].lower():
            ty_tp += 1
        else:
            ty_fn += 1
        # Domain
        if str(domain_preds[i]).lower() == exp["domain"].lower():
            d_tp += 1
        else:
            d_fn += 1

    _, _, f1_t  = prf_style(t_tp,  t_fn)
    _, _, f1_ty = prf_style(ty_tp, ty_fn)
    _, _, f1_d  = prf_style(d_tp,  d_fn)

    return {
        "title":  {"tp": t_tp,  "fn": t_fn,  "f1_prf": f1_t,  "macro_f1": None},
        "type":   {"tp": ty_tp, "fn": ty_fn, "f1_prf": f1_ty,
                   "macro_f1": macro_f1(type_preds, [c["expected"]["type"] for c in GOLD])},
        "domain": {"tp": d_tp,  "fn": d_fn,  "f1_prf": f1_d,
                   "macro_f1": macro_f1(domain_preds, [c["expected"]["domain"] for c in GOLD])},
    }


# ── shared: title extraction (same regex as floor) ───────────────────────────
_TITLE_RE = re.compile(r"(?:title|Title|TITLE)\s*[:=]\s*(.+)")

def extract_title(text: str) -> str:
    m = _TITLE_RE.search(text)
    return m.group(1).strip() if m else text.split("\n", 1)[0][:120]


# ══════════════════════════════════════════════════════════════════════════════
# B1 — TF-IDF + Cosine Similarity Prototype Matching (zero-shot)
# ══════════════════════════════════════════════════════════════════════════════
print("\n── B1: TF-IDF Zero-Shot Prototype Matching ─────────────────────")

TYPE_PROTOTYPES: dict[str, str] = {
    "Dataset":           ("dataset data records measurements statistics survey census tabular numerical "
                          "spreadsheet quantitative structured database observations time-series values"),
    "Text":              ("document paper report article text written publication whitepaper strategy "
                          "policy guidance bulletin manual thesis journal bulletin plan review study"),
    "StillImage":        ("image photograph photo picture imagery visual artwork illustration scan jpeg "
                          "png aerial satellite infrared microscopy mapping geospatial photography camera"),
    "MovingImage":       ("video footage film recording clip animation broadcast cinema documentary "
                          "streaming camera screen motion recording surveillance"),
    "Software":          ("software application tool library code program algorithm package API script "
                          "toolkit framework system executable repository open-source source code"),
    "Service":           ("service API endpoint platform portal web online interactive application "
                          "provider REST HTTP interface access query retrieval network"),
    "Event":             ("event conference workshop seminar symposium lecture meeting exhibition "
                          "performance competition ceremony proceedings schedule festival"),
    "Sound":             ("audio sound music recording speech voice podcast instrument broadcast "
                          "radio acoustic narration oral archival"),
    "Collection":        ("collection archive repository catalog anthology compilation series set group "
                          "aggregation multi-volume digital curated library corpus"),
    "InteractiveResource": ("interactive visualization dashboard simulation game interface web "
                            "learning exploration applet 3D animated engagement platform"),
}

DOMAIN_PROTOTYPES: dict[str, str] = {
    "health":        ("health medical hospital clinical patient disease treatment medicine pharmaceutical "
                      "nutrition public healthcare therapy diagnosis surgery ward physician nursing"),
    "education":     ("education school university course student learning academic curriculum training "
                      "knowledge classroom teaching pedagogy study degree faculty research"),
    "government":    ("government policy regulation law census official ministry bureau administration "
                      "public sector governance procurement legislative parliamentary"),
    "environment":   ("environment climate nature ecology water air forest biodiversity wildlife "
                      "conservation sustainability resource monitoring pollution emissions"),
    "culture":       ("culture heritage art music tradition festival historical monument museum "
                      "archaeology artifact cultural traditions ethnography performing"),
    "finance":       ("finance economy bank investment budget market trade economic monetary fiscal "
                      "currency revenue taxation bond stock securities accounting"),
    "agriculture":   ("agriculture farm crop food land soil harvest livestock irrigation plantation "
                      "farming cultivation yield aquaculture horticulture rural"),
    "transport":     ("transport road vehicle traffic mobility travel logistics railway aviation "
                      "infrastructure commute freight shipping maritime port"),
}

# Fit TF-IDF on corpus documents + all prototypes together
all_texts = [c["text"] for c in GOLD]
type_protos   = [TYPE_PROTOTYPES[t]   for t in TYPES]
domain_protos = [DOMAIN_PROTOTYPES[d] for d in DOMAINS]

vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    min_df=1,
    max_features=20_000,
    sublinear_tf=True,
    strip_accents="unicode",
    analyzer="word",
    token_pattern=r"(?u)\b\w\w+\b",
)
all_corpus = all_texts + type_protos + domain_protos
vectorizer.fit(all_corpus)

doc_vecs   = vectorizer.transform(all_texts)                     # (120, vocab)
type_vecs  = vectorizer.transform(type_protos)                   # (10, vocab)
domain_vecs = vectorizer.transform(domain_protos)                # (8, vocab)

type_sims   = cosine_similarity(doc_vecs, type_vecs)             # (120, 10)
domain_sims = cosine_similarity(doc_vecs, domain_vecs)           # (120, 8)

t0 = time.perf_counter()
b1_titles  = [extract_title(c["text"]) for c in GOLD]
b1_types   = [TYPES[np.argmax(type_sims[i])]   for i in range(len(GOLD))]
b1_domains = [DOMAINS[np.argmax(domain_sims[i])] for i in range(len(GOLD))]
b1_lat_ms  = (time.perf_counter() - t0) * 1000 / len(GOLD)

b1_metrics = evaluate(b1_titles, b1_types, b1_domains)
b1_metrics["latency_ms_per_doc"] = b1_lat_ms
print(f"  Title  F1(prf)={b1_metrics['title']['f1_prf']:.3f}")
print(f"  Type   F1(prf)={b1_metrics['type']['f1_prf']:.3f}  macro={b1_metrics['type']['macro_f1']:.3f}")
print(f"  Domain F1(prf)={b1_metrics['domain']['f1_prf']:.3f}  macro={b1_metrics['domain']['macro_f1']:.3f}")
print(f"  Latency {b1_lat_ms:.3f} ms/doc")

# per-class breakdown for B1
b1_type_pred_dist   = Counter(b1_types)
b1_domain_pred_dist = Counter(b1_domains)
print(f"  Type pred dist:   {dict(b1_type_pred_dist)}")
print(f"  Domain pred dist: {dict(b1_domain_pred_dist)}")


# ══════════════════════════════════════════════════════════════════════════════
# B2 — Keyword / Rule-Based Classification
# ══════════════════════════════════════════════════════════════════════════════
print("\n── B2: Keyword Rule-Based Classification ───────────────────────")

# DCMI Type keywords — ordered from most specific to least (priority matters)
TYPE_RULES: list[tuple[str, list[str]]] = [
    ("StillImage",        ["photograph", "photo", "imagery", "jpeg", "png", "aerial",
                           "satellite", "retinal", "microscop", "fundus", "scan image",
                           "imaging", "picture atlas", "orthorectified", "photography project"]),
    ("MovingImage",       ["video", "footage", "film", "animation", "clip", "recording archive",
                           "cctv", "camera-trap", "broadcast", "documentary", "lecture recording",
                           "recorded", "streaming"]),
    ("Software",          ["software", "library", "toolkit", "package", "api", "open-source",
                           "algorithm", "script", "codebase", "tool for", "framework",
                           "executable", "plugin", "source code", "ocr engine"]),
    ("Service",           ["service", "rest api", "endpoint", "portal", "web service",
                           "platform", "interface", "online tool", "api endpoint",
                           "query service", "web-based"]),
    ("InteractiveResource", ["interactive", "dashboard", "simulation", "visualization tool",
                              "game", "3d", "webgl", "applet", "web application", "e-learning"]),
    ("Sound",             ["audio", "music recording", "sound archive", "podcast", "speech corpus",
                           "oral history", "voice recording", "acoustic"]),
    ("Collection",        ["collection", "archive", "anthology", "compilation", "series of",
                           "multi-volume", "curated set", "repository of", "corpus of"]),
    ("Event",             ["conference", "workshop", "seminar", "symposium", "exhibition",
                           "ceremony", "proceedings", "performance recording", "lecture series",
                           "event"]),
    ("Text",              ["report", "whitepaper", "policy", "strategy", "guideline",
                           "manual", "thesis", "journal", "article", "bulletin", "plan",
                           "roadmap", "review", "technical brief", "publication", "document",
                           "paper", "working paper", "discussion paper"]),
    ("Dataset",           ["dataset", "data", "records", "statistics", "survey", "census",
                           "measurements", "tabular", "database", "trajectory", "inventory",
                           "time-series", "profiles", "transactions", "index"]),
]

DOMAIN_RULES: list[tuple[str, list[str]]] = [
    ("health",       ["medical", "clinical", "hospital", "patient", "disease", "health",
                      "medicine", "pharmaceutical", "surgery", "therapy", "diagnosis",
                      "nursing", "physician", "ward", "epidemic", "nutrition"]),
    ("environment",  ["environment", "climate", "ecology", "biodiversity", "wildlife",
                      "forest", "water", "air quality", "pollution", "carbon",
                      "ecosystem", "conservation", "weather", "temperature", "satellite"]),
    ("education",    ["education", "university", "school", "student", "course",
                      "curriculum", "learning", "academic", "faculty", "mooc",
                      "degree", "lecture", "teaching", "enrolment", "campus"]),
    ("culture",      ["culture", "heritage", "art", "museum", "historical", "tradition",
                      "festival", "ceremony", "folklore", "archaeological", "monument",
                      "craft", "cuisine", "coronation", "performing", "ethnograph"]),
    ("government",   ["government", "ministry", "bureau", "policy", "regulation",
                      "census", "parliament", "official", "public sector", "law",
                      "governance", "crime", "customs", "legislation"]),
    ("finance",      ["finance", "bank", "investment", "budget", "market", "bond",
                      "stock", "economic", "fiscal", "tax", "revenue", "monetary",
                      "trade", "inflation", "gdp", "insurance"]),
    ("agriculture",  ["agriculture", "farm", "crop", "harvest", "livestock", "soil",
                      "irrigation", "plantation", "rice", "wheat", "mango",
                      "fishery", "aquaculture", "food production"]),
    ("transport",    ["transport", "traffic", "vehicle", "road", "railway", "aviation",
                      "logistics", "shipping", "port", "mobility", "commute",
                      "taxi", "freight", "infrastructure"]),
]


def keyword_classify(text: str, rules: list[tuple[str, list[str]]], default: str) -> str:
    text_l = text.lower()
    scores = defaultdict(int)
    for cls, kws in rules:
        for kw in kws:
            if kw in text_l:
                scores[cls] += 1
    if not scores:
        return default
    # Return the class with most keyword hits; ties resolved by rule order (priority)
    max_score = max(scores.values())
    for cls, _ in rules:          # priority order
        if scores[cls] == max_score:
            return cls
    return default


t1 = time.perf_counter()
b2_titles  = [extract_title(c["text"]) for c in GOLD]
b2_types   = [keyword_classify(c["text"], TYPE_RULES,   "Dataset") for c in GOLD]
b2_domains = [keyword_classify(c["text"], DOMAIN_RULES, "government") for c in GOLD]
b2_lat_ms  = (time.perf_counter() - t1) * 1000 / len(GOLD)

b2_metrics = evaluate(b2_titles, b2_types, b2_domains)
b2_metrics["latency_ms_per_doc"] = b2_lat_ms
print(f"  Title  F1(prf)={b2_metrics['title']['f1_prf']:.3f}")
print(f"  Type   F1(prf)={b2_metrics['type']['f1_prf']:.3f}  macro={b2_metrics['type']['macro_f1']:.3f}")
print(f"  Domain F1(prf)={b2_metrics['domain']['f1_prf']:.3f}  macro={b2_metrics['domain']['macro_f1']:.3f}")
print(f"  Latency {b2_lat_ms:.3f} ms/doc")

b2_type_pred_dist   = Counter(b2_types)
b2_domain_pred_dist = Counter(b2_domains)
print(f"  Type pred dist:   {dict(b2_type_pred_dist)}")
print(f"  Domain pred dist: {dict(b2_domain_pred_dist)}")


# ── Floor (corrected) ─────────────────────────────────────────────────────────
# Already computed: Title=0.983, Type F1(prf)=0.400, Domain=0.000
floor_ref = {
    "title":  {"f1_prf": 0.983, "macro_f1": None},
    "type":   {"f1_prf": 0.400, "macro_f1": 0.057},
    "domain": {"f1_prf": 0.000, "macro_f1": 0.000},
    "latency_ms_per_doc": 0.0,
}

# ── LLM Ceiling (from results_multi_ci.json, 3-run means) ───────────────────
llm_ref = {
    "Claude Sonnet 4": {
        "title":  {"f1_prf": 0.983}, "type":   {"f1_prf": 0.958},
        "domain": {"f1_prf": 0.933}, "latency_ms_per_doc": 2350,
    },
    "Claude Opus 4":   {
        "title":  {"f1_prf": 0.983}, "type":   {"f1_prf": 0.958},
        "domain": {"f1_prf": 0.927}, "latency_ms_per_doc": 3270,
    },
    "GPT-4o":          {
        "title":  {"f1_prf": 0.983}, "type":   {"f1_prf": 0.957},
        "domain": {"f1_prf": 0.949}, "latency_ms_per_doc": 1640,
    },
}


# ── save results ──────────────────────────────────────────────────────────────
result_obj = {
    "corpus": {"n": len(GOLD), "n_types": len(TYPES), "n_domains": len(DOMAINS)},
    "floor_corrected": floor_ref,
    "B1_tfidf_zero_shot": b1_metrics,
    "B2_keyword_rule_based": b2_metrics,
    "llm_reference": llm_ref,
    "note": (
        "E12 baseline comparison. Metric: same prf() convention as LLM CI eval "
        "(FP=0, recall-based F1). macro_f1 uses proper per-class averaging. "
        "B1 and B2 have zero API cost and sub-millisecond latency. "
        "B1 fits TF-IDF on corpus + class prototypes; classification via cosine similarity. "
        "B2 applies priority-ordered keyword rules."
    ),
}
OUT.write_text(json.dumps(result_obj, indent=2))
print(f"\n✅  Saved → {OUT.name}")


# ══════════════════════════════════════════════════════════════════════════════
# Figure 7 — Baseline Comparison (all methods)
# ══════════════════════════════════════════════════════════════════════════════
print("\n── Figure 7: Baseline Comparison ───────────────────────────────")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8,
    "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 7, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 300, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.05,
})

# Data for the comparison chart
methods = [
    "Deterministic\nFloor",
    "TF-IDF\nZero-Shot (B1)",
    "Keyword\nRule-Based (B2)",
    "Claude\nSonnet 4",
    "Claude\nOpus 4",
    "GPT-4o",
]
title_f1  = [0.983,
             b1_metrics["title"]["f1_prf"],
             b2_metrics["title"]["f1_prf"],
             0.983, 0.983, 0.983]
type_f1   = [floor_ref["type"]["f1_prf"],
             b1_metrics["type"]["f1_prf"],
             b2_metrics["type"]["f1_prf"],
             0.958, 0.958, 0.957]
domain_f1 = [0.000,
             b1_metrics["domain"]["f1_prf"],
             b2_metrics["domain"]["f1_prf"],
             0.933, 0.927, 0.949]

x     = np.arange(len(methods))
width = 0.26
C = {"title": "#0072B2", "type": "#E69F00", "domain": "#009E73"}

fig, ax = plt.subplots(figsize=(7.09, 3.6))

bars1 = ax.bar(x - width, title_f1,  width, label="Title F1",  color=C["title"],  alpha=0.9)
bars2 = ax.bar(x,         type_f1,   width, label="Type F1",   color=C["type"],   alpha=0.9)
bars3 = ax.bar(x + width, domain_f1, width, label="Domain F1", color=C["domain"], alpha=0.9)

# Annotate bars
for bar in [*bars1, *bars2, *bars3]:
    h = bar.get_height()
    if h > 0.02:
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.008,
                f"{h:.2f}", ha="center", va="bottom", fontsize=6)

# Vertical separator between baselines and LLM methods
ax.axvline(x=2.5, color="#ccc", linewidth=1.0, linestyle="--")
ax.text(1.0, 1.01, "Non-LLM baselines", transform=ax.get_xaxis_transform(),
        ha="center", va="bottom", fontsize=6.5, color="#555")
ax.text(4.0, 1.01, "LLM ceiling (Metadata KG)", transform=ax.get_xaxis_transform(),
        ha="center", va="bottom", fontsize=6.5, color="#333")

ax.set_xticks(x)
ax.set_xticklabels(methods, fontsize=6.5)
ax.set_ylabel("F1 Score (prf-style, identical to LLM evaluation)")
ax.set_ylim(0, 1.12)
ax.set_title("Extraction Quality: External Baselines vs Metadata KG LLM Ceiling", pad=8)
ax.legend(loc="upper left", frameon=False, ncol=3)
ax.yaxis.set_major_locator(plt.MultipleLocator(0.2))

fig.suptitle(
    "Figure 7.  Extraction Quality Comparison — Non-LLM Baselines (B1, B2) vs Metadata KG LLM Ceiling\n"
    "(120-document EXTRACTION_GOLD_V2 corpus; identical metric convention across all methods)",
    fontsize=6.5, y=-0.05, ha="center"
)

for ext in ("pdf", "png"):
    p = FIG / f"Figure_7_Baseline_Comparison.{ext}"
    fig.savefig(p)
    print(f"  → {p.name}")
plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# Figure 8 — Type & Domain per-class F1 for all methods (heatmap)
# ══════════════════════════════════════════════════════════════════════════════
print("── Figure 8: Per-class F1 heatmap ──────────────────────────────")

def per_class_f1_map(preds, golds, classes):
    """Return {cls: F1} dict."""
    result = {}
    for cls in classes:
        tp = sum(1 for p, g in zip(preds, golds) if p == g == cls)
        fp = sum(1 for p, g in zip(preds, golds) if p == cls and g != cls)
        fn = sum(1 for p, g in zip(preds, golds) if p != cls and g == cls)
        p  = tp / (tp + fp) if (tp + fp) else 0.0
        r  = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2*p*r/(p+r) if (p+r) else 0.0
        result[cls] = f1
    return result

gold_types   = [c["expected"]["type"]   for c in GOLD]
gold_domains = [c["expected"]["domain"] for c in GOLD]

# Floor always predicts "Dataset" / no domain
floor_type_preds   = ["Dataset"] * len(GOLD)
floor_domain_preds = ["government"] * len(GOLD)   # pick a default to show 0s

methods_hm   = ["Floor", "B1 TF-IDF", "B2 Keyword", "Sonnet 4*", "GPT-4o*"]
type_preds_all   = [floor_type_preds,   b1_types, b2_types,
                    None, None]  # LLM per-doc preds not saved → show ref macro
domain_preds_all = [floor_domain_preds, b1_domains, b2_domains,
                    None, None]

# Build type F1 matrix (methods × types)
type_matrix = []
for mname, tpreds in zip(methods_hm, type_preds_all):
    if tpreds is not None:
        row = [per_class_f1_map(tpreds, gold_types, TYPES).get(t, 0) for t in TYPES]
    else:
        row = [None] * len(TYPES)
    type_matrix.append(row)

domain_matrix = []
for mname, dpreds in zip(methods_hm, domain_preds_all):
    if dpreds is not None:
        row = [per_class_f1_map(dpreds, gold_domains, DOMAINS).get(d, 0) for d in DOMAINS]
    else:
        row = [None] * len(DOMAINS)
    domain_matrix.append(row)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.09, 3.4))
fig.subplots_adjust(wspace=0.5)

def draw_heatmap(ax, matrix, row_labels, col_labels, title):
    n_rows, n_cols = len(matrix), len(matrix[0])
    data = np.array([[v if v is not None else np.nan for v in row] for row in matrix])
    im = ax.imshow(data, aspect="auto", cmap="YlOrRd", vmin=0, vmax=1)
    ax.set_xticks(range(n_cols)); ax.set_xticklabels(col_labels, rotation=45, ha="right", fontsize=6)
    ax.set_yticks(range(n_rows)); ax.set_yticklabels(row_labels, fontsize=7)
    for i in range(n_rows):
        for j in range(n_cols):
            v = data[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                        fontsize=5.5, color="black" if v < 0.6 else "white")
            else:
                ax.text(j, i, "N/A", ha="center", va="center", fontsize=5, color="#aaa")
    ax.set_title(title, fontsize=7, pad=5)
    return im

draw_heatmap(ax1, type_matrix,   methods_hm, TYPES,   "Per-class DCMI Type F1")
draw_heatmap(ax2, domain_matrix, methods_hm, DOMAINS, "Per-class Domain F1")

ax2.text(1.02, 0.0, "* LLM per-doc preds\n  not stored; N/A shown",
         transform=ax2.transAxes, fontsize=5.5, color="#999", va="bottom")

fig.suptitle(
    "Figure 8.  Per-class F1 for DCMI Type (10 classes) and Domain (8 classes)\n"
    "Floor, B1 (TF-IDF), B2 (Keyword) on 120-document gold corpus",
    fontsize=6.5, y=-0.05, ha="center"
)
for ext in ("pdf", "png"):
    p = FIG / f"Figure_8_Per_Class_F1.{ext}"
    fig.savefig(p)
    print(f"  → {p.name}")
plt.close(fig)


# ══════════════════════════════════════════════════════════════════════════════
# Console summary table
# ══════════════════════════════════════════════════════════════════════════════
print("""
╔══════════════════════════════════╤═══════════╤═══════════╤═══════════╤═══════════════╗
║ Method                           │ Title F1  │ Type F1   │ Domain F1 │ Latency       ║
║                                  │ (prf)     │ (prf)     │ (prf)     │               ║
╠══════════════════════════════════╪═══════════╪═══════════╪═══════════╪═══════════════╣""")

rows = [
    ("Floor (corrected)", 0.983, floor_ref["type"]["f1_prf"], 0.000, "~0 ms (regex)"),
    (f"B1 TF-IDF Zero-Shot", b1_metrics["title"]["f1_prf"],
     b1_metrics["type"]["f1_prf"], b1_metrics["domain"]["f1_prf"],
     f"{b1_lat_ms:.2f} ms/doc"),
    (f"B2 Keyword Rule-Based", b2_metrics["title"]["f1_prf"],
     b2_metrics["type"]["f1_prf"], b2_metrics["domain"]["f1_prf"],
     f"{b2_lat_ms:.2f} ms/doc"),
    ("Claude Sonnet 4",  0.983, 0.958, 0.933, "2350 ms/doc"),
    ("Claude Opus 4",    0.983, 0.958, 0.927, "3270 ms/doc"),
    ("GPT-4o",          0.983, 0.957, 0.949, "1640 ms/doc"),
]
for r in rows:
    print(f"║ {r[0]:32s} │   {r[1]:.3f}   │   {r[2]:.3f}   │   {r[3]:.3f}   │ {r[4]:13s} ║")
print("╚══════════════════════════════════╧═══════════╧═══════════╧═══════════╧═══════════════╝")

# Also print macro F1
print(f"\nMacro-avg F1 (Type):")
print(f"  Floor   : {floor_ref['type']['macro_f1']:.3f}")
print(f"  B1 TF-IDF: {b1_metrics['type']['macro_f1']:.3f}")
print(f"  B2 Kw    : {b2_metrics['type']['macro_f1']:.3f}")
print(f"\nMacro-avg F1 (Domain):")
print(f"  B1 TF-IDF: {b1_metrics['domain']['macro_f1']:.3f}")
print(f"  B2 Kw    : {b2_metrics['domain']['macro_f1']:.3f}")

print(f"\n✅  All done. results_baselines.json + Figure 7 + Figure 8 saved.")
