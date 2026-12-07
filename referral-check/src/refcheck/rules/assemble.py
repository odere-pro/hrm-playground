"""One result from the checklist and the record findings (R-M8, S18): one finding per element, in checklist order."""

from __future__ import annotations

from collections.abc import Iterable

from refcheck.contracts import CheckResult, Finding, Versions
from refcheck.fhir.bundle import Referral
from refcheck.rules.checklist import Checklist, Element

NO_PROMPT = "none"
SATISFIED = frozenset({"present", "stated_absent"})


def _is_satisfied(finding: Finding, element: Element) -> bool:
    if finding.status == "stated_absent":
        return element.absent_ok
    return finding.status in SATISFIED


def assemble(
    referral: Referral,
    checklist: Checklist,
    findings: Iterable[Finding],
    *,
    degraded: bool = False,
    prompt: str = NO_PROMPT,
    model: str | None = None,
) -> CheckResult:
    """Order the findings by checklist; an element with no finding is `missing` from the rule."""
    known = {f.element: f for f in findings}
    ordered = tuple(
        known.get(e.element) or Finding(element=e.element, status="missing", source="rule") for e in checklist.elements
    )
    complete = all(_is_satisfied(f, e) for f, e in zip(ordered, checklist.elements, strict=True))
    return CheckResult(
        referral_id=referral.referral_id,
        specialty=checklist.specialty,
        complete=complete,
        degraded=degraded,
        findings=ordered,
        versions=Versions(rules=checklist.version, prompt=prompt, model=model),
    )
