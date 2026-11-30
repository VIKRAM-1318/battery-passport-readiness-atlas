# Battery Passport Readiness Atlas

**Get your battery suppliers' data ready for the EU battery passport — know exactly which data points each supplier is missing, and who owns each gap.**

- **Agensi:** https://agensi.io/skills/battery-passport-readiness-atlas — Free — was $79, made free 30 Nov 2026
- **Version:** 1.1.0 (senior rework; was 1.0.0 in the live SKILL.md file)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

**GitHub:** [https://github.com/VIKRAM-1318/battery-passport-readiness-atlas](https://github.com/VIKRAM-1318/battery-passport-readiness-atlas)

## Who this is for

US battery and EV supply-chain teams selling into the EU. Honest scope note: this is EU Regulation (EU) 2023/1542, Article 77, from 18 February 2027. It is not a US regulation, and it does not issue a passport.

## What you get

A gated, evidence-first workflow that returns a verdict (PASS / CONDITIONAL / BLOCKED / UNKNOWN) with a findings table, the evidence behind each finding, and a concrete fix or next step for each one. Unknowns are marked UNKNOWN — never passed.

## Sample input

- Battery model and category: EV battery (fictional example)
- Bill of materials and supplier component list (fictional)
- Current Commission guidance and consolidated Regulation (EU) 2023/1542, retrieved at run time
- Existing data dictionary and supplier declarations (fictional)

## Sample output

*All supplier names, figures, and percentages below are fictional example values, not a real customer result.*

| Example supplier | Data items required | Provided | Missing | Readiness |
|---|---|---|---|---|
| Supplier A (example) | 12 | 10 | 2 — recycled-content certificate, due-diligence statement | 83% |
| Supplier B (example) | 12 | 12 | None | 100% |
| Supplier C (example) | 12 | 7 | 5 — composition data, carbon-footprint report, and 3 others | 58% |

**Readiness verdict:** Supplier B is **READY**; Supplier A is **CONDITIONAL** with two items outstanding; Supplier C is **NOT READY** with five items outstanding. The programme records an owner and a due date for each missing item and re-measures readiness when evidence arrives. Percentages are illustrative worked examples, not measured results for any real supplier.

## How to run it

1. Install the skill on Agensi and load SKILL.md in your agent.
2. Supply your own real inputs (see "Sample input" above for the shape).
3. Follow the workflow in SKILL.md in order; do not skip the evidence step.
4. Read the verdict, then the findings, then the fixes.

## Honest limits

- This is operational readiness planning, not legal advice, an official conformity assessment, or a compliance certification.
- It does not create, publish, register, or claim to issue a battery passport. No registry submission is made.
- Do not treat all 71 guidance data points as mandatory for every category — applicability is per category, from the current official source.
- A supplier assertion without corroborating evidence is SUPPLIED_UNVERIFIED, not VERIFIED.

## Rework notes

See REWORK-NOTES.md for exactly what changed in this senior rework, and CHANGELOG.md for the version history. Price, slug, and core purpose are unchanged.
