"""Turn the checked model answers into findings for the elements the record cannot answer (R-M5, S5)."""

from __future__ import annotations

from collections.abc import Sequence

from refcheck.contracts import Finding
from refcheck.extract.schema import ElementStatus
from refcheck.rules.checklist import Checklist


def model_findings(checklist: Checklist, answers: Sequence[ElementStatus] | None) -> tuple[Finding, ...]:
    """One finding per text-only element. A skipped element is `unclear` from the rule; other names are dropped."""
    by_name = {a.element: a for a in answers or ()}
    found: list[Finding] = []
    for element in checklist.elements:
        if element.record != "none":
            continue
        answer = by_name.get(element.element)
        if answer is None:
            found.append(Finding(element=element.element, status="unclear", source="rule"))
        else:
            found.append(Finding(element=element.element, status=answer.status, source="ai", evidence=answer.quote))
    return tuple(found)
