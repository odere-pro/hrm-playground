"""R-M7 outcome tests through `check_bundle`: the conflict fixture and the S7 negative case."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from refcheck.contracts import CheckResult, Finding
from refcheck.testkit import answer, bundle_with, fake_deps, fake_model, fixture_path
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M7")
MEDICINE_QUOTE = "No regular medicines."


def _findings(tmp_path: Path, bundle: Path, statuses: dict[str, tuple[str, str | None]]) -> dict[str, Finding]:
    result = check_bundle(bundle, fake_deps(tmp_path, fake_model(answer(statuses))))
    assert isinstance(result, CheckResult)
    return {f.element: f for f in result.findings}


def test_conflict_fixture_gives_a_conflict_finding_and_the_record_wins(tmp_path: Path) -> None:
    findings = _findings(tmp_path, fixture_path("sr-003"), {"current_medication": ("stated_absent", MEDICINE_QUOTE)})
    medicine = findings["current_medication"]
    assert medicine.status == "conflict"
    assert medicine.evidence == MEDICINE_QUOTE
    assert medicine.ehr_hint == "2 active MedicationStatement"


def test_conflict_makes_the_referral_incomplete(tmp_path: Path) -> None:
    result = check_bundle(
        fixture_path("sr-003"),
        fake_deps(tmp_path, fake_model(answer({"current_medication": ("stated_absent", MEDICINE_QUOTE)}))),
    )
    assert isinstance(result, CheckResult) and result.complete is False


def test_a_quote_not_in_the_text_gives_no_conflict_and_the_record_stands(tmp_path: Path) -> None:
    findings = _findings(tmp_path, fixture_path("sr-003"), {"current_medication": ("stated_absent", "Invented quote.")})
    assert findings["current_medication"].status == "present"


def test_text_with_no_record_item_is_not_a_conflict(tmp_path: Path) -> None:
    def drop_medicines(bundle: dict[str, Any]) -> None:
        bundle["entry"] = [e for e in bundle["entry"] if e["resource"]["resourceType"] != "MedicationStatement"]

    bundle = bundle_with("sr-003", tmp_path, drop_medicines)
    findings = _findings(tmp_path, bundle, {"current_medication": ("stated_absent", MEDICINE_QUOTE)})
    assert findings["current_medication"].status == "stated_absent"
    assert findings["current_medication"].evidence == MEDICINE_QUOTE


def test_text_cannot_overrule_an_outdated_lab(tmp_path: Path) -> None:
    findings = _findings(tmp_path, fixture_path("sr-003"), {"recent_labs": ("present", "Please assess.")})
    assert findings["recent_labs"].status == "outdated"
