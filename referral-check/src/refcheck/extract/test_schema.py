"""R-M5: the model returns a status and an exact quote per element, in a closed schema; the code never trusts it."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from refcheck.contracts import CheckResult, Finding
from refcheck.extract.schema import ExtractResult
from refcheck.testkit import answer, fake_deps, fake_model, fixture_path, raw_model
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M5")
STATUSES = {"present", "stated_absent", "missing", "unclear"}
QUOTE = "chest pain on exertion for 3 months"


def _findings(result: object) -> dict[str, Finding]:
    assert isinstance(result, CheckResult)
    return {f.element: f for f in result.findings}


def _run(tmp_path: Path, output: object) -> dict[str, Finding]:
    model = raw_model(output) if isinstance(output, str) else fake_model(output)  # type: ignore[arg-type]
    return _findings(check_bundle(fixture_path("sr-001"), fake_deps(tmp_path, model)))


def test_model_status_and_quote_reach_the_output_as_ai_findings(tmp_path: Path) -> None:
    findings = _run(tmp_path, answer({"clinical_question": ("present", QUOTE), "ecg": ("missing", None)}))
    assert findings["clinical_question"] == Finding(
        element="clinical_question", status="present", source="ai", evidence=QUOTE
    )
    assert findings["ecg"].status == "missing" and findings["ecg"].source == "ai"


@pytest.mark.parametrize("status", sorted(STATUSES))
def test_each_status_is_one_of_the_four(tmp_path: Path, status: str) -> None:
    quote = None if status == "missing" else QUOTE
    findings = _run(tmp_path, answer({"clinical_question": (status, quote)}))
    assert findings["clinical_question"].status in STATUSES


def test_element_the_model_skipped_is_unclear_from_the_rule(tmp_path: Path) -> None:
    findings = _run(tmp_path, answer({"clinical_question": ("present", QUOTE)}))
    assert findings["ecg"].status == "unclear" and findings["ecg"].source == "rule"


def test_element_outside_the_checklist_is_dropped(tmp_path: Path) -> None:
    findings = _run(tmp_path, answer({"ecg": ("missing", None), "diagnosis": ("present", QUOTE)}))
    assert "diagnosis" not in findings
    assert len(findings) == 4


@pytest.mark.parametrize(
    "output",
    [
        json.dumps({"elements": [{"element": "ecg", "status": "maybe", "quote": None}]}),
        json.dumps({"elements": [], "complete": True}),
        "not json",
    ],
)
def test_output_outside_the_schema_never_reaches_the_result(tmp_path: Path, output: str) -> None:
    result = check_bundle(fixture_path("sr-001"), fake_deps(tmp_path, raw_model(output)))
    assert isinstance(result, CheckResult)
    assert result.degraded
    assert [f for f in result.findings if f.source == "ai"] == []


def test_schema_is_closed() -> None:
    with pytest.raises(ValueError):
        ExtractResult.model_validate({"elements": [{"element": "ecg", "status": "missing", "extra": 1}]})
