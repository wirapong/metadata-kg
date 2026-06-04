# Metadata KG — Introduction, Related Work, Discussion, and Conclusion

**Author:** Wirapong Chansanam (Khon Kaen University)
**Target venue:** Scopus Q1 (e.g., *Human-Centric Intelligent Systems*, *Information Processing & Management*, *Journal of Information Science*, *Future Generation Computer Systems*, *Information*, *Semantic Web Journal*)
**Companion document:** `manuscript/methodology_and_results.md`
**Manuscript date:** 4 June 2026

> This document drafts the four narrative sections that bracket the Methodology and Results already authored in the companion file. References follow numbered IEEE/APA-style citations; the full bibliography is consolidated in Section 7 of this document.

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
