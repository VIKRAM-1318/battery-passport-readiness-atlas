"""Unit tests for scripts/readiness_calculator.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from readiness_calculator import (  # noqa: E402
    ScopeValidationError,
    evaluate_programme,
    evaluate_supplier,
    main,
    validate_scope,
)


def test_sample_input_matches_worked_example() -> None:
    sample_path = ROOT / "examples" / "sample-input.json"
    payload = json.loads(sample_path.read_text(encoding="utf-8"))
    report = evaluate_programme(payload)

    assert report["scope"]["battery_category"] == "EV"
    assert report["scope"]["article_77_applies"] is True

    by_name = {s["supplier_name"]: s for s in report["suppliers"]}
    assert by_name["Supplier A (example)"]["readiness_pct"] == 83
    assert by_name["Supplier A (example)"]["verdict"] == "CONDITIONAL"
    assert by_name["Supplier B (example)"]["readiness_pct"] == 100
    assert by_name["Supplier B (example)"]["verdict"] == "READY"
    assert by_name["Supplier C (example)"]["readiness_pct"] == 58
    assert by_name["Supplier C (example)"]["verdict"] == "NOT READY"


def test_verified_without_evidence_ref_downgraded_to_unverified() -> None:
    supplier = evaluate_supplier(
        {
            "supplier_name": "Example Cell Co",
            "data_items": [
                {"field_id": "DP-01", "status": "VERIFIED", "evidence_ref": None},
                {"field_id": "DP-02", "status": "VERIFIED", "evidence_ref": "report.pdf"},
            ],
        }
    )
    assert supplier.verified_count == 1
    assert supplier.unverified_count == 1
    assert supplier.readiness_pct == 50
    assert supplier.gaps[0]["status"] == "SUPPLIED_UNVERIFIED"


def test_invalid_category_raises_structured_error() -> None:
    with pytest.raises(ScopeValidationError) as exc_info:
        validate_scope(
            {
                "battery_category": "PORTABLE",
                "battery_model": {"model_id": "M-1"},
                "operator_role": "manufacturer",
            }
        )
    assert exc_info.value.code == "INVALID_CATEGORY"


def test_industrial_battery_under_2kwh_does_not_assume_article_77() -> None:
    scope = validate_scope(
        {
            "battery_category": "INDUSTRIAL",
            "battery_model": {"model_id": "IND-1.8", "capacity_kwh": 1.8},
            "operator_role": "importer",
        }
    )
    assert scope["article_77_applies"] is False


def test_cli_json_and_missing_file_exit_codes(capsys: pytest.CaptureFixture[str]) -> None:
    sample_path = ROOT / "examples" / "sample-input.json"
    exit_code = main([str(sample_path), "--format", "json"])
    assert exit_code == 0
    out = capsys.readouterr().out
    parsed = json.loads(out)
    assert len(parsed["suppliers"]) == 3

    missing_code = main([str(ROOT / "examples" / "does-not-exist.json")])
    assert missing_code == 2
