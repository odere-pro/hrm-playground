"""R-M6: a quote that is not in the text sent to the model turns the finding into `unclear`."""

from __future__ import annotations

from pathlib import Path

import pytest

from refcheck.contracts import CheckResult, Finding
from refcheck.testkit import fake_deps, fake_model, fixture_path
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M6")


def _answer(element: str, status: str, quote: str | None) -> dict[str, object]:
    others = [
        {"element": n, "status": "missing", "quote": None}
        for n in ("clinical_question", "current_medication", "ecg", "recent_labs")
        if n != element
    ]
    return {"elements": [{"element": element, "status": status, "quote": quote}, *others]}


def _finding(tmp_path: Path, bundle: str, answer: dict[str, object], element: str) -> Finding:
    result = check_bundle(fixture_path(bundle), fake_deps(tmp_path, fake_model(answer)))
    assert isinstance(result, CheckResult)
    return next(f for f in result.findings if f.element == element)


def test_hand_made_bad_quote_is_downgraded(tmp_path: Path) -> None:
    answer = _answer("ecg", "present", "ECG shows sinus rhythm.")
    finding = _finding(tmp_path, "sr-001", answer, "ecg")
    assert finding.status == "unclear"
    assert finding.evidence is None


def test_exact_quote_keeps_its_status(tmp_path: Path) -> None:
    answer = _answer("clinical_question", "present", "chest pain on exertion for 3 months")
    finding = _finding(tmp_path, "sr-001", answer, "clinical_question")
    assert finding.status == "present"
    assert finding.evidence == "chest pain on exertion for 3 months"


def test_present_without_a_quote_is_downgraded(tmp_path: Path) -> None:
    finding = _finding(tmp_path, "sr-001", _answer("ecg", "present", None), "ecg")
    assert finding.status == "unclear"


def test_quote_of_a_masked_token_is_checked_against_the_masked_text(tmp_path: Path) -> None:
    answer = _answer("clinical_question", "present", "[NAME-1]")
    assert _finding(tmp_path, "sr-002", answer, "clinical_question").status == "present"
