# Battery Passport Readiness Atlas

Supplier data readiness toolkit and operational workflow for **EU Regulation (EU) 2023/1542 (Article 77 & Annex XIII)** — track which required battery passport data points each supplier has evidenced, surface missing or unverified items, and assign clear gap ownership ahead of the **18 February 2027** mandate.

- **Agensi Listing:** https://agensi.io/skills/battery-passport-readiness-atlas (Free)
- **License:** MIT — see [LICENSE](LICENSE)

---

## Project Overview

From **18 February 2027**, Regulation (EU) 2023/1542 Article 77 requires a digital battery passport for electric vehicle (EV), light means of transport (LMT), and industrial batteries above 2 kWh placed on the EU market. Because a passport is only as complete as the upstream supplier evidence behind it, this repository provides:

1. **A structured operational workflow (`SKILL.md`)** for scoping Article 77 applicability, mapping official data points to suppliers and access classes, building supplier request packs, and tracking remediation gates.
2. **A deterministic Python readiness calculator (`scripts/readiness_calculator.py`)** that validates intake scope, enforces evidence provenance rules (`VERIFIED` requires an `evidence_ref`), computes per-supplier readiness percentages, and outputs rule-based verdicts (`READY`, `CONDITIONAL`, `NOT READY`).

> **Scope Notice:** This repository supports operational readiness planning only. It is not legal advice, does not perform conformity assessment or compliance certification, and does not issue or register a battery passport.

---

## Key Features

- **Category-Scoped Applicability:** Evaluates EV, LMT, and industrial batteries (`> 2 kWh`) per Article 77 without assuming all 71 Commission guidance data points apply uniformly.
- **Evidence-First Discipline:** Assertions without a supporting `evidence_ref` are automatically downgraded to `SUPPLIED_UNVERIFIED` and excluded from verified readiness counts.
- **Conflict & Unknown Preservation:** Preserves `CONFLICT`, `CONDITION_UNRESOLVED`, and `LEGAL_REVIEW_REQUIRED` states rather than silently picking a value.
- **Access Class Separation:** Distinguishes public data, notified-body/market-surveillance authority data, and legitimate-interest data where supported by the legal source.
- **Deterministic Readiness Scoring:** Readiness is strictly `round((verified_count / required_count) * 100)` per supplier—no opaque or invented compliance scores.
- **Rule-Based Verdicts:**
  - `READY` — 100% of required items verified with evidence
  - `CONDITIONAL` — ≤ 2 gaps remaining or ≥ 75% verified
  - `NOT READY` — > 2 gaps and < 75% verified

---

## Architecture & Workflow

```mermaid
flowchart TD
    A["Intake Payload (Category, Model, Role, Suppliers)"] --> B{"Scope & Article 77 Check"}
    B -- "Invalid category / missing ID" --> E["Structured Error (INVALID_CATEGORY / INCOMPLETE_SCOPE)"]
    B -- "Valid EV / LMT / Industrial > 2 kWh" --> C["Data-Point & Evidence Evaluation"]
    C --> D{"Evidence Ref Present?"}
    D -- "Yes & VERIFIED" --> F["Count as Verified"]
    D -- "Missing Ref / Unverified / Conflict" --> G["Log Gap (Owner + Due Date)"]
    F --> H["Compute Readiness % & Verdict"]
    G --> H
    H --> I["Markdown / JSON Readiness Report & Request Pack"]
```

---

## UI & Dashboard Layout Preview

```text
+----------------------------------------------------------------------------------+
| BATTERY PASSPORT READINESS ATLAS                   Model: EXAMPLE-EV-75KWH (EV)  |
| Role: manufacturer  |  Article 77 Scope: Applies (18 Feb 2027)                   |
+----------------------------------------------------------------------------------+
| SUPPLIER READINESS SUMMARY                                                       |
|----------------------------------------------------------------------------------|
| Supplier                | Req | Ver | Gaps | Readiness | Verdict                 |
|-------------------------+-----+-----+------+-----------+-------------------------|
| Supplier B (example)    |  12 |  12 |    0 |      100% | [ READY       ]         |
| Supplier A (example)    |  12 |  10 |    2 |       83% | [ CONDITIONAL ]         |
| Supplier C (example)    |  12 |   7 |    5 |       58% | [ NOT READY   ]         |
+----------------------------------------------------------------------------------+
| TOP OPEN GAPS                                                                    |
| 1. Supplier A | recycled-content-certificate | NOT_SUPPLIED        | Compliance  |
| 2. Supplier A | due-diligence-statement      | NOT_SUPPLIED        | Compliance  |
| 3. Supplier C | carbon-footprint-report      | SUPPLIED_UNVERIFIED | Sustainab.  |
| 4. Supplier C | DP-11                        | CONFLICT            | Quality     |
+----------------------------------------------------------------------------------+
```

### Listing Visual

![Battery Passport Readiness Atlas Agensi listing](assets/proof-5-seven-free.png)

---

## Repository Structure

```text
battery-passport-readiness-atlas/
├── SKILL.md                          # Operational readiness workflow & schema specification
├── scripts/
│   └── readiness_calculator.py       # Zero-dependency Python readiness & scope CLI
├── tests/
│   └── test_readiness_calculator.py  # Automated unit & CLI tests (pytest)
├── examples/
│   ├── sample-input.json             # Fictional 3-supplier EV battery input payload
│   └── sample-output.md              # Worked readiness & gap register example
├── assets/
│   └── proof-5-seven-free.png        # Agensi listing screenshot
├── CHANGELOG.md
├── LICENSE
└── README.md
```

---

## Setup & Installation

The readiness calculator uses Python 3.10+ standard library modules only—no external runtime packages or API keys are required.

```powershell
git clone https://github.com/VIKRAM-1318/battery-passport-readiness-atlas.git
cd battery-passport-readiness-atlas
python --version
```

To run the test suite, ensure `pytest` is installed:

```powershell
pip install pytest
```

---

## Usage

### 1. Run the Readiness Calculator CLI

Evaluate a supplier readiness JSON payload and render a Markdown summary table:

```powershell
python scripts/readiness_calculator.py examples/sample-input.json
```

Output structured JSON for downstream reporting or CI gates:

```powershell
python scripts/readiness_calculator.py examples/sample-input.json --format json
```

### 2. Sample Output (`examples/sample-input.json`)

| Supplier | Required | Verified | Gaps | Readiness | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| Supplier A (example) | 12 | 10 | 2 | 83% | CONDITIONAL |
| Supplier B (example) | 12 | 12 | 0 | 100% | READY |
| Supplier C (example) | 12 | 7 | 5 | 58% | NOT READY |

### 3. Operational Workflow (`SKILL.md`)

Load `SKILL.md` into your workspace runner along with your battery model metadata, bill of materials, supplier declarations, and current European Commission guidance (21 August 2026) / Regulation (EU) 2023/1542 text.

---

## Testing & Verification

Run syntax compilation and the unit test suite:

```powershell
python -m py_compile scripts/readiness_calculator.py tests/test_readiness_calculator.py
python -m pytest -v
```

---

## Security & Data Hygiene

- **No secrets or credentials:** Never paste API keys, portal passwords, or raw personal data into input payloads or evidence logs.
- **Untrusted input handling:** Treat external supplier files and declarations as unverified until corroborated by a documented `evidence_ref`.
- **Least-privilege separation:** Keep supplier-specific confidential records isolated across suppliers and access classes.

---

## License

MIT — see [LICENSE](LICENSE).
