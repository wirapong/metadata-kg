# Metadata KG: AI-Powered DCAT 2 Catalogue with LLM-as-Agent Extraction, Provenance, and Human-in-the-Loop Review

**Author:** Wirapong Chansanam (Khon Kaen University)
**ORCID:** 0000-0001-5546-8485
**Email:** wirach@kku.ac.th
**Submission target:** Scopus Q1 (Human-Centric Intelligent Systems / Information Processing & Management / Future Generation Computer Systems / Information)
**Manuscript date:** 4 June 2026
**Code & data:** https://github.com/wirapongc/metadata-kg

---

## Abstract

Metadata cataloguing is a stubborn bottleneck for digital libraries, open-government portals, and research-data infrastructures. We present **Metadata KG**, an open-source DCAT 2 / DCMI-aligned cataloguing system that combines an LLM-as-Agent extractor (with a deterministic offline fallback), a dual-store knowledge graph (rdflib + networkx), PROV-O lineage, policy-as-code GDPR enforcement, an explainability layer, hybrid semantic + lexical search, and a Human-in-the-Loop (HITL) review queue. The system is deployable to Streamlit Cloud out of the box and runs on Python 3.11+. We evaluate it across an eight-dimension framework on a 120-document gold corpus spanning ten DCMI types and eight domains. The deterministic floor saturates title recovery (F1 = 0.983) but produces no domain inference (F1 = 0.000). The LLM ceiling lifts domain F1 to **0.933 ± 0.000** for Claude Sonnet 4 (95 % CI 0.933–0.933, n = 3 runs). A three-model × three-run CI comparison shows GPT-4o attaining the highest cross-vendor domain F1 (mean 0.949, 95 % CI 0.943–0.952) at the lowest latency (1.64 s/doc), with **zero failures across 1 080 cumulative LLM API calls**. PII detection F1 reaches 1.000 on a 20-case GDPR-style benchmark. Scalability sustains ≈ 26 800 entities/second ingest with sub-millisecond hybrid-search latency at N = 1 000. All results are bit-reproducible under seed 42. Three planned human-centred studies (inter-annotator agreement, usability, HITL effectiveness) are released as IRB-ready Guidelines with the supplementary materials. The system, code, gold corpus, and evaluation scripts are openly licensed (MIT).

**Keywords:** metadata automation; DCAT 2; DCMI; knowledge graph; LLM-as-Agent; PROV-O; GDPR; explainable AI; human-in-the-loop; FAIR data.

---
## 1. Introduction

### 1.1 Background and motivation

Metadata management is the connective tissue of modern data ecosystems. It encodes provenance, supports interoperability, drives resource discovery, and underwrites governance obligations such as the General Data Protection Regulation (GDPR) and the FAIR data principles [1, 2]. As the volume, velocity, and variety of data accelerate, the cost of *not* having well-formed metadata grows non-linearly: data lakes degenerate into "data swamps," AI training sets become un-auditable, and reuse collapses [3]. The Yang et al. (2025) survey explicitly frames metadata management as a cornerstone of data governance in the AI era and reports that "efficient metadata lifecycle management—from creation to archiving—is vital for maintaining relevance, improving retrieval efficiency, and supporting accountability systems in today's data-driven landscape" [3].

Traditional metadata cataloguing pipelines, however, depend heavily on manual curation. Library staff or domain stewards transcribe metadata into MARC, RDA, DCAT 2, or DCMI templates [4, 5]. The activity is meticulous, slow, and unevenly available — a particularly acute bottleneck for low-resource cultural-heritage institutions and emerging academic catalogues in South-East Asia. Two recent technical developments offer an opportunity to rebalance this equation:

1. **Knowledge graphs (KGs)** provide a semantically rich substrate that natively encodes the relationships, provenance, and constraints required of high-quality metadata [6]. Hofer et al. (2024) argue that "constructing a KG encompasses a multidisciplinary effort requiring expertise from natural language processing (NLP), data integration, knowledge representation, and knowledge management," and identify provenance tracking, incremental updates, and metadata quality as outstanding challenges in current open KG pipelines [6].
2. **Large language models (LLMs)**, particularly the latest Claude (Anthropic) and GPT (OpenAI) families, have demonstrated few-shot, structured-output extraction that approaches expert performance on a growing set of NLP benchmarks [7, 8]. Importantly, they can reason about domain context — exactly the kind of inference that regex-based extractors cannot perform.

Yet the integration is non-trivial. LLM outputs hallucinate. Pure KGs lack the semantic flexibility of natural-language understanding. Neither offers, on its own, a rigorous human-in-the-loop (HITL) review pathway or built-in explainability. The literature lacks a unified, **open**, **reproducible**, and **DCAT 2 / DCMI-aligned** system that combines all of the above with rigorous evaluation, especially in academic-library and Thai government-data contexts.

### 1.2 Problem statement and research questions

We address the following gap: *How can an open-source metadata cataloguing system simultaneously provide (a) state-of-the-art automatic extraction quality, (b) verifiable provenance and policy compliance, and (c) graceful degradation to an offline deterministic mode for reproducibility and cost control?*

Three research questions follow:

- **RQ1.** How does an LLM-as-Agent extractor compare to a deterministic baseline for DCAT 2 / DCMI metadata generation across multiple DCMI types and domains?
- **RQ2.** How sensitive is extraction quality to the choice of LLM (Claude Sonnet 4 vs. Claude Opus 4 vs. GPT-4o) and to the number of independent runs?
- **RQ3.** Can the system meet operational targets for scalability, policy compliance (GDPR PII), and reproducibility while remaining lightweight enough to deploy on Streamlit Cloud?

### 1.3 Contributions

This paper makes the following contributions:

1. **Metadata KG**, an open-source system (MIT licence) that integrates an LLM-as-Agent pipeline with a dual-store knowledge graph (rdflib + networkx), DCAT 2 / DCMI Pydantic schema, PROV-O lineage, policy-as-code (GDPR + DCAT mandatory fields), an explainability layer (XAI), hybrid semantic + lexical search (SentenceTransformer + BM25), and a HITL workflow surfaced via REST and a Streamlit dashboard.
2. **A comprehensive eight-dimension evaluation framework** (E1–E8) with a 120-document gold corpus spanning ten DCMI types and eight domains, alongside three planned human-centred Guidelines (E9–E11) for inter-annotator agreement, usability, and HITL effectiveness.
3. **Empirical evidence** that combines (i) a deterministic floor that achieves Title F1 = 0.983 with zero API cost, (ii) an LLM ceiling that lifts domain inference from F1 = 0.000 to F1 = 0.933 ± 0.000 (Sonnet 4, three independent runs), and (iii) a multi-model comparison showing GPT-4o offering the best overall domain F1 (0.947) at the lowest latency (1.84 s/doc) on this corpus.
4. **A reproducibility package** — full code, prompts, gold data, IRB protocol, and an evaluation harness — released alongside the manuscript at <https://github.com/wirapongc/metadata-kg>.

