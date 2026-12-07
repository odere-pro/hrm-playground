"""R-M8: the CLI prints one JSON result with element, status, evidence, source, versions and `degraded`."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from caseshared.gateway.config import load_config
from refcheck.cli import EXIT_ERROR, EXIT_OK, main
from refcheck.contracts import CheckResult, Finding
from refcheck.rules.assemble import assemble
from refcheck.rules.checklist import load_checklist
from refcheck.testkit import REPO_ROOT, answer, bundle_with, failing_model, fake_deps, fake_model, fixture_path
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M8")
RESULT_FIELDS = {"referral_id", "specialty", "complete", "degraded", "findings", "versions"}
FINDING_FIELDS = {"element", "status", "source", "evidence", "ehr_hint"}
BANNED_FIELDS = ("advice", "diagnosis", "urgency", "treatment", "recommend")
SOURCES = {"rule", "ehr", "ai"}


def _run(capsys: pytest.CaptureFixture[str], tmp_path: Path, path: Path | None = None) -> tuple[int, dict[str, Any]]:
    code = main(["check", str(path or fixture_path("sr-001"))], deps=fake_deps(tmp_path))
    return code, json.loads(capsys.readouterr().out)


def test_cli_prints_json_that_matches_the_schema(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    code, out = _run(capsys, tmp_path)
    result = CheckResult.model_validate(out)
    assert code == EXIT_OK
    assert set(out) == RESULT_FIELDS
    assert all(set(f) == FINDING_FIELDS for f in out["findings"])
    assert result.versions.rules == "cardiology-v1"


def test_unknown_field_in_the_output_is_refused(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    _, out = _run(capsys, tmp_path)
    with pytest.raises(ValidationError):
        CheckResult.model_validate({**out, "advice": "x"})


def test_each_source_is_rule_ehr_or_ai(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    _, out = _run(capsys, tmp_path)
    assert {f["source"] for f in out["findings"]} <= SOURCES
    with pytest.raises(ValidationError):
        CheckResult.model_validate({**out, "findings": [{**out["findings"][0], "source": "model"}]})


def test_schema_has_no_field_for_advice_diagnosis_urgency_or_treatment() -> None:
    names = set(CheckResult.model_json_schema()["properties"]) | set(
        CheckResult.model_json_schema()["$defs"]["Finding"]["properties"]
    )
    assert not [n for n in names if any(word in n.lower() for word in BANNED_FIELDS)]


def test_one_finding_per_checklist_element_in_checklist_order(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    _, out = _run(capsys, tmp_path)
    assert [f["element"] for f in out["findings"]] == list(load_checklist().names())


def test_result_with_a_gap_is_not_complete_and_exits_0(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    code, out = _run(capsys, tmp_path)
    assert code == EXIT_OK
    assert out["complete"] is False and out["degraded"] is False


def test_complete_result_exits_0(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def complete_assemble(referral: Any, checklist: Any, findings: Any, **kwargs: Any) -> CheckResult:
        present = [Finding(element=name, status="present", source="rule") for name in checklist.names()]
        return assemble(referral, checklist, present, **kwargs)

    monkeypatch.setattr("refcheck.wiring.assemble", complete_assemble)
    code, out = _run(capsys, tmp_path)
    assert code == EXIT_OK
    assert out["complete"] is True and out["degraded"] is False


def test_degraded_result_exits_0(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def degraded_assemble(*args: Any, **kwargs: Any) -> CheckResult:
        return assemble(*args, **kwargs).model_copy(update={"degraded": True})

    monkeypatch.setattr("refcheck.wiring.assemble", degraded_assemble)
    code, out = _run(capsys, tmp_path)
    assert code == EXIT_OK and out["degraded"] is True


def test_check_error_exits_non_zero(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    bad = bundle_with("sr-001", tmp_path, lambda b: b.update(resourceType="Other"))
    code, out = _run(capsys, tmp_path, bad)
    assert code == EXIT_ERROR != EXIT_OK
    assert out == {"error_code": "bad_bundle"}


def _check(tmp_path: Path, model: Any) -> CheckResult:
    result = check_bundle(fixture_path("sr-001"), fake_deps(tmp_path, model))
    assert isinstance(result, CheckResult)
    return result


def test_versions_name_the_prompt_and_the_models_yaml_route(tmp_path: Path) -> None:
    result = _check(tmp_path, fake_model(answer({})))
    route = load_config(REPO_ROOT / "models.yaml").role("extract").primary
    assert result.versions.prompt == "extract@v1"
    assert result.versions.model == route


def test_finding_from_the_model_answer_has_source_ai(tmp_path: Path) -> None:
    result = _check(tmp_path, fake_model(answer({"ecg": ("missing", None)})))
    assert {f.element for f in result.findings if f.source == "ai"} == {"ecg"}


def test_model_down_gives_no_ai_finding(tmp_path: Path) -> None:
    result = _check(tmp_path, failing_model())
    assert result.degraded
    assert [f for f in result.findings if f.source == "ai"] == []


def test_versions_model_is_null_in_the_design_when_no_model_call_runs() -> None:
    design = (REPO_ROOT / "referral-check" / "spec" / "3-design.md").read_text(encoding="utf-8")
    assert "versions.model is null when no model call runs" in design
