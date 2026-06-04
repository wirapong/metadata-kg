# Pre-submission Checklist — Paper 1 to *Human-Centric Intelligent Systems*

> Run through this list immediately before clicking "Submit" on the Editorial Manager portal.

---

## A. Content & files

| Item | Status | File / location |
|------|:----:|------------------|
| Cover letter (PDF) | ⏳ Convert from `01_cover_letter_HCIS.md` to PDF | `01_cover_letter_HCIS.md` |
| Main manuscript (DOCX or LaTeX) | ✅ Done | `03_main_manuscript.docx` |
| Highlights (≤ 5 × 85 chars) | ✅ Done | `02_highlights.md` |
| Graphical abstract (PNG / PDF) | ⏳ Design from `02_highlights.md` description | TBD — needs Figma/draw.io |
| Abstract (≤ 250 words) | ✅ Done (240 words) | Inside `03_main_manuscript.md` |
| Keywords (5-10) | ✅ Done (8 keywords) | Inside `03_main_manuscript.md` |
| Tables in main text | ✅ Done (11) | Inside `03_main_manuscript.md` |
| Figures in main text | ⏳ Verify all 7 figures embed correctly in DOCX | Check `03_main_manuscript.docx` rendering |
| Supplementary materials (zipped) | ⏳ Build supplementary archive | See Section C |
| References (consistent style) | ✅ Done (24 entries; mixed APA/IEEE — verify HCIS style guide) | Inside `03_main_manuscript.md` |

---

## B. Author & administrative info

| Item | Status | Value |
|------|:----:|-------|
| Corresponding author full name | ✅ | Wirapong Chansanam |
| Affiliation | ✅ | Faculty of Humanities and Social Sciences, Khon Kaen University, Thailand |
| ORCID | ✅ | 0000-0001-5546-8485 |
| Email | ✅ | wirach@kku.ac.th |
| Conflict of Interest statement | ⏳ Add to manuscript or upload separately | "The author declares no conflict of interest." |
| Author Contributions (CRediT taxonomy) | ⏳ Add | Single-author paper: "W.C. — Conceptualization, Methodology, Software, Investigation, Data Curation, Writing — Original Draft, Visualization." |
| Funding declaration | ⏳ Add | "This work was supported by the Faculty of Humanities Research Grant 2026, Khon Kaen University." |
| Data Availability statement | ✅ Already in §7.1 | "All code, gold corpus, and evaluation scripts are openly licensed (MIT / CC-BY-4.0) at https://github.com/wirapongc/metadata-kg." |
| Ethics statement | ⏳ Add | "No human-subject data were used in this submission. A separate IRB-approved follow-up study will be reported in a companion paper." |

---

## C. Supplementary materials archive

Create `paper1_supplementary.zip` containing:

```
paper1_supplementary/
├── README.md                                 (description of supplementary contents)
├── evaluation/
│   ├── eval_dataset_v2.py                    (canonical 120-doc gold corpus, Python)
│   ├── gold_corpus/
│   │   ├── gold_corpus_v2.json
│   │   ├── gold_corpus_v2.jsonl
│   │   ├── gold_corpus_v2.csv
│   │   ├── gold_corpus_v2.tsv
│   │   ├── gold_corpus_v2.xlsx
│   │   └── README.md
│   ├── run_evaluation.py                     (E1–E8 automated suite)
│   ├── run_evaluation_llm.py                 (single LLM ceiling)
│   ├── run_evaluation_llm_ci.py              (CI experiment)
│   ├── run_evaluation_multi_model.py         (single-run multi-model)
│   ├── run_evaluation_multi_model_ci.py      (3-run multi-model CI)
│   ├── results_llm_ci.json                   (raw results)
│   ├── results_multi_ci.json                 (raw multi-model CI results)
│   ├── results_multi_model.json
│   └── figures/
│       ├── fig_e1_ci.png
│       ├── fig_multi_ci.png
│       ├── fig_multi_model.png
│       ├── fig_e1_floor_vs_ceiling.png
│       ├── fig_search_quality.png
│       ├── fig_ranking_quality.png
│       ├── fig_scalability.png
│       └── fig_pii_confusion.png
└── irb/
    ├── 00_README.md                          (planned human study protocol)
    ├── 01_protocol.md
    ├── 02_consent_form_*.md
    ├── 04_sus_questionnaire.md
    ├── 05_nasa_tlx.md
    ├── 06_annotation_rubric.md
    ├── 07_hitl_grading_rubric.md
    ├── 08_data_management_plan.md
    └── IRB_FULL_PACKAGE.docx
```

Or instead of bundling, point reviewers to the **GitHub repository** and **Zenodo DOI** (mint one before submission via https://zenodo.org by linking the GitHub release).

---

## D. Final pre-flight checks

- [ ] Spell-check all files (English, US/UK consistency — choose one)
- [ ] Run Grammarly / DeepL Write on Sections 1, 6, 7 (key narrative sections)
- [ ] Verify all 24 references resolve via DOI / URL
- [ ] Check figure resolution: ≥ 300 DPI for journal print quality
- [ ] Confirm DOCX renders cleanly in MS Word (Tables 2–11 keep formatting)
- [ ] Test all GitHub links resolve
- [ ] Mint Zenodo DOI for the code release
- [ ] Re-read cover letter for any TBD placeholders
- [ ] Decide on open-access option vs. subscription (HCIS is fully OA)

---

## E. Post-submission (within 7 days)

- [ ] Save the submission ID and Editorial Manager confirmation email
- [ ] Tag the corresponding git commit: `git tag v1.0-paper1-submitted && git push --tags`
- [ ] Update the GitHub README with "Paper 1 under review at HCIS"
- [ ] Start drafting Paper 2 (see `manuscript/paper2_followup/`)

---

## F. Backup plan (if HCIS desk-rejects)

1. Wait for explicit rejection email (do not pre-empt).
2. Within 7 days of rejection: convert manuscript to MDPI Information template (LaTeX or DOCX).
3. Resubmit to **Information** (MDPI) with revised cover letter (`01_cover_letter_Information.md` — to be drafted on demand).
4. MDPI typical first decision: 21–28 days.

---

## G. Quick links

- **HCIS submission portal:** https://www.editorialmanager.com/hcin/
- **HCIS author guide:** https://www.springer.com/journal/44230/submission-guidelines
- **HCIS APC waivers:** check Springer Nature institutional agreements (KKU may have a discount)
- **Zenodo:** https://zenodo.org/
- **GitHub repo:** https://github.com/wirapongc/metadata-kg  *(create on submission day)*