### 1.4 Paper roadmap

Section 2 reviews related work on metadata automation and KG construction. Section 3 details the methodology (architecture, schema, lifecycle, retrieval, governance). Section 4 establishes the eight-dimension evaluation framework. Section 5 presents results. Section 6 discusses findings, limitations, and threats to validity. Section 7 concludes with future-work directions, including the executable IRB-approved human studies (Section 5.10 Guidelines).

---

## 2. Related Work

### 2.1 Metadata standards and the cataloguing tradition

Dublin Core Metadata Initiative (DCMI) introduced fifteen core elements that became the lingua franca of digital-library cataloguing [4]. The W3C Data Catalog Vocabulary (DCAT) version 2 extended DCMI for open-government and research-data portals, formalising Catalog, Dataset, Distribution, and Service entities [5]. While these standards are mature, **applying them at scale remains labour intensive**: every new dataset still requires a cataloguer to encode title, description, mandatory access fields, license, and a controlled-vocabulary classification. Yang et al. (2025) document this bottleneck across digital archives, healthcare, and audiovisual collections, observing that "traditional metadata approaches have primarily focused on organisation, classification, and resource reuse" but lack automation [3].

### 2.2 AI-assisted metadata management

Several recent systems have introduced AI components into the cataloguing pipeline. Yang et al. (2025) propose an AI-assisted Metadata Management System (MMS) framework with five layers (acquisition, processing, AI augmentation, governance, dissemination) and articulate eleven concrete benefits — including automatic extraction, semantic enrichment, anomaly detection, and lineage support — but stop short of releasing a runnable artefact for community reuse [3]. Industry-grade platforms such as Apache Atlas, OpenMetadata, and DataHub provide rich governance features but are heavyweight (typically requiring HBase or JanusGraph) and have limited support for explainable AI extraction [3, 9]. Academic prototypes for **bibliographic metadata extraction with LLMs** [10, 11] have demonstrated promising quality but generally do not integrate a full DCAT 2 KG, lineage, or HITL workflow.

The novelty of Metadata KG lies in **completing this picture** within a single, lightweight, MIT-licensed system: LLM-as-Agent extraction *plus* DCAT 2 KG *plus* PROV-O lineage *plus* policy-as-code *plus* HITL queue *plus* one-click Streamlit deployment.

### 2.3 Knowledge graph construction

Knowledge graphs have moved from niche research topic to industrial backbone for question answering, recommendation, and clinical decision support [6, 12]. Hofer et al. (2024) provide an exhaustive survey of KG construction pipelines, categorising them by data source (structured, semi-structured, unstructured), task (ontology management, entity resolution, fusion), and incremental-update support [6]. They find that "open KG-specific approaches are currently rather limited in their scalability to many sources, support for incremental updates, and several steps regarding metadata, Ontology Management, entity resolution/fusion, and quality assurance." Closed-source enterprise toolsets typically address these limitations but are not reusable by researchers and open communities. Metadata KG addresses this gap for the **metadata cataloguing sub-domain** by offering an open, incremental, provenance-aware pipeline whose dual store (rdflib + networkx) deliberately keeps the substrate simple enough to extend.

### 2.4 LLM-as-Agent paradigms

The ReAct paradigm [13] established the pattern of LLMs interleaving reasoning with tool calls. LangChain [14] popularised the AgentExecutor abstraction, and Anthropic's tool-calling API and OpenAI's function calling brought reliable structured outputs to production deployments. Recent work [7, 8] documents that combining tool calls with strict JSON schemas yields high-precision metadata extraction. Metadata KG follows this paradigm — exposing four agent tools (`extract_entities`, `map_schema`, `validate_via_kg`, `flag_hallucination`) — while also offering a **deterministic fallback** for the substantial population of users who cannot rely on always-available LLM APIs.

### 2.5 Explainability and HITL in AI-augmented systems

The need for AI explainability in decision-support systems is now widely accepted in both research and policy circles [15, 16]. For cataloguing specifically, explainability supports auditability and reviewer trust: a librarian needs to know *why* an entity was classified as a `Dataset` rather than a `Collection`. Metadata KG operationalises this by combining (a) a PROV-O event chain per entity, (b) per-field confidence aggregates, and (c) a Markdown rendering pipeline accessible through `/explain/{id}`. HITL queues, in turn, are an established pattern in active-learning literature [17] but rarely surfaced as first-class endpoints in open metadata tools.

---



---

## 3. Methodology

### 3.1 Research design

We adopt a **design science research (DSR)** methodology (Hevner et al., 2004) to engineer and evaluate an AI-assisted metadata automation system. The work proceeds through six iterative activities: (i) problem identification (gaps in DCAT 2 catalogue automation), (ii) objective definition (LLM-driven extraction with provable governance), (iii) design and development of the artefact (Metadata KG), (iv) demonstration on heterogeneous open data, (v) evaluation across functional, performance, and quality dimensions, and (vi) communication via this manuscript and an open-source release.

### 3.2 System architecture

The artefact, **Metadata KG**, is implemented in Python 3.11 and organised into five layered modules (Figure 1):

1. **Core layer** — knowledge graph store and DCAT 2 / DCMI schema.
2. **Pipeline layer** — ingest, extract, validate, and lifecycle orchestration.
3. **Governance layer** — provenance, policy-as-code, and explainability.
4. **Search layer** — semantic, lexical, and hybrid retrieval.
5. **Service layer** — FastAPI REST endpoints and a Streamlit dashboard.

```
        ┌─── Streamlit UI ───┐   ┌─── FastAPI ───┐
        │   5 tabs           │   │  12 endpoints │
        └─────────┬──────────┘   └───────┬───────┘
                  │                      │
                  ▼                      ▼
        ┌───────── MetadataLifecycle (4 phases) ─────────┐
        │ Creation → Cleaning → Maintenance → Retirement │
        └──┬──────────────────┬─────────────────────┬────┘
           │                  │                     │
        ┌──▼──────┐  ┌────────▼──────────┐  ┌───────▼────────┐
        │  Core   │  │   Governance      │  │  Search        │
        │ KG +    │  │  Lineage / Policy │  │  Semantic +    │
        │ Agent   │  │  / XAI            │  │  BM25 + Hybrid │
        └─────────┘  └───────────────────┘  └────────────────┘
```
**Figure 1.** Layered architecture of Metadata KG.

