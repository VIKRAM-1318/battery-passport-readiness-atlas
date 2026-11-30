"""Deterministic supplier readiness calculator for EU Battery Passport data programmes.

Implements the intake validation, Article 77 scope check, evidence-status
discipline, and per-supplier readiness share calculations described in SKILL.md.
This tool is for operational readiness planning only and does not issue a
battery passport or provide legal certification.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

VALID_CATEGORIES = {"EV", "LMT", "INDUSTRIAL"}
VALID_ROLES = {"manufacturer", "importer", "distributor", "authorized_representative"}
VALID_STATUSES = {
    "VERIFIED",
    "SUPPLIED_UNVERIFIED",
    "NOT_SUPPLIED",
    "CONFLICT",
    "CONDITION_UNRESOLVED",
    "LEGAL_REVIEW_REQUIRED",
}


class ScopeValidationError(ValueError):
    """Raised when intake metadata fails Article 77 scope or schema checks."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class DataPointRecord:
    """Single required data point for a supplier."""

    field_id: str
    status: str
    owner: str = "Unassigned"
    due_date: str | None = None
    evidence_ref: str | None = None


@dataclass
class SupplierReadiness:
    """Computed readiness summary for one supplier."""

    supplier_name: str
    required_count: int
    verified_count: int
    unverified_count: int
    missing_count: int
    conflict_count: int
    readiness_pct: int
    verdict: str
    gaps: list[dict[str, Any]] = field(default_factory=list)


