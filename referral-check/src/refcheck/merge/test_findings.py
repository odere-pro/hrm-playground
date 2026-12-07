"""Merge rules (R-M7): the record wins for facts; text that says the opposite of the record is a conflict."""

from __future__ import annotations

import pytest

from refcheck.contracts import Finding
from refcheck.extract.schema import ElementStatus
from refcheck.merge.findings import merge_findings
from refcheck.rules.checklist import load_checklist

pytestmark = pytest.mark.req("R-M7")
CHECKLIST = load_checklist()
MEDICINE_HINT = "2 active MedicationStatement"
RECORD_PRESENT = Finding(element="current_medication", status="present", source="ehr", ehr_hint=MEDICINE_HINT)
RECORD_MISSING = Finding(element="current_medication", status="missing", source="rule", ehr_hint="0 active")


def _answer(status: str, quote: str | None) -> list[ElementStatus]:
    return [ElementStatus(element="current_medication", status=status, quote=quote)]  # type: ignore[arg-type]


def _by_name(findings: tuple[Finding, ...]) -> dict[str, Finding]:
    return {f.element: f for f in findings}


def test_stated_absent_against_an_active_record_item_is_a_conflict() -> None:
    merged = _by_name(merge_findings(CHECKLIST, (RECORD_PRESENT,), _answer("stated_absent", "No regular medicines.")))
    found = merged["current_medication"]
    assert found.status == "conflict"
    assert found.evidence == "No regular medicines."
    assert found.ehr_hint == MEDICINE_HINT


def test_text_present_with_no_record_item_is_not_a_conflict() -> None:
    merged = _by_name(merge_findings(CHECKLIST, (RECORD_MISSING,), _answer("present", "Takes a beta blocker.")))
    assert merged["current_medication"] == RECORD_MISSING


def test_text_absent_with_no_record_item_is_not_a_conflict() -> None:
    merged = _by_name(merge_findings(CHECKLIST, (RECORD_MISSING,), _answer("stated_absent", "No medicines.")))
    found = merged["current_medication"]
    assert (found.status, found.source, found.evidence) == ("stated_absent", "ai", "No medicines.")


def test_record_finding_replaces_the_text_answer_for_facts() -> None:
    outdated = Finding(element="recent_labs", status="outdated", source="rule", ehr_hint="old")
    answers = [ElementStatus(element="recent_labs", status="present", quote="Labs are recent.")]
    assert _by_name(merge_findings(CHECKLIST, (outdated,), answers))["recent_labs"] == outdated


def test_text_only_elements_come_from_the_model_and_one_finding_per_element() -> None:
    answers = [ElementStatus(element="ecg", status="present", quote="ECG attached.")]
    merged = merge_findings(CHECKLIST, (RECORD_PRESENT,), answers)
    assert _by_name(merged)["ecg"].source == "ai"
    assert len({f.element for f in merged}) == len(merged)


def test_no_answers_leave_record_findings_and_unclear_text_elements() -> None:
    merged = _by_name(merge_findings(CHECKLIST, (RECORD_PRESENT,), None))
    assert merged["current_medication"] == RECORD_PRESENT
    assert (merged["ecg"].status, merged["ecg"].source) == ("unclear", "rule")