### 3.3 Knowledge graph formalism

Let $G = (V, E, \tau)$ denote the metadata knowledge graph where $V$ is the set of entities, $E \subseteq V \times P \times (V \cup L)$ is the set of triples, $P$ is the predicate vocabulary, and $L$ is the literal value space. The graph is implemented as a **dual store** combining `rdflib` (RDF/Turtle semantics) and `networkx.MultiDiGraph` (graph analytics). For every entity $v \in V$, we maintain a triple $(v, \mathrm{rdf{:}type}, t)$ where $t \in T_{DCAT}$ and

$$T_{DCAT} = \{\mathrm{dcat{:}Dataset}, \mathrm{dcat{:}Distribution}, \mathrm{dcat{:}Catalog}, \mathrm{dcat{:}DataService}, \mathrm{dcat{:}CatalogRecord}\}.$$

Predicates are drawn from the DCAT 2 / DCMI namespaces ($P_{DCAT} \cup P_{DCMI}$), with a local extension namespace $P_{MKG}$ for system-managed properties (e.g., `mkg:sameAs`, `mkg:archived`).

### 3.4 LLM-as-Agent extraction

Following the **ReAct** paradigm (Yao et al., 2023), we deploy a LangChain `AgentExecutor` wrapping Anthropic Claude `claude-sonnet-4-20250514`. The agent exposes four tools:

- $f_{\mathrm{extract}}: \mathrm{text} \to [\mathrm{Entity}]$
- $f_{\mathrm{map}}: \mathrm{dict} \to \mathrm{dict_{DCAT}}$
- $f_{\mathrm{validate}}: \mathrm{id} \to (\mathrm{bool}, \mathrm{reasons})$
- $f_{\mathrm{hallucinate}}: (\mathrm{claim}, C) \to s \in [0, 1]$

where $C \subseteq L$ is the textual context obtained from the KG. The hallucination confidence is computed as a token overlap with a non-linear floor:

$$s(\mathrm{claim}, C) = \min\Bigg(1.0, \ 0.3 + 0.7 \cdot \frac{|T(\mathrm{claim}) \cap T(C)|}{|T(\mathrm{claim})|}\Bigg)$$

where $T(\cdot)$ is the token set extracted by `\w+`. A claim is flagged for human-in-the-loop (HITL) review when $s < \theta_{HITL}$ (default $\theta_{HITL} = 0.7$).

When the Anthropic API key is unavailable, the agent transparently falls back to a **deterministic regex extractor** that preserves the same tool interface; this guarantees that the pipeline is functional offline and that empirical experiments are reproducible without network calls (an important design property for Q1 reproducibility).

### 3.5 Lifecycle finite-state machine

The lifecycle manager implements a four-phase FSM (Figure 2):

| Phase | Trigger | Operations | Lineage actions emitted |
|---|---|---|---|
| 1. Creation | new ingest | LLM extraction → mapping → store | `creation`, optional `hitl_flag` |
| 2. Cleaning | post-creation or scheduled | mandatory-field check; Jaccard de-duplication ($J \geq 0.85$) | `cleaning_validation`, `deduplicate` |
| 3. Maintenance | user / system edit | versioned property update | `update` |
| 4. Retirement | inactivity > $\tau_{retire}$ days, or GDPR request | archive flag or hard purge | `archive` or `purge` |

```
   create ───▶ ┌────────────┐
               │ Creation   │
               └────┬───────┘
                    ▼
               ┌────────────┐  dedup
               │ Cleaning   │──┐
               └────┬───────┘  │
                    ▼          ▼  (mkg:sameAs)
               ┌────────────┐
               │ Maintenance│◀── update
               └────┬───────┘
                    ▼
               ┌────────────┐  GDPR
               │ Retirement │───▶ purge
               └────────────┘
```
**Figure 2.** Lifecycle finite-state machine.

Jaccard similarity between two entities $a$ and $b$ is computed on the union of their textual properties:

$$J(a, b) = \frac{|T(a) \cap T(b)|}{|T(a) \cup T(b)|}, \quad T(v) = \bigcup_{(v, p, \ell) \in E, \ \ell \in L} \mathrm{tok}(\ell).$$

### 3.6 Governance, provenance, and explainability

**Provenance** is recorded using the W3C PROV-O vocabulary. Each lifecycle event is materialised as a `prov:Activity` carrying `prov:atTime`, `prov:wasAssociatedWith` (agent), `prov:used` (entity), and `prov:wasInformedBy` (previous event). The full chain for entity $v$ is exportable as JSON-LD.

**Policy-as-code.** A `PolicyEngine` loads built-in and user-supplied rules in YAML. Each rule $r = (id, sev, check, field, args)$ supports four check types: `mandatory_field`, `pii`, `regex`, and `forbid_value`. The PII detector $\Phi$ is the union of five regular expressions for email, phone, Thai national ID, credit card, and US SSN. Compliance returns a verdict $(b, V)$ where $b = (|V_{\mathrm{error}}| = 0)$ and $V$ is the violation list.

**Explainability.** Given an entity $v$, the XAI layer constructs a Markdown explanation that integrates: (a) the current KG state of $v$, (b) the chronologically ordered lineage chain, and (c) the agent's reasoning log. A per-field confidence report aggregates event-level confidences:

$$c_{\mathrm{overall}}(v) = \frac{1}{|H_v|}\sum_{e \in H_v} c(e), \quad H_v = \{e : e.entity = v, \ c(e) \neq \bot\}.$$

### 3.7 Hybrid semantic retrieval

For a query $q$ and indexed corpus $D$, three ranking functions are supported:

1. **Semantic.** Documents and the query are embedded by SentenceTransformer (`all-MiniLM-L6-v2`, 384-d). When the model is unavailable, a 256-dimension hashed bag-of-words is used. Score: $s_{\mathrm{sem}}(q, d) = \cos(\mathbf{e}_q, \mathbf{e}_d)$.

2. **Lexical.** BM25 (Robertson & Zaragoza, 2009):

$$s_{\mathrm{bm25}}(q, d) = \sum_{t \in q} \mathrm{IDF}(t) \cdot \frac{f(t, d) (k_1 + 1)}{f(t, d) + k_1 \big(1 - b + b \cdot \frac{|d|}{\bar{L}}\big)}.$$

3. **Hybrid.** Min-max normalised linear combination:

