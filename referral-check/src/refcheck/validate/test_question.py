"""R-M5, R-M11: a clinical question quote holds a question; a complaint alone is `unclear` (S17)."""

from __future__ import annotations

from pathlib import Path

import pytest

from refcheck.contracts import CheckResult
from refcheck.extract.schema import ElementStatus
from refcheck.testkit import answer, fake_deps, fake_model, fixture_path
from refcheck.validate.question import check_question
from refcheck.wiring import check_bundle

COMPLAINT = "Dizziness and near-syncope for 1 weeks."
QUESTION = "Question: stable angina?"
SWEDISH_QUESTION = "Fråga: stabil angina?"


def _answer(element: str, status: str, quote: str | None) -> ElementStatus:
    return ElementStatus(element=element, status=status, quote=quote)  # type: ignore[arg-type]


@pytest.mark.req("R-M5")
@pytest.mark.req("R-M11")
def test_complaint_quote_for_the_clinical_question_becomes_unclear() -> None:
    (checked,) = check_question([_answer("clinical_question", "present", COMPLAINT)])
    assert checked.status == "unclear"
    assert checked.quote == COMPLAINT


@pytest.mark.req("R-M5")
@pytest.mark.parametrize("quote", [QUESTION, SWEDISH_QUESTION])
def test_quote_with_a_question_keeps_its_status(quote: str) -> None:
    (checked,) = check_question([_answer("clinical_question", "present", quote)])
    assert checked.status == "present"


@pytest.mark.req("R-M5")
@pytest.mark.parametrize("status", ["missing", "unclear", "stated_absent"])
def test_other_statuses_are_not_changed(status: str) -> None:
    answer = _answer("clinical_question", status, None if status == "missing" else COMPLAINT)
    assert check_question([answer]) == (answer,)


@pytest.mark.req("R-M5")
def test_other_elements_are_not_changed() -> None:
    answer = _answer("ecg", "present", "ECG done last week, sinus rhythm.")
    assert check_question([answer]) == (answer,)


@pytest.mark.req("R-M5")
def test_input_is_not_changed() -> None:
    answers = [_answer("clinical_question", "present", COMPLAINT)]
    check_question(answers)
    assert answers[0].status == "present"


@pytest.mark.req("R-M5")
@pytest.mark.req("R-M11")
def test_check_lists_a_vague_clinical_question_as_unclear(tmp_path: Path) -> None:
    quote = "chest pain on exertion for 3 months"
    model = fake_model(answer({"clinical_question": ("present", quote)}))
    result = check_bundle(fixture_path("sr-001"), fake_deps(tmp_path, model))
    assert isinstance(result, CheckResult)
    finding = next(f for f in result.findings if f.element == "clinical_question")
    assert (finding.status, finding.evidence) == ("unclear", quote)
    assert result.complete is False
