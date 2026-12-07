"""Merge record findings and model answers into one finding per checklist element (R-M7)."""

from __future__ import annotations

from collections.abc import Sequence

from refcheck.contracts import Finding
from refcheck.extract.findings import model_findings
from refcheck.extract.schema import ElementStatus
from refcheck.rules.checklist import Checklist


def _against_record(record: Finding, answer: ElementStatus | None) -> Finding:
    """S7: `stated_absent` text against a present record item gives `conflict`.

    A missing record item with `stated_absent` text keeps the text: the referral says there is none.
    Otherwise the record wins.
    """
    if record.status == "present" and answer is not None and answer.status == "stated_absent":
        return Finding(
            element=record.element,
            status="conflict",
            source="ehr",
            evidence=answer.quote,
            ehr_hint=record.ehr_hint,
        )
    if record.status == "missing" and answer is not None and answer.status == "stated_absent":
        return Finding(element=record.element, status="stated_absent", source="ai", evidence=answer.quote)
    return record


def merge_findings(
    checklist: Checklist, record: Sequence[Finding], answers: Sequence[ElementStatus] | None
) -> tuple[Finding, ...]:
    """Record findings, with conflicts, then the text-only elements from the model."""
    by_name = {a.element: a for a in answers or ()}
    checked = tuple(_against_record(f, by_name.get(f.element)) for f in record)
    return (*checked, *model_findings(checklist, answers))