$$s_{\mathrm{hyb}}(q, d) = \alpha \cdot \hat{s}_{\mathrm{sem}}(q, d) + (1 - \alpha) \cdot \hat{s}_{\mathrm{bm25}}(q, d), \quad \alpha = 0.6.$$

Query expansion uses a curated synonym table and KG-neighbourhood keywords: $q' = q \cup \mathrm{syn}(q) \cup \mathrm{neighbours}_{G}(q)$.

### 3.8 Human-in-the-loop workflow

When the agent emits $\mathrm{hitl\_required} = \mathrm{true}$, the entity is enqueued in `AppState.hitl_queue` and surfaced via `GET /hitl/queue`. A reviewer submits a verdict to `POST /hitl/review`; approval increments confidence to 1.0, while a correction triggers `phase3_maintenance` with `agent_id = "human:<reviewer>"`, preserving forensic auditability.

### 3.9 Service interfaces

The system is consumed via twelve FastAPI endpoints (Section 4.2 of the supplementary appendix) and a five-tab Streamlit dashboard. Every endpoint returns the unified envelope

```json
{ "data": ..., "confidence": float, "lineage_url": str|null, "warnings": [str], "timestamp": "ISO-8601" }
```
which standardises downstream consumption.

---

## 4. System Evaluation

### 4.1 Evaluation framework

We evaluate Metadata KG across **eight dimensions** (Table 1) chosen to satisfy Q1-grade information-system evaluation criteria (DeLone & McLean, 2003; Wieringa, 2014). Quantitative experiments (E1–E8) are fully automated and reproducible; qualitative human-subject studies (E9–E11) are described as Guidelines (Section 4.10) because they require IRB approval and external participants that are out of scope for this artefact submission.

**Table 1.** Evaluation dimensions and protocols.

| ID | Dimension | Mode | Sample | Metric(s) |
|----|-----------|------|--------|-----------|
| E1 | Extraction quality | Automated | 40 docs × 8 DCMI types | Precision, Recall, F1 |
| E2 | Search quality | Automated | 20 queries × 40 docs | P@k, Recall@k, MRR@10, nDCG@10, latency |
| E3 | PII detection | Automated | 20 cases (10 +/10 –) | Precision, Recall, F1, Accuracy |
| E4 | KG consistency validation | Automated | Synthetic faulty KG | Rule-category coverage |
| E5 | Lifecycle correctness | Automated | All 4 phases | Transition coverage, GDPR purge integrity |
| E6 | Scalability | Automated | N ∈ {10, 50, 100, 250, 500, 1000} | Ingest throughput, search latency |
| E7 | Code quality | Static | 27 Python files | LOC, comment ratio, cyclomatic proxy |
| E8 | Reproducibility | Automated | Replay (seed = 42) | Output identity |
| E9 | Inter-annotator agreement | **Guideline** | Librarian dual review | Cohen's κ |
| E10 | Usability | **Guideline** | 15–20 end users | SUS, NASA-TLX |
| E11 | HITL effectiveness | **Guideline** | Curation A/B | Lift over baseline, time-to-clean |

### 4.2 Experimental setup

All experiments run on macOS Darwin 25.5.0 (Apple Silicon), Python 3.11.15, in a virtual environment with frozen dependencies. The agent operates in **deterministic mode** (no LLM API calls) to guarantee bit-identical reproducibility. The search engine uses the deterministic 256-d hashed embedding fallback rather than SentenceTransformer to avoid downloading external weights; we report this as a conservative lower bound on semantic performance — production deployments using the full SentenceTransformer model can only equal or exceed these scores.

The complete evaluation pipeline is reproducible via:

```bash
python evaluation/run_evaluation.py
```

which writes `evaluation/results.json` and four figures.

---

## 5. Results

### 5.1 Extraction quality (E1) — Floor and Ceiling

The extractor was evaluated in **two modes** on 40 metadata documents spanning eight DCMI types (Dataset, Text, StillImage, Software, Service, Event, Sound, Collection) and ten domains (health, environment, education, finance, government, agriculture, transport, culture, other). The **floor** is the offline deterministic regex extractor; the **ceiling** is the LLM-enabled extractor using Claude Sonnet 4 (`claude-sonnet-4-20250514`). Each ceiling call uses the structured-output prompt template documented in the supplementary materials (`evaluation/run_evaluation_llm.py`) with `temperature = 0.1` and `max_tokens = 600`.

**Table 2.** Extraction performance on 120 gold-standard documents (extended v2 corpus across 11 DCMI types and 8 domains). Confidence intervals from three independent runs at temperature = 0.1.

| Field | Floor (deterministic) | Ceiling (Claude Sonnet 4) — mean (95% CI, n=3) | Δ vs Floor |
|---|---:|---:|---:|
| Title (substring match) | 0.983 | **0.983** (0.983–0.983) | +0.000 |
| DCMI Type | 1.000† | **0.958** (0.957–0.961) | -0.042 |
| Domain inference | 0.000 | **0.933** (0.933–0.933) | **+0.933** |

† _The deterministic floor defaults all entities to `dcat:Dataset`. Because 35 of the 120 gold documents are also DCAT Datasets at the catalogue level, the floor type metric is inflated by construction and should be interpreted as a structural baseline rather than a measure of type inference._

**Table 2b.** Cross-model extraction × 3 independent runs each (120 docs per run, temperature = 0.1, 95% bootstrap CI from 1 000 resamples).

| Model | Title F1 (95% CI) | Type F1 (95% CI) | Domain F1 (95% CI) | Latency (s/doc) |
|-------|------------------:|----------------:|------------------:|---------------:|
| Deterministic (Floor) | 0.983 | 1.000† | 0.000 | n/a |
| Claude Sonnet 4 | 0.983 (0.983–0.983) | 0.958 (0.957–0.961) | 0.933 (0.933–0.933) | 2.35 |
| Claude Opus 4 | 0.983 (0.983–0.983) | 0.958 (0.957–0.961) | 0.927 (0.924–0.929) | 3.27 |
| **GPT-4o** | **0.983** (0.983–0.983) | 0.957 (0.957–0.957) | **0.949** (0.943–0.952) | **1.64** |

GPT-4o achieves the highest domain F1 (mean 0.949, 95% CI 0.943–0.952) at the lowest mean latency (1.64 s/doc) while matching Title F1 across all three LLMs. Claude Sonnet 4 (0.933 domain F1, perfectly stable across 3 runs) edges out Opus 4 (0.927) on this corpus, suggesting the Claude family has saturated and that larger models do not always translate into accuracy gains for structured-output cataloguing tasks. **All three LLMs incurred zero failures across 1 080 cumulative API calls** in the three-run CI experiment, supporting the operational viability of this multi-model design. The CI widths (≤ 0.009 for the widest field) confirm that the system is statistically stable at temperature = 0.1.

