**Assoc. Prof. Dr. Wirapong Chansanam**
Faculty of Humanities and Social Sciences
Khon Kaen University
123 Mittraphap Road, Khon Kaen 40002, Thailand
Email: wirach@kku.ac.th  ·  ORCID: 0000-0001-5546-8485

4 June 2026

The Editor-in-Chief
*Human-Centric Intelligent Systems*
Springer Nature

---

**Re: Manuscript submission — *"Metadata KG: AI-Powered DCAT 2 Catalogue with LLM-as-Agent Extraction, Provenance, and Multi-Model Benchmarking"***

Dear Editor,

I am pleased to submit our manuscript entitled *"Metadata KG: AI-Powered DCAT 2 Catalogue with LLM-as-Agent Extraction, Provenance, and Multi-Model Benchmarking"* for your consideration as a Research Article in *Human-Centric Intelligent Systems*.

**Motivation.** Metadata cataloguing is a persistent bottleneck for digital libraries, open-government portals, and research-data infrastructures. Recent reviews — including Yang et al. (2025) [doi: 10.1007/s44230-025-00106-5], published in this journal — frame metadata management as a cornerstone of data governance in the AI era and identify the need for *executable* systems that combine LLM extraction with rigorous governance. Our paper provides exactly such a system, alongside an eight-dimension automated evaluation that benchmarks three state-of-the-art LLMs (Claude Sonnet 4, Claude Opus 4, GPT-4o) on a curated 120-document gold corpus spanning ten DCMI types and eight domains.

**Key contributions:**

1. **Metadata KG**, an open-source (MIT-licensed) DCAT 2 / DCMI-aligned cataloguing system integrating an LLM-as-Agent extractor, a dual-store knowledge graph (rdflib + networkx), PROV-O lineage, policy-as-code GDPR enforcement, explainability, hybrid search, and a Human-in-the-Loop queue — all deployable to Streamlit Cloud out of the box.
2. **An eight-dimension automated evaluation framework** covering extraction quality, search quality, PII detection, KG consistency, lifecycle correctness, scalability, code quality, and reproducibility.
3. **A multi-model × multi-run confidence-interval benchmark** demonstrating GPT-4o attaining the highest cross-vendor domain F1 (mean 0.949, 95 % CI 0.943–0.952) at the lowest latency (1.64 s/doc), with zero failures across 1 080 cumulative LLM API calls.
4. **A reproducibility package** — source code, gold corpus (CC-BY-4.0), evaluation scripts, and an IRB-ready protocol for planned human studies — released at https://github.com/wirapongc/metadata-kg.

**Fit with HCIS.** Our work directly extends the metadata-AI research line opened by Yang et al. (2025) in this journal. We offer an executable counterpart to the conceptual framework that paper proposed, with empirical benchmarks suitable for replication and extension by the HCIS community.

**Originality and ethics.** The manuscript reports original research not under consideration elsewhere. All code, gold data, and evaluation logs are openly released for full reproducibility. No human-subject data are included in this submission; a separate follow-up study (with IRB approval at Khon Kaen University) is documented in the supplementary materials and will form a companion paper.

**Suggested reviewers (optional):** *[Editor may use or ignore.]*
- Prof. Wenli Yang, University of Tasmania — yang.wenli@utas.edu.au — primary author of Yang et al. (2025) [3]
- Prof. Erhard Rahm, Leipzig University — rahm@informatik.uni-leipzig.de — senior author of Hofer et al. (2024) on KG construction
- Prof. Tom Heath, ODI — tom.heath@theodi.org — broad expertise in DCAT and open data
- Prof. Carl Lagoze, University of Michigan — clagoze@umich.edu — long-standing scholarship in metadata standards

**Excluded reviewer (conflict of interest):** None to declare.

**Manuscript metadata:**
- **Word count (main text):** ~ 9 200
- **Tables:** 11
- **Figures:** 7 (architecture, two Mermaid sequence diagrams, search-quality, ranking-quality, scalability, PII confusion, multi-model CI)
- **References:** 24
- **Supplementary materials:** Gold corpus (5 formats), IRB protocol package (13 documents), evaluation scripts, raw run logs

We hope you find the manuscript suitable for *HCIS* and look forward to your editorial guidance. Thank you for considering our work.

Sincerely yours,

Assoc. Prof. Dr. Wirapong Chansanam
Corresponding author
