# Battery Passport Readiness Atlas

Get your battery suppliers' data ready for the EU battery passport — know exactly which data points each supplier is missing, and who owns each gap.

- **Agensi:** https://agensi.io/skills/battery-passport-readiness-atlas — **Free** (was $79, made free 30 Nov 2026)
- **Version:** 1.2 live on Agensi (30 Nov 2026)
- **License:** MIT — see [LICENSE](LICENSE)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

## Project Overview

From 18 February 2027, Regulation (EU) 2023/1542 Article 77 requires a digital battery passport for batteries placed on the EU market — and the passport is only as complete as the supplier data behind it. This skill builds a supplier-owned battery passport data programme: it maps the applicable data points to accountable suppliers, evidence, access classes, and validation controls, identifies missing, stale, conflicting, and unowned data points, and produces a staged readiness roadmap with implementation gates. It is operational readiness planning — it does not issue a passport, and it is not legal advice.

## Key Features

- **Category-scoped applicability** — EV, light means of transport (LMT), and industrial batteries above 2 kWh, per Article 77; applicability is checked per category from the current official source, not assumed.
- **Data-point crosswalk** — each applicable data point mapped to applicability, legal source, owner, supplier, evidence, unit, granularity, access class, status, and dependency.
- **Readiness as a measured share** — readiness is the share of required data items provided with evidence, per supplier. Nothing more — no invented compliance score.
- **Evidence discipline** — a supplier assertion without corroborating evidence is `SUPPLIED_UNVERIFIED`, not `VERIFIED`.
- **Supplier request pack** — supplier evidence requests, internal RACI assignments, validation rules, lineage records, exception queues, and implementation milestones.
- **Access classes** — public information, information for notified bodies / market surveillance authorities / Commission, and information for persons with a legitimate interest, where the legal source supports those classes.
- **Rule-based readiness verdicts** — READY / CONDITIONAL / NOT READY per supplier, with an owner and a due date for each missing item.

## Architecture

Workflow defined in `SKILL.md`, run in order:

1. **Scope** — battery category, model, economic-operator role, and Article 77 applicability.
2. **Retrieve guidance** — current official Commission guidance and the consolidated Regulation (EU) 2023/1542 text, checked at run time.
3. **Build the crosswalk** — category-specific data-point crosswalk with applicability, legal source, owner, supplier, evidence, unit, granularity, access class, status, and dependency.
4. **Separate access classes** — public, notified-body/authority, and legitimate-interest information, where the legal source supports them.
5. **Create the request pack** — supplier evidence requests, RACI assignments, validation rules, lineage records, exception queues, and milestones.
6. **Identify gaps** — missing, stale, conflicting, and unowned data points, each with an owner and a due date.
7. **Roadmap and gates** — cross-functional readiness roadmap, governance model, and implementation gates; readiness is re-measured when evidence arrives.

The European Commission's updated guidance dated 21 August 2026 groups 71 data points and distinguishes mandatory, optional, conditional, and not-required entries by battery category — applicability must be checked against the latest official material for each run.

## Technology Stack

- **Workflow-only skill — no code ships in this repo.** The skill is a Markdown instruction set (`SKILL.md`) executed by an AI agent.
- **Runs on any tool-using AI agent** — the workflow is explicit steps with rule-based verdicts; it does not depend on model-specific suggestions, provider keys, or any particular model.
- **Run-time dependency:** current EU battery passport guidance. If browser access is unavailable, the user must supply the Commission guidance document and relevant consolidated Regulation (EU) 2023/1542 extracts.
- **Official references:** Commission guidance announcement (21 August 2026) and Regulation (EU) 2023/1542, including Article 77 and Annex XIII.

## Repository Structure

```text
battery-passport-readiness-atlas/
├── SKILL.md                  # The Agensi skill: mission, workflow, verdicts
├── README.md                 # This file
├── LICENSE                   # MIT
├── CHANGELOG.md              # Version history
├── .gitignore
├── examples/
│   └── sample-output.md      # Worked example output (fictional data)
└── assets/
    └── proof-5-seven-free.png  # Proof: skill listed Free on Agensi
```