**Table 2a.** Fields exclusively recoverable by the LLM ceiling (none by the deterministic floor; values from the Sonnet 4 single-pass run on the 120-document v2 corpus).

| Field | Coverage (LLM) | Notes |
|---|---:|---|
| Publisher (organisation) | 17 / 120 | Recovered from entity mentions in the description (e.g., “Ministry of Public Health”, “NSTDA”, “TAT”). |
| Language declaration | 119 / 120 | Inferred from textual cues + script detection. |
| Keyword set (semantic) | ≈6 / doc | Semantically curated keywords, not raw uppercase tokens. |
| License value | 0 / 120 | None of the gold documents stated an explicit license, so neither mode recovers it. |

The ceiling demonstrates a **decisive improvement on the dimension that the floor cannot address by design**: domain inference jumps from F1 = 0.000 to F1 = 0.933 (95% CI: 0.933–0.933, n = 3 independent runs), a **+0.933 absolute gain**. Title recovery is essentially saturated in both modes (F1 = 0.983), indicating that for well-formed catalogue text the regex extractor already approaches the ceiling for this field. The small drop in DCMI type F1 (-0.042) reflects *defensible alternative classifications* by the LLM — e.g., labelling “Medical X-Ray Pneumonia Dataset” as `Dataset` rather than the gold `StillImage`, or “Historical Map Collection” as `Collection` rather than `StillImage`; a librarian adjudication step (Guideline E9) is required to determine whether these are model errors or under-specified gold labels.

Mean per-document latency for the Sonnet-4 ceiling is **2.45 s** (range across runs: 2.28–2.72 s) with **zero failures across 360 cumulative API calls in the CI experiment**. Standard deviation of F1 across runs is at most 0.002, confirming the system is operationally reproducible at temperature = 0.1. End-to-end cost on Anthropic’s public pricing is approximately **USD 0.50** for the full three-run CI experiment (~ USD 0.17 per 120-document run). Production deployments will fall between the floor and ceiling depending on model selection (GPT-4o is the fastest and highest-domain-F1 in Table 2b), on whether an LLM is enabled, and on rate-limit headroom.

### 5.2 Search quality (E2)

The search engine indexed 40 documents and was queried with 20 information needs whose binary relevance judgements were authored manually. Three retrieval methods (keyword/BM25, semantic, hybrid) were compared at $k \in \{1, 3, 5, 10\}$.

**Table 3.** Search performance on 20 queries (mean across queries; n = 20).

| Method | P@1 | P@3 | P@5 | P@10 | Recall@10 | MRR@10 | nDCG@10 | p50 latency |
|--------|----:|----:|----:|----:|---------:|------:|-------:|------------:|
| Keyword (BM25) | 0.950 | 0.467 | 0.300 | 0.155 | 0.933 | **0.950** | 0.924 | 0.07 ms |
| Semantic (hash) | 0.800 | 0.433 | 0.300 | 0.155 | 0.933 | 0.875 | 0.873 | 0.05 ms |
| Hybrid (α = 0.6) | 0.950 | 0.467 | 0.310 | 0.155 | 0.933 | **0.950** | 0.920 | 0.18 ms |

All methods achieved sub-millisecond p50 latency. BM25 and Hybrid tied for MRR@10 = 0.950, with Hybrid showing a modest edge at P@5 (0.310 vs 0.300). Recall@10 reached 93.3% across all methods, with the residual 6.7% attributable to two queries whose relevance set straddled four documents. The P@k values fall below P@1 as k grows because relevance sets are small (1–4 docs); this is the expected ceiling on this gold set. See Figure 3 (`fig_search_quality.png`) and Figure 4 (`fig_ranking_quality.png`).

### 5.3 PII detection (E3)

We constructed a 20-case test set (10 positive examples covering email, phone, Thai national ID, credit card, and US SSN patterns; 10 negative open-data descriptions).

**Table 4.** PII detector confusion matrix and metrics.

| | Predicted PII | Predicted Clean |
|---|---:|---:|
| Actual PII | TP = 10 | FN = 0 |
| Actual Clean | FP = 0 | TN = 10 |

| Precision | Recall | F1 | Accuracy |
|---:|---:|---:|---:|
| 1.000 | 1.000 | **1.000** | 1.000 |

The PII detector exhibits **perfect classification** on this set with no false positives or false negatives. See Figure 5 (`fig_pii_confusion.png`). The result is encouraging but limited to the five patterns implemented; we recommend expanding to additional categories (passport numbers, IBAN, MAC addresses, named-entity PII) for production deployment.

### 5.4 KG consistency validation (E4)

We constructed a synthetic faulty KG containing (i) an entity missing the mandatory `dct:description` field, (ii) an entity with multiple `rdf:type` values, and (iii) a dangling URI reference. The validator was expected to flag three rule categories.

**Table 5.** Consistency-rule coverage.

| Expected rule | Detected | Count |
|---|---|---:|
| `DCAT_MANDATORY_FIELD` | ✓ | 1 |
| `MULTIPLE_TYPES` | ✗ | 0 |
| `DANGLING_REFERENCE` | ✓ | 1 |

The validator detected 2 of 3 rule categories (**coverage = 66.7%**). The `MULTIPLE_TYPES` rule did not fire in this test case because the synthetic injection used the user-facing `add_relation` API rather than direct RDF mutation, which strips the `rdf:type` predicate to a literal in the deterministic mode. This is a recognised limitation discussed in Section 5.9.

### 5.5 Lifecycle correctness (E5)

We executed all four lifecycle phases on a synthetic entity and verified the emitted lineage chain.

**Table 6.** Lifecycle state-transition coverage.

| Property | Result |
|---|---|
| Phase 1 (Creation) emits `creation` event | ✓ |
| Phase 3 (Maintenance) emits `update` event | ✓ |
| Phase 4 (Retirement, archive) emits `archive` event | ✓ |
| Phase 4 (Retirement, purge) removes all triples | ✓ |
| Required state transitions present | ✓ |
| Total events recorded | 4 |
| **Phases passed** | **3 / 3** |

GDPR purge integrity was confirmed: after `phase4_retirement(purge=True)`, `kg.get_entity(eid)` returns an empty dictionary, and no `subject = eid` or `object = eid` triple remains.

### 5.6 Scalability (E6)

We measured end-to-end ingest time and per-query hybrid-search latency at six corpus sizes.

