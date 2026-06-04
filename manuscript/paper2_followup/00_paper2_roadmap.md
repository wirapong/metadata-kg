# Paper 2 Roadmap — User-Centred Validation of Metadata KG

**Working title:** *"Human-Centred Validation of an AI-Augmented Metadata Cataloguing System: Annotator Agreement, Usability, and the Marginal Value of Human-in-the-Loop Review"*

**Target venue:** Different from Paper 1 to maximise citation surface. Recommended:
- **Information Processing & Management** (Elsevier, IF ~ 8.6) — strong fit for empirical IR/library studies
- **Journal of Information Science** (SAGE, IF ~ 3.4) — fits LIS audience precisely
- **International Journal of Human-Computer Studies** (Elsevier, IF ~ 5.4) — fits HCI/usability focus

**Manuscript date:** Target ≈ **March 2027** (after E9–E11 execution Oct 2026 – Jan 2027).

---

## 1. What changes vs Paper 1

Paper 1 is a **system paper with automated evaluation**. Paper 2 is an **empirical study paper** with human participants. The two are designed to be **complementary citations**:

| Aspect | Paper 1 (Current) | Paper 2 (Follow-up) |
|--------|------------------|--------------------|
| Focus | System architecture + automated benchmarks | Human evaluation + system refinement |
| Sample | 120 documents (gold corpus) | 120 documents + 20 humans |
| Methods | Algorithmic | Mixed (quant + qual) |
| Key claim | "The system is fast, reproducible, accurate by automated metrics" | "The system is acceptable, agrees with experts, and HITL adds measurable value" |
| Key metrics | F1, latency, CI, throughput | Cohen's κ, SUS, NASA-TLX, F1 lift |

---

## 2. Detailed study design

### 2.1 Study E9 — Inter-Annotator Agreement

**Goal:** Quantify agreement between the system's metadata extractions and professional librarians.

**Sample:**
- n=120 documents (same gold corpus as Paper 1, reused for direct comparability).
- 2 independent professional librarians (recruited via TLA and KKU Library).

**Procedure:**
- Briefing (1 h) → independent annotation (≈ 10 h per annotator, distributed over 2 weeks) → joint adjudication (2 h) → consolidated gold creation.
- System output (run with frozen prompts) compared against each annotator and against consolidated gold.

**Statistical analysis:**
- **Cohen's κ** with 95 % bootstrap CI (1 000 resamples) per field.
- Paired comparison of κ_system-annotatorA vs κ_annotatorA-annotatorB (Bonferroni-corrected).

**Hypothesis:** System–consolidated-gold κ ≥ 0.61 ("substantial agreement"; Landis & Koch 1977) for mandatory fields.

**Expected results:**
| Field | Expected κ (system vs gold) |
|-------|:---:|
| Title span | ≥ 0.80 |
| DCMI Type | ≥ 0.70 |
| Domain | ≥ 0.65 |
| License present (Y/N) | ≥ 0.85 |
| PII present (Y/N) | ≥ 0.90 |

### 2.2 Study E10 — Usability + Cognitive Load

**Goal:** Quantify the usability of the Streamlit interface and the cognitive load it imposes.

**Sample:**
- 15–20 metadata practitioners (librarians, data stewards, repository administrators).
- Stratified by experience: 5 novice / 10 intermediate / 5 expert.

**Procedure:**
- 75-minute session per participant.
- 5 scripted tasks: ingest, search, explain, validate, HITL review.
- Think-aloud protocol; screen-recording with consent.
- Post-session: SUS (10 items) + NASA-TLX (6 sub-scales) + 5-min open interview.

**Quantitative metrics:**
- SUS score (0–100; target ≥ 68 = "above average").
- NASA-TLX overall workload (0–100; target ≤ 50).
- Task completion time, success rate, error count.

**Qualitative analysis:**
- Thematic coding of think-aloud transcripts (2 independent coders; κ ≥ 0.70 required).

**Hypotheses:**
- H10.1: SUS ≥ 68.
- H10.2: NASA-TLX overall ≤ 50.
- H10.3: Per-task success ≥ 85 %, simplest task ≤ 90 s.

### 2.3 Study E11 — HITL Effectiveness

**Goal:** Demonstrate that HITL review provides measurable F1 lift over pure automation on ambiguous documents.

**Sample:**
- 100 documents where the system's confidence < 0.7.

**Procedure:**
- **Branch A (Automation only):** accept the system's first output as final.
- **Branch B (HITL):** route each document through the librarian for approval / correction; log timestamps and changes.
- Both branches' outputs interleaved and graded by an **independent blinded gold-standard grader** (different from the HITL reviewer and from E9 annotators).

