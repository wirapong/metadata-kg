# Research Highlights

_(For Elsevier-style journals; some Springer journals also welcome them. 3-5 bullets, ≤ 85 characters each.)_

- ⭐ Open-source DCAT 2 / DCMI cataloguing system with LLM-as-Agent + KG + HITL.
- ⭐ Multi-model CI benchmark (n=1080 calls, 0 failures, Sonnet/Opus/GPT-4o).
- ⭐ GPT-4o leads domain F1 0.949 (95% CI 0.943-0.952) at 1.64 s/doc.
- ⭐ Deterministic offline fallback enables zero-cost reproducibility.
- ⭐ IRB-ready protocol for follow-up human-centred evaluation studies.

---

# Graphical Abstract (text description for designer)

```
┌──────────────────────────────────────────────────────────────────┐
│                                                                  │
│  ┌──────────┐    ┌──────────────────────┐    ┌─────────────┐    │
│  │  Raw     │ →  │  LLM-as-Agent        │ →  │  Knowledge  │    │
│  │ Documents│    │  (Claude / GPT)      │    │   Graph     │    │
│  │ (PDF/    │    │  + Deterministic     │    │ (rdflib +   │    │
│  │  JSON)   │    │     Fallback         │    │  networkx)  │    │
│  └──────────┘    └──────────┬───────────┘    └──────┬──────┘    │
│                             │                       │           │
│                             ▼                       ▼           │
│                ┌────────────────────────┐   ┌──────────────┐    │
│                │  Governance Layer      │   │  Hybrid      │    │
│                │  • PROV-O lineage      │   │  Search      │    │
│                │  • GDPR policy-as-code │   │  Engine      │    │
│                │  • XAI explanations    │   │  (semantic + │    │
│                │  • HITL queue          │   │   BM25)      │    │
│                └────────────────────────┘   └──────────────┘    │
│                             │                                   │
│                             ▼                                   │
│            ┌────────────────────────────────────┐               │
│            │  Open APIs + Streamlit Dashboard   │               │
│            └────────────────────────────────────┘               │
│                                                                 │
│  ─────────────────────────────────────────────                  │
│   8-DIM EVAL: Floor F1 (det.) → Ceiling F1 (LLM)                │
│   Title:  0.983 → 0.983                                         │
│   Type:   1.000 → 0.958 (CI ±0.002)                             │
│   Domain: 0.000 → 0.949  ← GPT-4o best of 3 LLMs                │
│   PII detection F1 = 1.000  ·  26 800 entities/s ingest         │
│  ─────────────────────────────────────────────                  │
└──────────────────────────────────────────────────────────────────┘
```

**Design instructions for graphic artist:**
- Use the project blue (#1F4E79) as primary accent.
- Add the 🕸️ spider-web glyph for the KG box.
- Add the 🧠 emoji for the LLM-as-Agent box.
- Add a small badge "MIT licence · open data" beneath the title.
- Aspect ratio ~ 16:9 for journal landing pages.
- Recommended tools: Figma, draw.io, or Mermaid + manual touch-up.

---

# Refined abstract (240 words — within 250-word limit for HCIS)

Metadata cataloguing is a stubborn bottleneck for digital libraries, open-government portals, and research-data infrastructures. We present **Metadata KG**, an open-source DCAT 2 / DCMI-aligned cataloguing system that combines an LLM-as-Agent extractor (with a deterministic offline fallback), a dual-store knowledge graph (rdflib + networkx), PROV-O lineage, policy-as-code GDPR enforcement, an explainability layer, hybrid semantic + lexical search, and a Human-in-the-Loop review queue. The system is deployable to Streamlit Cloud out of the box.

We evaluate the system across an eight-dimension framework on a 120-document gold corpus spanning ten DCMI types and eight domains. The deterministic floor saturates title recovery (F1 = 0.983) but produces no domain inference (F1 = 0.000). A multi-model × three-run confidence-interval benchmark shows Claude Sonnet 4 lifting domain F1 to 0.933 ± 0.000, Claude Opus 4 to 0.927 (CI 0.924–0.929), and GPT-4o leading at 0.949 (CI 0.943–0.952) at the lowest latency (1.64 s/doc), with **zero failures across 1 080 cumulative LLM API calls**. PII detection F1 reaches 1.000 on a 20-case GDPR benchmark. Scalability sustains ≈ 26 800 entities per second ingest with sub-millisecond hybrid-search latency at N = 1 000.

All results are bit-reproducible under seed 42. Three planned human-centred studies are released as IRB-ready Guidelines. The system, code, gold corpus (CC-BY-4.0), and evaluation scripts are openly licensed under MIT.

---

# Keywords (8)

metadata automation; DCAT 2; DCMI; knowledge graph; LLM-as-Agent; PROV-O; explainable AI; human-in-the-loop