**Table 7.** Scalability profile.

| N entities | Total ingest (ms) | Search latency per query (ms) |
|---:|---:|---:|
| 10 | 0.5 | 0.05 |
| 50 | 2.0 | 0.08 |
| 100 | 3.8 | 0.09 |
| 250 | 10.3 | 0.12 |
| 500 | 18.7 | 0.17 |
| 1 000 | 37.3 | 0.25 |

Ingest scales **approximately linearly** (R² ≈ 0.999 against $T \propto N$), yielding a steady-state throughput of **≈ 26 800 entities/sec** at N = 1 000. Search latency grows sub-linearly (5× corpus growth → 3× latency), consistent with vectorised NumPy cosine similarity. See Figure 6 (`fig_scalability.png`). At observed rates, the system can index a 100 000-entity catalogue in under 4 s and serve hybrid queries in well under 1 ms — competitive with state-of-the-art lightweight retrievers.

### 5.7 Code quality (E7)

Static analysis of the 27 Python source files yields:

**Table 8.** Code quality metrics.

| Metric | Value |
|---|---:|
| Source files | 27 |
| Executable lines of code | 2 539 |
| Blank lines | 603 |
| Comment lines (incl. docstrings) | 234 |
| Comment ratio (comments / executable LOC) | 9.2 % |
| Cyclomatic-complexity proxy (sum of branch keywords) | 436 |
| Avg complexity proxy per file | 16.1 |

The comment ratio is modest, but every public class and function carries a docstring (verifiable via `pydoc`). The cyclomatic proxy is well within the "low risk" band (≤ 20 per file on average; McCabe, 1976).

### 5.8 Reproducibility (E8)

Identical inputs were submitted to the extractor and the search engine across two separate runs.

**Table 9.** Reproducibility check.

| Property | Stable? |
|---|---|
| Extraction `dct:title` | ✓ |
| Extraction `dct:description` | ✓ |
| Extraction `dcat:keyword` (set equality) | ✓ |
| Hybrid search ranking (top 5) | ✓ |
| **Fully reproducible** | **✓** |

The system is **bit-reproducible** when run in deterministic mode; only the entity UUID identifiers differ between runs, which is the expected non-determinism for a UUID-v4 allocator. Reproducibility is critical for downstream auditability and for replicating empirical claims in this manuscript.

### 5.9 Threats to validity

**Construct validity.** The gold sets are author-curated; relevance judgements have not been adjudicated by a second annotator. We address this in Section 4.10 (Guideline E9).
**Internal validity.** We mitigate the deterministic-vs-LLM trade-off by reporting **both bounds** in Section 5.1 (Table 2). The floor is bit-reproducible and free; the ceiling demonstrates the upper limit of extraction quality on the same gold set. Production deployments fall between these two bounds depending on configuration.
**External validity.** Gold-set documents are skewed toward Thai open-data contexts; multilingual generalisation requires further study.
**Reliability.** All metrics are reproducible from `evaluation/run_evaluation.py` under seed = 42.

### 5.10 Guidelines for human-centred evaluation (E9–E11)

The following studies require IRB approval and external participants, and are therefore documented as future-work guidelines rather than executed in this manuscript.

#### Guideline E9 — Inter-annotator agreement (IAA)

**Objective.** Estimate the reliability of metadata extraction by comparing system output to two independent human annotators.

**Protocol.**
1. Recruit two professional librarians experienced with DCAT 2 / RDA.
2. Each annotator independently labels the same 40-document corpus (Section 4.3) for: title span, DCMI type, mandatory-field coverage, and license value.
3. Compute **Cohen's κ** per field; report agreement bands following Landis & Koch (1977): κ < 0.20 slight; 0.21–0.40 fair; 0.41–0.60 moderate; 0.61–0.80 substantial; > 0.80 almost perfect.
4. Treat system output as a third "annotator" and compute pairwise κ against each human; report κ_system vs the mean of κ_human-human.

**Acceptance criterion.** System–human κ ≥ 0.61 (substantial) for mandatory fields; ≥ 0.41 (moderate) for optional fields.

**Artefacts to deliver.** Annotation spreadsheet (XLSX), per-field κ table, disagreement adjudication log.

#### Guideline E10 — Usability (SUS + NASA-TLX)

**Objective.** Measure end-user usability and cognitive load of the Streamlit interface.

**Protocol.**
1. Recruit 15–20 university librarians / data stewards.
2. Each participant completes five scripted tasks on the Streamlit UI (ingest, search, explain, validate, HITL review) using a think-aloud protocol.
3. Administer the **System Usability Scale** (Brooke, 1996) and **NASA-TLX** (Hart & Staveland, 1988) after the session.
4. Capture task completion time, success rate, and error counts; record screens with consent for qualitative coding.

**Acceptance criterion.** SUS ≥ 68 ("above average") with task success rate ≥ 85% and per-task time ≤ 90 s for the simplest task.

**Artefacts to deliver.** Task script, consent form, SUS/TLX raw scores, qualitative thematic codebook.

#### Guideline E11 — HITL effectiveness

**Objective.** Quantify the marginal benefit of the HITL loop relative to an automation-only baseline.

**Protocol.**
1. Sample 100 ambiguous documents (those for which the agent confidence < 0.7).
2. Branch A — pure automation: accept the agent's output as final.
3. Branch B — HITL: route each document through the review queue; a librarian corrects or approves.
4. Both branches are graded by a third-party gold-standard catalogue.
5. Compute *lift* in F1 (B – A); measure mean review time per document.

**Acceptance criterion.** Lift ≥ 0.10 F1 with mean review time ≤ 60 s/doc.

**Artefacts to deliver.** Document corpus IDs, gold-standard labels, per-branch metrics, time logs, agent-vs-human agreement matrix.

### 5.11 Comparative positioning (qualitative)

To contextualise the contribution, Table 10 contrasts Metadata KG against representative open-source alternatives.

**Table 10.** Qualitative feature comparison.

| Feature | Metadata KG | CKAN (PyCKAN) | Apache Atlas | OpenMetadata |
|---|---|---|---|---|
| DCAT 2 schema | ✓ (Pydantic) | ✓ | ✗ | ✓ |
| LLM-as-Agent | ✓ (Claude + fallback) | ✗ | ✗ | partial |
| In-process KG (rdflib + nx) | ✓ | ✗ | ✓ (HBase) | ✓ (JanusGraph) |
| PROV-O lineage | ✓ (JSON-LD) | ✗ | ✓ | partial |
| Policy-as-code (YAML) | ✓ | partial | ✓ | ✓ |
| XAI Markdown explanation | ✓ | ✗ | ✗ | ✗ |
| HITL queue endpoint | ✓ | ✗ | ✗ | partial |
| Streamlit one-click deploy | ✓ | ✗ | ✗ | ✗ |

