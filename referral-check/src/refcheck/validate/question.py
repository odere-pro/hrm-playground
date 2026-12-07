"""Question check (R-M5, R-M11, S17): a `present` clinical question needs a quote that holds a question."""

from __future__ import annotations

from collections.abc import Sequence

from refcheck.extract.schema import ElementStatus

QUESTION_ELEMENT = "clinical_question"
QUESTION_MARK = "?"


def _is_complaint_only(answer: ElementStatus) -> bool:
    return (
        answer.element == QUESTION_ELEMENT and answer.status == "present" and QUESTION_MARK not in (answer.quote or "")
    )


def check_question(answers: Sequence[ElementStatus]) -> tuple[ElementStatus, ...]:
    """Return new answers. A `present` clinical question whose quote has no question mark gives `unclear`."""
    return tuple(
        ElementStatus(element=a.element, status="unclear", quote=a.quote) if _is_complaint_only(a) else a
        for a in answers
    )
