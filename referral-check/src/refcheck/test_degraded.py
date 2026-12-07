"""R-M9: a model that is down or slower than 10 s gives a rules-only result marked `degraded`; no block."""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Any

import pytest
from pydantic_ai.models.function import FunctionModel

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from refcheck import wiring
from refcheck.cli import EXIT_OK, main
from refcheck.contracts import CheckResult
from refcheck.testkit import REPO_ROOT, answer, failing_model, fake_deps, fake_model, fixture_path, hanging_model
from refcheck.wiring import MODEL_TIMEOUT_S, check_bundle, default_deps

pytestmark = pytest.mark.req("R-M9")
FAST_TIMEOUT_S = 0.05
TEXT_ONLY = ("clinical_question", "ecg")


@pytest.fixture(params=[hanging_model, failing_model], ids=["timeout", "down"])
def broken_model(request: pytest.FixtureRequest) -> FunctionModel:
    model: FunctionModel = request.param()
    return model


def test_model_failure_gives_a_degraded_rules_only_result(tmp_path: Path, broken_model: FunctionModel) -> None:
    result = check_bundle(fixture_path("sr-001"), fake_deps(tmp_path, broken_model, timeout_s=FAST_TIMEOUT_S))
    assert isinstance(result, CheckResult)
    assert result.degraded is True and result.complete is False
    by_name = {f.element: f for f in result.findings}
    assert by_name["recent_labs"].status == "outdated" and by_name["recent_labs"].source == "rule"
    assert by_name["current_medication"].source == "ehr"
    assert {f.source for f in result.findings} <= {"rule", "ehr"}


def test_each_text_only_element_is_unclear_from_the_rule(tmp_path: Path, broken_model: FunctionModel) -> None:
    result = check_bundle(fixture_path("sr-001"), fake_deps(tmp_path, broken_model, timeout_s=FAST_TIMEOUT_S))
    assert isinstance(result, CheckResult)
    by_name = {f.element: f for f in result.findings}
    assert [(by_name[e].status, by_name[e].source, by_name[e].evidence) for e in TEXT_ONLY] == [
        ("unclear", "rule", None)
    ] * len(TEXT_ONLY)


def test_a_degraded_check_writes_exactly_one_audit_line(tmp_path: Path, broken_model: FunctionModel) -> None:
    deps = fake_deps(tmp_path, broken_model, timeout_s=FAST_TIMEOUT_S)
    check_bundle(fixture_path("sr-001"), deps)
    lines = deps.audit_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["degraded"] is True


def test_production_timeout_is_ten_seconds_and_overrides_the_models_yaml_default() -> None:
    yaml_default = load_config(REPO_ROOT / "models.yaml").defaults.timeout_s
    assert MODEL_TIMEOUT_S == 10.0
    assert yaml_default != MODEL_TIMEOUT_S
    assert default_deps().gateway.timeout_s == MODEL_TIMEOUT_S


def test_cli_entry_uses_the_wiring_model_timeout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    built: list[Gateway] = []
    real_default_deps = wiring.default_deps

    def gateway_with_fake_model(*args: Any, **kwargs: Any) -> Gateway:
        gateway = Gateway(*args, model_override=fake_model(answer({})), **kwargs)
        built.append(gateway)
        return gateway

    monkeypatch.setattr(wiring, "Gateway", gateway_with_fake_model)
    monkeypatch.setattr(
        wiring, "default_deps", lambda: dataclasses.replace(real_default_deps(), audit_path=tmp_path / "a.jsonl")
    )
    code = main(["check", str(fixture_path("sr-001"))], None)
    assert code == EXIT_OK
    assert [g.timeout_s for g in built] == [MODEL_TIMEOUT_S]