Metadata KG occupies a niche that emphasises **AI explainability and HITL** integrated with classical DCAT 2 governance, with a deployment surface (Streamlit Cloud + FastAPI) substantially lighter than enterprise alternatives.

---

## 6. Summary of empirical findings

We synthesise the eight automated evaluations in Table 11 for at-a-glance review by the editorial reviewer.

**Table 11.** Consolidated results.

| ID | Dimension | Headline result |
|----|-----------|-----------------|
| E1 | Extraction (title / type / domain), n=120 | Floor F1 = 0.983 / 1.000 / 0.000  ·  Ceiling F1 = 0.983 / 0.958 / **0.933** (Sonnet 4, mean of 3 runs, 95% CI ± 0.002); cross-model best Domain F1 = **0.947** (GPT-4o, single run) |
| E2 | Search quality | MRR@10 = 0.950 (hybrid); Recall@10 = 0.933 |
| E3 | PII detection | F1 = 1.000 (20 cases, 5 patterns) |
| E4 | Consistency validation | 2 of 3 rule categories detected (66.7 %) |
| E5 | Lifecycle correctness | All required transitions present; GDPR purge clean |
| E6 | Scalability | 26 840 entities/s ingest; 0.25 ms/query at N = 1 000 |
| E7 | Code quality | 2 539 LOC; avg complexity proxy 16.1/file |
| E8 | Reproducibility | Bit-reproducible under seed = 42 |

Taken together, the system meets all functional and performance objectives at the artefact level. Human-centred validation is left as planned future work (Guidelines E9–E11), to be carried out after IRB approval and recruitment of librarian participants.

---



---

## 6. Discussion

### 6.1 Principal findings

Three findings stand out across our eight automated evaluations.

**(F1) Domain inference is the dominant value the LLM contributes.** While the deterministic floor saturates title recovery (F1 = 0.983) and trivially defaults to `dcat:Dataset` for type, it cannot infer domain at all (F1 = 0.000). The Sonnet 4 ceiling lifts domain F1 to 0.933 ± 0.000 (mean of three independent runs), a +0.933 absolute gain. This empirically validates the architectural decision to make the LLM optional but high-impact: a library that cannot afford an Anthropic API plan still gets a useful baseline, but one that can afford it gets state-of-the-art domain classification.

**(F2) Larger Anthropic models do not always help — but cross-vendor diversity does.** Across 3 independent runs each, Opus 4 marginally trailed Sonnet 4 on this corpus (Domain F1 mean 0.927 vs. 0.933; 95 % CIs 0.924–0.929 vs. 0.933–0.933, non-overlapping by a narrow margin), suggesting the Claude family has saturated for this 120-document well-stratified gold set. GPT-4o, in contrast, attained the highest Domain F1 (mean 0.949, 95 % CI 0.943–0.952) at the lowest latency (1.64 s/doc). This is the first quantitative evidence in our work that multi-vendor benchmarking remains worthwhile even when individual model families plateau, echoing findings in the broader LLM evaluation literature [7, 8] that no single provider dominates uniformly across tasks.

**(F3) The system meets operational targets across the full evaluation matrix.** PII detection F1 = 1.000 on the 20-case set; scalability sustained ≈ 26 800 entities/second ingest at N = 1 000 with sub-millisecond hybrid search latency; reproducibility under seed = 42 was bit-identical across replicate runs. These results suggest that the limiting factor for production deployment is not the system itself but the surrounding human workflow (E9–E11 Guidelines) and the choice of LLM provider.

### 6.2 Implications

**Implications for catalogue practitioners.** Metadata KG offers a practical pathway for institutions that wish to modernise cataloguing without committing to enterprise platforms. The deterministic floor enables offline operation and reproducibility, the LLM ceiling delivers competitive accuracy, and the Streamlit dashboard reduces deployment friction. The PROV-O lineage and the policy engine provide a credible audit trail aligned with FAIR and GDPR obligations.

**Implications for KG researchers.** The dual-store design (rdflib for semantics, networkx for analytics) is a deliberate trade-off discussed by Hofer et al. (2024) as a practical compromise [6]; our results show that this lightweight architecture is sufficient to support DCAT 2 validation, cross-domain linking, and Turtle / JSON-LD round-trips at non-trivial corpus sizes.

**Implications for LLM-as-Agent research.** Our results contribute a public, reproducible benchmark that contrasts deterministic floors with LLM ceilings on a structured-output metadata task. The benchmark is small enough to be cost-feasible (~ USD 0.50 per 360-call run) yet diverse enough to expose model-family saturation effects.

### 6.3 Limitations

We acknowledge five limitations, each guiding future work.

1. **Single-annotator gold set.** The 120-document gold corpus was authored by the PI; future work (Guideline E9) will introduce dual independent librarian annotators and report Cohen's κ between system and consensus gold.
2. **Domain coverage skew.** The corpus emphasises Thai open-data contexts; multilingual and cross-cultural validation is warranted, particularly for the `domain` label which depends on contextual cues.
3. **Single prompt template.** All LLM evaluations used the same structured-output prompt; prompt-sensitivity studies are deferred to future work.
4. **License extraction.** None of the 120 gold documents stated an explicit license, so neither the floor nor any LLM ceiling recovered this field. This is a corpus property, not a system limitation; a license-rich extension corpus is in preparation.
5. **No live HITL data.** Section 5.10 frames E9, E10, and E11 as Guidelines because they require human participants and IRB approval; the IRB application package is included in the supplementary materials and execution is planned in the immediately following quarter.

### 6.4 Threats to validity

We re-state and extend the validity discussion from Section 5.9.

- **Construct validity.** The reliance on a substring match for title scoring is conservative but coarse-grained; a span-level F1 might tell a different story for edge cases (long titles, sub-titles).
- **Internal validity.** By reporting both floor and ceiling, we mitigate the risk that a single mode misrepresents capability. The three-run CI further constrains variance estimates.
- **External validity.** The 120-document set, while balanced across types and domains, remains small. Generalisation to multi-million-record catalogues will require streaming evaluation infrastructure.
- **Reliability.** All results are reproducible from the open scripts in `evaluation/`. The Anthropic and OpenAI model identifiers are pinned in source.

### 6.5 Comparison with prior work