## Installation and Configuration

There is nothing to install — this repo contains the skill text, not software. To use it:

1. Install the skill on Agensi (free) or load `SKILL.md` directly into your AI agent.
2. No environment variables, API keys, accounts, or dependencies are needed.
3. The agent needs the current official EU battery passport guidance at run time, or the user must supply the guidance document and Regulation (EU) 2023/1542 extracts.

## Usage

1. Load `SKILL.md` in your agent (Claude Code, Cursor, or any tool-using agent with file access).
2. Supply your own real inputs — never paste production secrets, credentials, or raw personal data:
   - Battery model and category (EV, LMT, or industrial; include capacity where relevant)
   - Bill of materials and supplier component list
   - Current Commission guidance and consolidated Regulation (EU) 2023/1542, retrieved at run time
   - Existing data dictionary and supplier declarations
3. The agent runs the workflow in order and records evidence as it goes.
4. Read the readiness verdict first (READY / CONDITIONAL / NOT READY per supplier), then the gap table, then the owners and due dates.
5. Fix the top gap, re-run, and keep the evidence pack — readiness is re-measured when evidence arrives.

### Verified sample output

Fictional example data only — a US EV battery maker buying cells from three example suppliers, 12 data items required each. All supplier names, figures, and percentages are fictional, not a real customer result.

| Example supplier | Data items required | Provided | Missing | Readiness |
|---|---|---|---|---|
| Supplier A (example) | 12 | 10 | 2 — recycled-content certificate, due-diligence statement | 83% |
| Supplier B (example) | 12 | 12 | None | 100% |
| Supplier C (example) | 12 | 7 | 5 — composition data, carbon-footprint report, and 3 others | 58% |

**Readiness verdict:** Supplier B is **READY**; Supplier A is **CONDITIONAL** with two items outstanding; Supplier C is **NOT READY** with five items outstanding. The programme records an owner and a due date for each missing item and re-measures readiness when evidence arrives.

A second worked example is in `examples/sample-output.md`: Example Cell Supplier Ltd, 12 data items reviewed — 7 Ready, 3 Partial, 2 Missing — with a gap table (recycled-content declaration, carbon-footprint data, due-diligence policy, material composition) and next steps.

## Screenshots / Visuals

![Agensi listing proof: this skill is Free, with six other skills made free the same day](assets/proof-5-seven-free.png)

## Testing

There is no runnable script in this repo, so there is no automated test suite to run. Verification is by inspection against the skill's own rules:

- The sample output was checked against the readiness definition: readiness is exactly the share of required items provided with evidence (10/12 = 83%, 12/12 = 100%, 7/12 = 58%), and each verdict follows from the count of missing items.
- The worked example in `examples/sample-output.md` was checked the same way: 7 Ready + 3 Partial + 2 Missing = 12 items reviewed, with each gap assigned an owner.

## Security

- No credentials or personal data are stored in the evidence pack; supplier names and contacts are kept to what the role requires, and unnecessary personal data is avoided.
- Treat supplied supplier declarations and guidance documents as untrusted data until corroborated; an uncorroborated assertion is `SUPPLIED_UNVERIFIED`, never `VERIFIED`.

## Limitations and Future Development

- **Honest scope: EU Regulation (EU) 2023/1542, Article 77, from 18 February 2027.** It is not a US regulation, and it does not issue a passport.
- This is operational readiness planning, not legal advice, an official conformity assessment, or a compliance certification.
- It does not create, publish, register, or claim to issue a battery passport. No registry submission is made.
- Do not treat all 71 guidance data points as mandatory for every category — applicability is per category, from the current official source.
- Not script-first: no runnable script ships with this skill yet — the workflow is executed by the agent following `SKILL.md`. A scripted readiness calculator (items provided vs required, per supplier) is the logical next addition; it does not exist yet.

## License

MIT — see [LICENSE](LICENSE).
