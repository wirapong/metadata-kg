# Gold Standard Corpus v2 — Metadata KG Evaluation

**Total documents:** 120
**DCMI Types covered:** 10
**Domains covered:** 8
**Author:** Wirapong Chansanam (Khon Kaen University)
**ORCID:** 0000-0001-5546-8485
**License:** CC-BY-4.0 (corpus); MIT (system code)
**Version:** 2 (extended from v1 = 40 docs to v2 = 120 docs)

---

## 📦 Files in this folder

| File | Format | Size | Best for |
|------|--------|-----:|----------|
| `gold_corpus_v2.json` | JSON array | 32 KB | Python / JavaScript scripting; one-shot loading |
| `gold_corpus_v2.jsonl` | JSON-Lines | 29 KB | Streaming, line-by-line processing, HuggingFace `datasets` |
| `gold_corpus_v2.csv` | RFC 4180 CSV | 18 KB | Spreadsheets, pandas, R; newlines escaped via quoting |
| `gold_corpus_v2.tsv` | TSV | 18 KB | When CSV quoting causes pain; newlines escaped as `\n` |
| `gold_corpus_v2.xlsx` | Excel workbook | 17 KB | Librarians, manual annotation; 3 sheets (Gold / Distribution / README) |

All five files contain **the same 120 records** — they are alternate serialisations of the same gold set generated from `metadata_kg/evaluation/eval_dataset_v2.py`.

---

## 📋 Schema (per record)

| Field | Type | Description |
|-------|------|-------------|
| `doc_id` | string | Stable identifier `DOC-001` … `DOC-120` |
| `text` | string | Raw document text fed to the extractor (typically `Title:` + `Description:` lines, sometimes with tags) |
| `expected_title_substring` | string | A substring that the extracted title must contain (case-insensitive match) |
| `expected_type` | string | One of the 11 DCMI Type Vocabulary terms |
| `expected_domain` | string | One of `health · environment · education · finance · government · agriculture · transport · culture` |

The corpus is intentionally lightweight — text is short (avg ≈ 100 characters) so that LLM evaluation remains cost-efficient (~ USD 0.17 per 120-document Sonnet 4 pass).

---

## 📊 Distribution

### DCMI Type

| Type | Count | Percentage |
|------|------:|----------:|
| Dataset | 35 | 29.2 % |
| Text | 25 | 20.8 % |
| StillImage | 15 | 12.5 % |
| Software | 12 | 10.0 % |
| Service | 12 | 10.0 % |
| Event | 8 | 6.7 % |
| MovingImage | 5 | 4.2 % |
| Sound | 4 | 3.3 % |
| Collection | 2 | 1.7 % |
| InteractiveResource | 2 | 1.7 % |

### Domain

| Domain | Count | Percentage |
|--------|------:|----------:|
| education | 23 | 19.2 % |
| government | 21 | 17.5 % |
| environment | 19 | 15.8 % |
| culture | 17 | 14.2 % |
| health | 13 | 10.8 % |
| finance | 10 | 8.3 % |
| agriculture | 10 | 8.3 % |
| transport | 7 | 5.8 % |

The distribution is intentionally skewed toward **Datasets and Texts** (the two most common cataloguing scenarios) while preserving meaningful coverage of rarer types (`Collection`, `InteractiveResource`) for adversarial testing.

---

## 🧪 Use cases

### 1. LLM evaluation (automated)

```python
import json
from pathlib import Path

corpus = json.loads(Path("gold_corpus_v2.json").read_text(encoding="utf-8"))
for record in corpus:
    prediction = call_my_extractor(record["text"])
    title_ok = record["expected_title_substring"].lower() in prediction["title"].lower()
    type_ok = prediction["type"] == record["expected_type"]
    domain_ok = prediction["domain"] == record["expected_domain"]
```

See `evaluation/run_evaluation_llm.py` and `evaluation/run_evaluation_multi_model_ci.py` for full examples.

### 2. Human annotation (Study E9)

1. Open `gold_corpus_v2.xlsx` in Excel / Numbers / Google Sheets.
2. **Hide** the three `expected_*` columns (they hold the existing gold).
3. Have annotators fill new columns: `annotator_A_title`, `annotator_A_type`, `annotator_A_domain` (and similarly for annotator B).
4. Compute pairwise Cohen's κ between annotators and between each annotator and the existing gold (`irb/06_annotation_rubric.md` documents the protocol).

### 3. Pandas

```python
import pandas as pd
df = pd.read_csv("gold_corpus_v2.csv")
df["expected_type"].value_counts()
```

### 4. HuggingFace `datasets`

```python
from datasets import load_dataset
ds = load_dataset("json", data_files="gold_corpus_v2.jsonl", split="train")
```

---

## 🔄 Reproducibility

The corpus is generated deterministically from `evaluation/eval_dataset_v2.py`. To regenerate any of the five files at any time:

```bash
cd /path/to/metadata-kg
PYTHONPATH=. .venv/bin/python evaluation/gold_corpus/regenerate.py
```

(See the `regenerate.py` helper next to this README.)

---

## 📖 Citation

If you use this corpus in academic work, please cite:

```bibtex
@software{chansanam2026metadata_kg_corpus_v2,
  author       = {Chansanam, Wirapong},
  title        = {Metadata KG Gold Corpus v2 (120 documents)},
  year         = {2026},
  version      = {2.0},
  doi          = {tba},
  publisher    = {GitHub},
  url          = {https://github.com/wirapongc/metadata-kg/tree/main/evaluation/gold_corpus},
  orcid        = {0000-0001-5546-8485}
}
```

---

## 📜 License

- **Corpus content** (text fields, expected labels) — CC-BY-4.0
- **Schema, scripts, and packaging** — MIT

Attribution requested: cite the BibTeX entry above when reusing.
