# VeriClaim — Explainable Auto Insurance Claim Processing

**HackShield Graduate Hackathon 2026 — Data & AI Challenge**

VeriClaim is a prototype that processes an automobile insurance claim and produces a
**traceable, explainable decision**: `covered`, `not_covered` or `needs_human_review`.
Every conclusion cites the evidence and the policy clauses it relies on. When evidence is
missing, contradictory or doubtful, the system sends the claim to a human instead of forcing
an automatic decision.

| | |
|---|---|
| Team | _TEAM NAME (as registered)_ |
| Branch | `BRANCH_<Team-Name-With-Hyphens>` |
| Members | _Name 1, Name 2, Name 3_ |

---

## Demo

| Overview of the claims | Claim detail (CLM-SYN-003) |
|---|---|
| ![Overview](docs/screenshots/overview.png) | ![Claim detail](docs/screenshots/claim_detail.png) |

| Simulator with document upload | Metrics |
|---|---|
| ![Simulator](docs/screenshots/simulator.png) | ![Metrics](docs/screenshots/metrics.png) |

![Architecture](docs/screenshots/architecture.png)

---

## What it does

1. **Receives and validates** a claim package (JSON form, text/PDF estimate, image).
2. **Extracts structured evidence**, each item with a unique ID, its source and a status.
3. **Identifies the applicable policy clauses** and checks coverage.
4. **Detects inconsistencies** across sources (amount, dates, declared vs visible damage).
5. **Computes an explainable fraud-risk score** (heuristic, documented weights).
6. **Decides** `covered` / `not_covered` / `needs_human_review` through a *blind arbiter*.
7. **Handles errors**: missing documents, contradictions, invalid outputs.
8. **Reports** in JSON and Markdown, with facts, clauses, inconsistencies and review reasons.

## Architecture

```mermaid
flowchart LR
    A[Claim package] --> B[Validation and classification]
    B --> C[Extractors]
    C --> D[EvidenceStore]
    D --> E[Clauses and coverage]
    D --> F[Inconsistencies and fraud score]
    E --> G[Blind arbiter]
    F --> G
    G --> H[Decision and report]
```

Design rules:

- The **orchestrator is deterministic code**; no mandatory step is left to a model.
- The **blind arbiter** reads structured evidence only, never raw documents.
- **Coverage and fraud are separate**: a fraud signal is never proof of fraud and never
  a denial on its own; a high risk triggers human review.
- A `not_covered` decision requires a **verified exclusion clause**.
- Every evidence or clause citation is validated; an unknown reference gives `citation_invalid`.

### Error states

`invalid_input`, `low_quality`, `extraction_failed`, `citation_invalid`, `needs_human_review`.

### Fraud indicators (prototype heuristics, not a validated model)

| Indicator | Weight | Condition |
|---|---|---|
| `material_amount_mismatch` | 0.6 | Declared amount far from the repair estimate |
| `date_mismatch` | 0.4 | Document dated before the incident, or more than 30 days after |
| `declared_vs_visible_damage` | 0.4 | Damage declared but image shows no notable damage |

Bands: `low` < 0.3, `medium` ≥ 0.3, `high` ≥ 0.6.

---

## Installation

Requires Python 3.10+.

```bash
python -m pip install -r requirements.txt
```

## Run on the official synthetic claims

```bash
python -m vericlaim.cli
```

Outputs:

- `RESULTS.md` — measured results (accuracy, review rate, timing, confusion matrix)
- `results/claims.json` and `results/claims.md` — full reports per claim
- `results/metrics.json` — metrics

## Run the tests

```bash
python -m unittest tests.test_vericlaim -v
```

## Run the demo application

```bash
python -m streamlit run app.py
```

The app opens on `http://localhost:8501` with five tabs: overview, claim detail, simulator
(change a claim or upload your own documents), metrics and architecture.

---

## Results on the supplied synthetic claims

| Claim | Expected | Obtained | Fraud risk |
|---|---|---|---|
| CLM-SYN-001 | `covered` | `covered` | low |
| CLM-SYN-002 | `needs_human_review` | `needs_human_review` | medium |
| CLM-SYN-003 | `needs_human_review` | `needs_human_review` | high |
| CLM-SYN-004 | `not_covered` | `not_covered` | low |

Decision accuracy: 4/4. Human-review rate: 2/4. Cost: no paid API call. See `RESULTS.md`
for timing and the confusion matrix.

> Four claims prove that the pipeline works on the official set, not that it generalises.

## Project structure

```
vericlaim/
  evidence.py     Evidence contract, EvidenceStore, citation validation
  extractors.py   File validation and extractors (form, text/PDF, SVG, raster image, clauses)
  pipeline.py     Deterministic orchestrator
  decision.py     Inconsistencies, fraud score, coverage, blind arbiter
  report.py       JSON and Markdown reports
  metrics.py      Metrics and RESULTS.md generation
  cli.py          Command line runner
tests/            Automated tests
app.py            Streamlit demonstration
docs/             Report (PDF) and screenshots
data/             Official synthetic dataset (VehiDE is not versioned)
```

## Datasets

- **Official synthetic dataset** of the challenge (`data/synthetic-dataset`): claims, policies,
  contract, expected results, SVG illustrations, repair estimate.
- **VehiDE** (recommended vehicle-damage dataset): downloaded locally following
  `data/vehide/README.md`. It is not committed to this repository.

## Limitations

- Only four official claims are evaluated; no claim of statistical generalisation.
- Clause relevance uses rules tied to clause identifiers, not semantic retrieval.
- SVG illustrations are read through their labels. For real photos the system checks quality,
  EXIF and SHA-256 only; it does not understand image content.
- Extraction relies on regular expressions; scanned PDFs (no OCR) are not supported.
- The fraud score is a heuristic with hand-set weights, not calibrated on labelled data.

## Future work

- LLM extraction agent with strict schema validation and rule-based fallback.
- Vision-language model for damage analysis on real photos (VehiDE).
- Semantic clause retrieval with exact article citation.
- Conversational agent that asks the claimant for missing documents.
- Supervised fraud model with SHAP explanations, perceptual-hash duplicate detection.
- Larger generated test set, and OCR.

Any AI agent must stay behind the existing guardrails: deterministic orchestrator, blind
arbiter, citation validation and human review.

## Security and data

Synthetic data only. No passwords, API keys or personal data are committed. Uploaded files in
the demo are processed temporarily and deleted.