**Metrics:**
- Per-document F1 (weighted composite as in `irb/07_hitl_grading_rubric.md`).
- Mean F1 lift (Branch B − Branch A), 95 % bootstrap CI.
- Cohen's d effect size.
- Mean librarian review time per document.

**Hypotheses:**
- H11.1: Mean F1 lift ≥ 0.10 with p < 0.05 (paired Wilcoxon).
- H11.2: Median review time ≤ 60 s/doc.

---

## 3. Manuscript outline for Paper 2

```
1. Introduction
   1.1 Context (refer to Paper 1)
   1.2 Need for human validation
   1.3 Research questions (3)
   1.4 Contributions

2. Background
   2.1 Inter-annotator agreement in metadata research
   2.2 Usability evaluation in cataloguing tools (SUS / NASA-TLX literature)
   2.3 Active learning + HITL theory

3. Methods (E9, E10, E11)
   3.1 Recruitment and ethics
   3.2 Study E9 procedure
   3.3 Study E10 procedure
   3.4 Study E11 procedure
   3.5 Statistical analysis plan

4. Results
   4.1 E9 — System vs human κ across 5 fields
   4.2 E10 — SUS, NASA-TLX, completion times
   4.3 E11 — F1 lift, review time
   4.4 Qualitative findings (thematic codes)

5. Discussion
   5.1 Where the system agrees / disagrees with experts
   5.2 Usability barriers and proposed UI improvements
   5.3 When HITL is worth it (cost-benefit)
   5.4 Threats to validity

6. Conclusion
   6.1 Confirmed claims of Paper 1
   6.2 Refined design recommendations
   6.3 Implications for AI-assisted cataloguing practice
```

---

## 4. Timeline

| Phase | Dates | Deliverable |
|-------|-------|-------------|
| IRB submission | June–July 2026 | Approval letter |
| Participant recruitment | August 2026 | Roster locked |
| Pilot (n=2) | September 2026 | Refined materials |
| E9 execution | October 2026 | Consolidated gold + κ values |
| E10 execution | October–November 2026 | SUS/TLX raw + recordings |
| E11 execution | December 2026 – January 2027 | F1 lift + review times |
| Analysis + writing | February 2027 | Manuscript draft v1 |
| Internal review | March 2027 | Submission-ready |
| Submit Paper 2 | March–April 2027 | Editorial Manager confirmation |

---

## 5. Cross-citation strategy

- **Paper 1 cites Paper 2** as "follow-up, in preparation".
- **Paper 2 cites Paper 1** as the system reference (Methods section refers reviewers to Paper 1 for architecture).
- Both papers cite the **same code repository and Zenodo DOI** — increases the underlying artefact's citation count.

This deliberate "two papers from one artefact" strategy is well-established in IS/HCI research (e.g., Toolkit Paper → User Study Paper) and is widely accepted by editors.

---

## 6. Resource requirements (per IRB budget — `irb/10_timeline_budget.md`)

- **Participant honoraria:** THB 24,000 (E9 + E10 + E11)
- **Refreshments and consumables:** THB 7,500
- **Tools and infrastructure:** THB 3,000 (Zoom, Streamlit Cloud)
- **Optional research assistant:** THB 10,000
- **Contingency:** THB 4,250
- **Total:** **THB 46,750** ≈ USD 1,300
- **Funding:** Faculty of Humanities Research Grant 2026 (already secured)

---

## 7. Risk register and mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|:---:|:---:|------------|
| Slow IRB approval | Medium | High | Submit complete IRB package in June 2026; allow 6-week buffer |
| Annotator dropout | Low | Medium | Recruit 3 annotators initially; use the most consistent two |
| Low SUS score | Medium | Medium | Pre-test the Streamlit UI internally; iterate before E10 |
| Insufficient HITL lift | Low | High | Sample documents from the < 0.7 confidence band; expected to maximise lift |
| LLM cost overrun | Low | Low | Use cached responses where possible; budget includes 10 % contingency |

---

## 8. Success criteria

Paper 2 will be considered successful when:

- ✅ All three hypothesis sets reach statistical conclusions (accept or reject with α = 0.05).
- ✅ Manuscript drafted and submitted within 9 months of Paper 1 submission.
- ✅ Citation pairing (Paper 1 ↔ Paper 2) yields >= 5 citations in first 12 months.
- ✅ Resulting design refinements are integrated into a v2.0 system release on GitHub.

---

## 9. Anticipated key claims (placeholder, fill in after data collection)

- "System agrees with consolidated librarian gold at κ_avg ≥ 0.7 across mandatory fields."
- "Streamlit interface achieves SUS ≥ X (Y % above industry average)."
- "HITL review adds Δ F1 = X (95 % CI [a, b]) at median review time Y seconds, making it economically viable when ambiguity > 25 %."
