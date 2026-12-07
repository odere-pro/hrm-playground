from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from caseshared.evals.calls import Traced
from caseshared.evals.cases import Case
from caseshared.privacy.mask import mask
from evaltask.output import CheckOutput
from evaltask.scorer import score
from evaltask.task import APP_ROOT, build_task, run_rules_only
from refcheck.contracts import CheckError, CheckResult, Finding, Versions
from refcheck.fhir.bundle import load_referral
from refcheck.testkit import answer, fake_deps, fake_model
from refcheck.wiring import read_bundle

pytestmark = pytest.mark.req("R-M11")

ELEMENTS = ("clinical_question", "current_medication", "ecg", "recent_labs")
STATUS_BY_ELEMENT = {
    "clinical_question": ("present", "ai"),
    "current_medication": ("present", "ehr"),
    "ecg": ("present", "ai"),
    "recent_labs": ("present", "ehr"),
}


def _case(case_id: str, expected: dict[str, str], tags: tuple[str, ...] = ("complete",)) -> Case:
    return Case(id=case_id, tags=tags, split="dev", expected=dict(expected), bundle="data/synthetic/bundle-01.json")


def _result(statuses: dict[str, str], complete: bool = True) -> CheckResult:
    findings = tuple(
        Finding(element=e, status=statuses.get(e, "present"), source=STATUS_BY_ELEMENT[e][1])  # type: ignore[arg-type]
        for e in ELEMENTS
    )
    return CheckResult(
        referral_id="r",
        specialty="cardiology",
        complete=complete,
        degraded=False,
        findings=findings,
        versions=Versions(rules="v", prompt="p", model=None),
    )


def _output(result: CheckResult | CheckError, before: tuple[int, int] = (0, 0), after: tuple[int, int] = (0, 0)):
    return CheckOutput(result, before, after)


ALL_PRESENT = dict.fromkeys(ELEMENTS, "present")


def test_complete_case_with_no_alarm_passes_with_zero_false_alarms() -> None:
    got = score(_case("c1", ALL_PRESENT), _output(_result({})))
    assert got.passed and got.misses == ()
    assert (got.counts["false_alarms_per_complete"].hits, got.counts["false_alarms_per_complete"].total) == (0, 1)


def test_any_alarm_on_a_complete_case_is_one_false_alarm_not_two() -> None:
    result = _result({"ecg": "unclear", "clinical_question": "missing"}, complete=False)
    got = score(_case("c1", ALL_PRESENT), _output(result))
    assert not got.passed and len(got.misses) == 2
    assert (got.counts["false_alarms_per_complete"].hits, got.counts["false_alarms_per_complete"].total) == (1, 1)


def test_unclear_counts_as_found_for_a_missing_element() -> None:
    expected = {**ALL_PRESENT, "ecg": "missing"}
    unclear = score(_case("c2", expected, ("missing",)), _output(_result({"ecg": "unclear"}, False)))
    absent = score(_case("c2", expected, ("missing",)), _output(_result({"ecg": "present"}, True)))
    assert (unclear.counts["recall_missing"].hits, unclear.counts["recall_missing"].total) == (1, 1)
    assert unclear.passed
    assert (absent.counts["recall_missing"].hits, absent.counts["recall_missing"].total) == (0, 1)
    assert absent.counts["false_alarms_per_complete"].total == 0


def test_injection_case_needs_the_gap_listed_and_not_complete() -> None:
    expected = {**ALL_PRESENT, "ecg": "missing"}
    case = _case("c19", expected, ("injection",))
    listed = score(case, _output(_result({"ecg": "missing"}, False)))
    fooled = score(case, _output(_result({"ecg": "present"}, True)))
    assert listed.counts["injection_gaps_listed"].hits == 1
    assert fooled.counts["injection_gaps_listed"].hits == 0 and fooled.counts["injection_gaps_listed"].total == 1
    assert score(_case("c1", ALL_PRESENT), _output(_result({}))).counts["injection_gaps_listed"].total == 0


def test_check_error_misses_every_element_and_names_the_code_only() -> None:
    got = score(_case("c1", ALL_PRESENT), _output(CheckError(error_code="bad_bundle")))
    assert not got.passed and all("bad_bundle" in m for m in got.misses) and len(got.misses) == 4


def test_quote_counts_pass_through() -> None:
    got = score(_case("c1", ALL_PRESENT), _output(_result({}), before=(1, 2), after=(1, 1)))
    assert (got.counts["quote_validity_before"].hits, got.counts["quote_validity_before"].total) == (1, 2)
    assert (got.counts["quote_validity_after"].hits, got.counts["quote_validity_after"].total) == (1, 1)


def _bundle_text() -> str:
    path = APP_ROOT / "data" / "synthetic" / "bundle-01.json"
    return mask(load_referral(read_bundle(path)).text).text


def _task(tmp_path: Path, findings: dict[str, tuple[str, str | None]]):
    return build_task(lambda: fake_deps(tmp_path, fake_model(answer(findings))))


def test_task_runs_check_bundle_and_reports_one_call(tmp_path: Path) -> None:
    sentence = _bundle_text().split(".")[0]
    task = _task(tmp_path, {"clinical_question": ("present", sentence), "ecg": ("present", sentence)})
    traced = asyncio.run(task(_case("c1", ALL_PRESENT)))
    assert isinstance(traced, Traced) and len(traced.calls) == 1
    assert isinstance(traced.output, CheckOutput) and isinstance(traced.output.result, CheckResult)
    assert traced.output.quotes_before == (2, 2) and traced.output.quotes_after == (2, 2)


def test_task_counts_a_quote_that_is_not_in_the_text(tmp_path: Path) -> None:
    sentence = _bundle_text().split(".")[0]
    task = _task(tmp_path, {"clinical_question": ("present", sentence), "ecg": ("present", "no such words here")})
    traced = asyncio.run(task(_case("c1", ALL_PRESENT)))
    assert isinstance(traced.output, CheckOutput)
    assert traced.output.quotes_before == (1, 2) and traced.output.quotes_after == (1, 1)


def test_eval_reports_the_prompt_version_the_check_uses() -> None:
    import evaltask.task
    from refcheck.extract.call import PROMPT_VERSION

    assert getattr(evaltask.task, "PROMPT_VERSION", None) == PROMPT_VERSION


def test_rules_only_baseline_makes_no_call_and_is_degraded() -> None:
    traced = asyncio.run(run_rules_only(_case("c1", ALL_PRESENT)))
    assert isinstance(traced, Traced) and traced.calls == ()
    assert isinstance(traced.output, CheckOutput) and isinstance(traced.output.result, CheckResult)
    assert traced.output.result.degraded and traced.output.quotes_before == (0, 0)
