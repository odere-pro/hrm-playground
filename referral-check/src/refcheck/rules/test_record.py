"""R-M3: the record check in code finds active medicines and labs inside the maximum age."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pytest

from refcheck.contracts import CheckResult, Finding
from refcheck.rules.checklist import load_checklist
from refcheck.rules.record import record_findings
from refcheck.testkit import FIXED_NOW, FixedClock, bundle_with, fake_deps, fixture_path
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M3")
MAX_LAB_AGE_DAYS = 90
LAB_CODE = "2093-3"


def _by_element(result: object) -> dict[str, Finding]:
    assert isinstance(result, CheckResult)
    return {f.element: f for f in result.findings}


def _resources(bundle: dict[str, Any], kind: str) -> list[dict[str, Any]]:
    return [e["resource"] for e in bundle["entry"] if e["resource"]["resourceType"] == kind]


def _lab_on(tmp_path: Path, days_old: int) -> Path:
    day = (FixedClock().now().date() - timedelta(days=days_old)).isoformat()

    def mutate(bundle: dict[str, Any]) -> None:
        for lab in _resources(bundle, "Observation"):
            lab["effectiveDateTime"] = day

    return bundle_with("sr-001", tmp_path, mutate)


def _without_active_medicine(tmp_path: Path) -> Path:
    def mutate(bundle: dict[str, Any]) -> None:
        for medicine in _resources(bundle, "MedicationStatement"):
            medicine["status"] = "stopped"

    return bundle_with("sr-001", tmp_path, mutate)


def _check(path: Path, tmp_path: Path) -> dict[str, Finding]:
    return _by_element(check_bundle(path, fake_deps(tmp_path)))


def test_active_medicine_gives_present_finding_from_the_record(tmp_path: Path) -> None:
    finding = _check(fixture_path("sr-001"), tmp_path)["current_medication"]
    assert (finding.status, finding.source) == ("present", "ehr")
    assert finding.ehr_hint == "2 active MedicationStatement"


def test_no_active_medicine_gives_missing_finding_with_zero_count(tmp_path: Path) -> None:
    finding = _check(_without_active_medicine(tmp_path), tmp_path)["current_medication"]
    assert (finding.status, finding.source) == ("missing", "rule")
    assert finding.ehr_hint == "0 active MedicationStatement"


def test_lab_exactly_at_the_limit_is_recent(tmp_path: Path) -> None:
    finding = _check(_lab_on(tmp_path, MAX_LAB_AGE_DAYS), tmp_path)["recent_labs"]
    assert (finding.status, finding.source) == ("present", "ehr")


def test_lab_one_day_over_the_limit_is_outdated(tmp_path: Path) -> None:
    finding = _check(_lab_on(tmp_path, MAX_LAB_AGE_DAYS + 1), tmp_path)["recent_labs"]
    assert (finding.status, finding.source) == ("outdated", "rule")
    assert finding.ehr_hint == f"newest lab {MAX_LAB_AGE_DAYS + 1} days old, max {MAX_LAB_AGE_DAYS}"


def test_record_wins_over_text_that_says_the_labs_are_recent(tmp_path: Path) -> None:
    def mutate(bundle: dict[str, Any]) -> None:
        for request in _resources(bundle, "ServiceRequest"):
            request["note"] = [{"text": "Labs are recent and normal."}]
        for lab in _resources(bundle, "Observation"):
            lab["effectiveDateTime"] = (FIXED_NOW.date() - timedelta(days=MAX_LAB_AGE_DAYS + 30)).isoformat()

    path = bundle_with("sr-001", tmp_path, mutate)
    assert _check(path, tmp_path)["recent_labs"].status == "outdated"


def test_newest_matching_lab_decides_the_age(tmp_path: Path) -> None:
    def mutate(bundle: dict[str, Any]) -> None:
        old = _resources(bundle, "Observation")[0]
        old["effectiveDateTime"] = date(2020, 1, 1).isoformat()
        fresh = {**old, "id": "lab-fresh", "effectiveDateTime": (FIXED_NOW.date() - timedelta(days=5)).isoformat()}
        bundle["entry"].append({"resource": fresh})

    assert _check(bundle_with("sr-001", tmp_path, mutate), tmp_path)["recent_labs"].status == "present"


def test_lab_with_a_code_outside_the_checklist_does_not_count(tmp_path: Path) -> None:
    def mutate(bundle: dict[str, Any]) -> None:
        for lab in _resources(bundle, "Observation"):
            lab["code"]["coding"][0]["code"] = "0000-0"

    finding = _check(bundle_with("sr-001", tmp_path, mutate), tmp_path)["recent_labs"]
    assert (finding.status, finding.source, finding.ehr_hint) == ("missing", "rule", "0 lab results")


def test_record_findings_cover_only_elements_the_record_can_answer() -> None:
    from refcheck.fhir.bundle import load_referral
    from refcheck.testkit import load_bundle

    found = record_findings(load_referral(load_bundle("sr-001")), load_checklist(), FIXED_NOW)
    assert [f.element for f in found] == ["current_medication", "recent_labs"]
    assert LAB_CODE in load_checklist().elements[3].codes
