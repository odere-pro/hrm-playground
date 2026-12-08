"""Record check in code (R-M3): active medicines and labs inside the maximum age. No model here."""

from __future__ import annotations

from datetime import datetime

from refcheck.contracts import Finding
from refcheck.fhir.bundle import Referral
from refcheck.rules.checklist import Checklist, Element

ACTIVE = "active"


def _medication(referral: Referral, element: Element) -> Finding:
    count = sum(1 for m in referral.medications if m.status == ACTIVE)
    hint = f"{count} active MedicationStatement"
    if count == 0:
        return Finding(element=element.element, status="missing", source="rule", ehr_hint=hint)
    return Finding(element=element.element, status="present", source="ehr", ehr_hint=hint)


def _lab(referral: Referral, element: Element, now: datetime) -> Finding:
    ages = sorted((now.date() - lab.taken).days for lab in referral.labs if lab.code in element.codes)
    if not ages:
        return Finding(element=element.element, status="missing", source="rule", ehr_hint="0 lab results")
    newest, limit = ages[0], element.max_lab_age_days
    if limit is not None and newest > limit:
        hint = f"newest lab {newest} days old, max {limit}"
        return Finding(element=element.element, status="outdated", source="rule", ehr_hint=hint)
    return Finding(element=element.element, status="present", source="ehr", ehr_hint=f"{len(ages)} lab results")


def record_findings(referral: Referral, checklist: Checklist, now: datetime) -> tuple[Finding, ...]:
    """One finding per element that the record can answer, in checklist order. A lab at the limit is recent."""
    found: list[Finding] = []
    for element in checklist.elements:
        if element.record == "medication":
            found.append(_medication(referral, element))
        elif element.record == "lab":
            found.append(_lab(referral, element, now))
    return tuple(found)