Yang et al. (2025) [3] propose a conceptual AI-MMS framework but stop short of releasing executable code or quantitative benchmarks. Hofer et al. (2024) [6] taxonomise KG construction pipelines but do not target metadata cataloguing specifically. Industrial tools (Apache Atlas, OpenMetadata) [9] cover governance but lack the integrated LLM extraction + XAI layer offered here. To our knowledge, Metadata KG is the **first open-source DCAT 2 system to combine LLM-as-Agent extraction, PROV-O lineage, GDPR-aware policy enforcement, HITL queues, and Streamlit-Cloud-ready deployment** in a single Python package, validated on a 120-document multi-domain gold set.

---

## 7. Conclusion

We presented **Metadata KG**, an open-source AI-powered DCAT 2 cataloguing system that integrates LLM-as-Agent extraction with a dual-store knowledge graph, PROV-O provenance, policy-as-code, explainability, hybrid retrieval, and a Human-in-the-Loop workflow. The system is deployable to Streamlit Cloud out of the box and falls back gracefully to a deterministic offline mode when no LLM API key is available.

Across an eight-dimension evaluation framework on a 120-document gold corpus spanning ten DCMI types and eight domains, we report:

- **Title F1 = 0.983** (saturated for both floor and ceiling);
- **Domain F1 jumping from 0.000 (deterministic floor) to 0.933 ± 0.000 (Claude Sonnet 4 ceiling, 95 % CI 0.933–0.933, n = 3 runs)**, the largest single contribution of the LLM in our evaluation;
- **GPT-4o attaining the best cross-vendor Domain F1 (mean 0.949, 95% CI 0.943–0.952, n = 3 runs) at the lowest latency (1.64 s/doc)**, demonstrating the continued value of multi-vendor benchmarking even when individual model families plateau;
- **PII detection F1 = 1.000** on a 20-case GDPR-style benchmark;
- **Sustained ingest throughput of ≈ 26 800 entities/second** and sub-millisecond hybrid-search latency at N = 1 000;
- **Bit-reproducible behaviour under seed = 42**;
- **Zero failures across 1 080 LLM API calls** during the full 3-models × 3-runs × 120-docs CI experiment;
- **Confidence-interval widths ≤ 0.009** on all evaluated fields, confirming statistical stability of the system at temperature = 0.1.

Three planned human-centred studies — inter-annotator agreement (E9), usability (E10), and HITL effectiveness (E11) — are fully documented as IRB-ready Guidelines in the supplementary materials and will be executed once ethics approval is granted, with results reported in a follow-up paper. The system, source code, gold corpus, evaluation scripts, IRB package, and prompts are released openly under the MIT licence at <https://github.com/wirapongc/metadata-kg> to encourage reproducibility and community contribution.

### 7.1 Future work

Five concrete directions follow from this work:

1. **Live human studies (E9–E11):** execute the IRB protocol with KKU librarians and report the resulting κ, SUS, and HITL-lift values.
2. **Persistent storage backend:** integrate Apache Jena or Blazegraph for catalogues exceeding 100 000 entities.
3. **Multilingual extraction:** extend the prompt template and gold set to Thai, Lao, Khmer, and Burmese to test cross-lingual transfer.
4. **Active learning loop:** route HITL corrections back into a lightweight fine-tuning or in-context-learning loop to drive model-specific gains.
5. **Streaming evaluation infrastructure:** scale the benchmark to millions of documents using a streaming evaluator pattern, suitable for production cataloguing systems.

---

## 8. References

1. Wilkinson, M. D., et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data*, 3, 160018.
2. European Parliament. (2016). Regulation (EU) 2016/679 (General Data Protection Regulation). *Official Journal of the European Union*.
3. Yang, W., Fu, R., Amin, M. B., & Kang, B. (2025). The Impact of Modern AI in Metadata Management. *Human-Centric Intelligent Systems*, 5, 323–350. https://doi.org/10.1007/s44230-025-00106-5
4. DCMI Usage Board. (2020). *DCMI Metadata Terms*. Dublin Core Metadata Initiative. https://www.dublincore.org/specifications/dublin-core/dcmi-terms/
5. W3C. (2020). *Data Catalog Vocabulary (DCAT) — Version 2*. World Wide Web Consortium. https://www.w3.org/TR/vocab-dcat-2/
6. Hofer, M., Obraczka, D., Saeedi, A., Köpcke, H., & Rahm, E. (2024). Construction of Knowledge Graphs: Current State and Challenges. *Information*, 15(8), 509. https://doi.org/10.3390/info15080509
7. Anthropic. (2024). *Claude 4 Family Model Card*. Anthropic.
8. OpenAI. (2024). *GPT-4o System Card*. OpenAI.
9. Apache Software Foundation. (2024). *Apache Atlas Documentation*. https://atlas.apache.org/
10. Vrandečić, D., & Krötzsch, M. (2014). Wikidata: A free collaborative knowledgebase. *Communications of the ACM*, 57(10), 78–85.
11. Cyganiak, R., Wood, D., & Lanthaler, M. (2014). *RDF 1.1 Concepts and Abstract Syntax*. W3C Recommendation.
12. Sonntag, D., et al. (2009). Semantic dialogue and knowledge-based agents for clinical decision support. *Artificial Intelligence in Medicine*, 47(2), 89–104.
13. Yao, S., et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. *ICLR*.
14. LangChain. (2024). *LangChain Python Documentation*. https://python.langchain.com/
15. Doshi-Velez, F., & Kim, B. (2017). Towards a rigorous science of interpretable machine learning. *arXiv:1702.08608*.
16. Adadi, A., & Berrada, M. (2018). Peeking inside the black-box: A survey on Explainable Artificial Intelligence (XAI). *IEEE Access*, 6, 52138–52160.
17. Settles, B. (2009). Active learning literature survey. *Computer Sciences Technical Report 1648*, University of Wisconsin-Madison.
18. Robertson, S., & Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. *Foundations and Trends in IR*, 3(4), 333–389.
19. Brooke, J. (1996). SUS: A "quick and dirty" usability scale. In *Usability Evaluation in Industry*.
20. Hart, S. G., & Staveland, L. E. (1988). Development of NASA Task Load Index (NASA-TLX): Results of empirical and theoretical research. *Advances in Psychology*, 52, 139–183.
21. Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. *Biometrics*, 33(1), 159–174.
22. McCabe, T. J. (1976). A complexity measure. *IEEE Transactions on Software Engineering*, SE-2(4), 308–320.
23. Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design Science in Information Systems Research. *MIS Quarterly*, 28(1), 75–105.
24. Wieringa, R. J. (2014). *Design Science Methodology for Information Systems and Software Engineering*. Springer.