def validate_scope(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate battery category, model identity, operator role, and Article 77 scope."""
    category = str(payload.get("battery_category", "")).strip().upper()
    if category not in VALID_CATEGORIES:
        raise ScopeValidationError(
            "INVALID_CATEGORY",
            f"Unsupported battery_category '{category}'. Expected one of: {sorted(VALID_CATEGORIES)}.",
        )

    battery_model = payload.get("battery_model")
    if not isinstance(battery_model, dict) or not str(battery_model.get("model_id", "")).strip():
        raise ScopeValidationError(
            "INCOMPLETE_SCOPE",
            "battery_model.model_id is required.",
        )

    operator_role = str(payload.get("operator_role", "")).strip().lower()
    if operator_role not in VALID_ROLES:
        raise ScopeValidationError(
            "INCOMPLETE_SCOPE",
            f"Unsupported or missing operator_role '{operator_role}'. Expected one of: {sorted(VALID_ROLES)}.",
        )

    capacity_kwh = battery_model.get("capacity_kwh")
    article_77_applies: bool | str = True
    scope_note = "Article 77 applies from 18 February 2027."

    if category == "INDUSTRIAL":
        if capacity_kwh is None:
            article_77_applies = "LEGAL_REVIEW_REQUIRED"
            scope_note = "Industrial battery capacity_kwh not supplied; confirm whether capacity > 2 kWh."
        else:
            try:
                cap_val = float(capacity_kwh)
            except (TypeError, ValueError) as exc:
                raise ScopeValidationError(
                    "INCOMPLETE_SCOPE",
                    f"Invalid battery_model.capacity_kwh value: {capacity_kwh!r}.",
                ) from exc
            if cap_val <= 2.0:
                article_77_applies = False
                scope_note = (
                    f"Industrial battery capacity ({cap_val} kWh) is <= 2 kWh; "
                    "Article 77 scope is not assumed without separate legal confirmation."
                )

    return {
        "battery_category": category,
        "model_id": str(battery_model["model_id"]).strip(),
        "operator_role": operator_role,
        "article_77_applies": article_77_applies,
        "scope_note": scope_note,
    }


def _compute_verdict(required_count: int, verified_count: int, gap_count: int) -> str:
    """Return rule-based readiness verdict from verified and gap counts."""
    if required_count == 0:
        return "INCOMPLETE_SCOPE"
    if gap_count == 0 and verified_count == required_count:
        return "READY"
    if gap_count <= 2 or (verified_count / required_count) >= 0.75:
        return "CONDITIONAL"
    return "NOT READY"


def evaluate_supplier(supplier_payload: dict[str, Any]) -> SupplierReadiness:
    """Compute readiness share and gap list for a single supplier."""
    name = str(supplier_payload.get("supplier_name", "")).strip()
    if not name:
        raise ScopeValidationError("INCOMPLETE_SCOPE", "Each supplier must have a non-empty supplier_name.")

    raw_items = supplier_payload.get("data_items")
    if not isinstance(raw_items, list):
        raise ScopeValidationError("INCOMPLETE_SCOPE", f"Supplier '{name}' must provide a data_items list.")

    verified_count = 0
    unverified_count = 0
    missing_count = 0
    conflict_count = 0
    gaps: list[dict[str, Any]] = []

    for idx, item in enumerate(raw_items):
        if not isinstance(item, dict):
            raise ScopeValidationError("INCOMPLETE_SCOPE", f"Supplier '{name}' item #{idx} must be an object.")
        field_id = str(item.get("field_id", "")).strip()
        status = str(item.get("status", "NOT_SUPPLIED")).strip().upper()
        if not field_id:
            raise ScopeValidationError("INCOMPLETE_SCOPE", f"Supplier '{name}' item #{idx} is missing field_id.")
        if status not in VALID_STATUSES:
            raise ScopeValidationError(
                "INCOMPLETE_SCOPE",
                f"Supplier '{name}' item '{field_id}' has invalid status '{status}'.",
            )

        record = DataPointRecord(
            field_id=field_id,
            status=status,
            owner=str(item.get("owner") or "Unassigned").strip(),
            due_date=item.get("due_date"),
            evidence_ref=item.get("evidence_ref"),
        )

        # Evidence discipline: only VERIFIED with an evidence reference counts as provided.
        if record.status == "VERIFIED" and not record.evidence_ref:
            effective_status = "SUPPLIED_UNVERIFIED"
        else:
            effective_status = record.status

        if effective_status == "VERIFIED":
            verified_count += 1
            continue

        if effective_status == "SUPPLIED_UNVERIFIED":
            unverified_count += 1
        elif effective_status == "CONFLICT":
            conflict_count += 1
        else:
            missing_count += 1

        gaps.append(
            {
                "field_id": record.field_id,
                "status": effective_status,
                "owner": record.owner,
                "due_date": record.due_date,
            }
        )

    required_count = len(raw_items)
    readiness_pct = round((verified_count / required_count) * 100) if required_count > 0 else 0
    verdict = _compute_verdict(required_count, verified_count, len(gaps))

    return SupplierReadiness(
        supplier_name=name,
        required_count=required_count,
        verified_count=verified_count,
        unverified_count=unverified_count,
        missing_count=missing_count,
        conflict_count=conflict_count,
        readiness_pct=readiness_pct,
        verdict=verdict,
        gaps=gaps,
    )


def evaluate_programme(payload: dict[str, Any]) -> dict[str, Any]:
    """Evaluate scope and all suppliers in a battery passport readiness payload."""
    scope = validate_scope(payload)
    suppliers_raw = payload.get("suppliers")
    if not isinstance(suppliers_raw, list) or not suppliers_raw:
        raise ScopeValidationError("INCOMPLETE_SCOPE", "At least one supplier entry is required.")

    suppliers = [evaluate_supplier(s) for s in suppliers_raw]
    return {
        "scope": scope,
        "disclaimer": (
            "Operational readiness planning only. No battery passport was issued, "
            "no registry submission occurred, and no compliance certification was performed."
        ),
        "suppliers": [
            {
                "supplier_name": s.supplier_name,
                "required_count": s.required_count,
                "verified_count": s.verified_count,
                "unverified_count": s.unverified_count,
                "missing_count": s.missing_count,
                "conflict_count": s.conflict_count,
                "readiness_pct": s.readiness_pct,
                "verdict": s.verdict,
                "gaps": s.gaps,
            }
            for s in suppliers
        ],
    }


def format_markdown(report: dict[str, Any]) -> str:
    """Render a readiness report as a Markdown summary table."""
    scope = report["scope"]
    lines = [
        f"# Battery Passport Readiness Report — {scope['model_id']}",
        "",
        f"- **Category:** {scope['battery_category']} | **Role:** {scope['operator_role']}",
        f"- **Article 77 Scope:** {scope['article_77_applies']} ({scope['scope_note']})",
        "",
        "| Supplier | Required | Verified | Gaps | Readiness | Verdict |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for s in report["suppliers"]:
        lines.append(
            f"| {s['supplier_name']} | {s['required_count']} | {s['verified_count']} "
            f"| {len(s['gaps'])} | {s['readiness_pct']}% | {s['verdict']} |"
        )
    lines.extend(["", f"> {report['disclaimer']}"])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for evaluating a JSON readiness input file."""
    parser = argparse.ArgumentParser(
        description="Calculate per-supplier EU Battery Passport data readiness."
    )
    parser.add_argument("input_file", type=Path, help="Path to JSON input file.")
    parser.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    args = parser.parse_args(argv)

    try:
        raw_text = args.input_file.read_text(encoding="utf-8")
        payload = json.loads(raw_text)
        report = evaluate_programme(payload)
    except FileNotFoundError:
        print(f"ERROR [INPUT_NOT_FOUND]: File not found: {args.input_file}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"ERROR [INVALID_JSON]: Failed to parse JSON: {exc}", file=sys.stderr)
        return 2
    except ScopeValidationError as exc:
        print(f"ERROR [{exc.code}]: {exc.message}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
