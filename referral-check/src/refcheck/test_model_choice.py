"""CASE_MODEL picks the model; the output and the audit line name the model that ran. No real model runs."""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Any

import pytest
from pydantic_ai.models.function import FunctionModel

from caseshared.gateway.client import Gateway
from refcheck import wiring
from refcheck.cli import EXIT_OK, EXIT_USAGE, main
from refcheck.contracts import CheckResult
from refcheck.testkit import answer, failing_model, fake_model, fixture_path

pytestmark = [pytest.mark.req("R-M8"), pytest.mark.req("R-M10")]
PRIMARY = "local/gemma4:e4b-mlx"
ROUTER = "openrouter/mistral-small-2603"


def _run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, model: FunctionModel | None = None
) -> tuple[int, dict[str, Any] | None]:
    real_default_deps = wiring.default_deps
    stub = model or fake_model(answer({}))

    def gateway_with_fake_model(*args: Any, **kwargs: Any) -> Gateway:
        return Gateway(*args, model_override=stub, **kwargs)

    monkeypatch.setattr(wiring, "Gateway", gateway_with_fake_model)
    monkeypatch.setattr(
        wiring, "default_deps", lambda: dataclasses.replace(real_default_deps(), audit_path=tmp_path / "a.jsonl")
    )
    code = main(["check", str(fixture_path("sr-001"))], None)
    audit = tmp_path / "a.jsonl"
    line = json.loads(audit.read_text(encoding="utf-8")) if audit.exists() else None
    return code, line


def _result(capsys: pytest.CaptureFixture[str]) -> tuple[CheckResult, str]:
    out = capsys.readouterr()
    return CheckResult.model_validate(json.loads(out.out)), out.err


def test_no_model_runs_the_local_primary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv(wiring.MODEL_ENV, raising=False)
    code, line = _run(tmp_path, monkeypatch)
    result, err = _result(capsys)
    assert code == EXIT_OK and result.versions.model == PRIMARY and not result.degraded
    assert line is not None and (line["model"], line["route"]) == (PRIMARY, "local")
    assert err == ""


def test_an_openrouter_model_with_its_key_runs_and_is_named(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(wiring.MODEL_ENV, ROUTER)
    monkeypatch.setenv("ROUTER_API_KEY", "test-only-key")
    code, line = _run(tmp_path, monkeypatch)
    result, err = _result(capsys)
    assert code == EXIT_OK and result.versions.model == ROUTER
    assert line is not None and (line["model"], line["route"]) == (ROUTER, "openrouter")
    assert err == ""


def test_an_openrouter_model_without_its_key_runs_the_primary_and_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(wiring.MODEL_ENV, ROUTER)
    monkeypatch.delenv("ROUTER_API_KEY", raising=False)
    code, line = _run(tmp_path, monkeypatch)
    result, err = _result(capsys)
    assert code == EXIT_OK and result.versions.model == PRIMARY
    assert line is not None and line["model"] == PRIMARY
    assert err.strip() == f"model: ROUTER_API_KEY not set; using {PRIMARY}"


def test_an_unknown_model_stops_the_check(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(wiring.MODEL_ENV, "openrouter/nope")
    code, line = _run(tmp_path, monkeypatch)
    out = capsys.readouterr()
    assert code == EXIT_USAGE == 2
    assert out.out == "" and out.err.strip() == "model: unknown model (model=openrouter/nope)"
    assert line is None


@pytest.mark.req("R-M9")
def test_a_failed_openrouter_call_is_rules_only_and_does_not_fall_back(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(wiring.MODEL_ENV, ROUTER)
    monkeypatch.setenv("ROUTER_API_KEY", "test-only-key")
    code, line = _run(tmp_path, monkeypatch, failing_model())
    result, _err = _result(capsys)
    assert code == EXIT_OK and result.degraded and result.versions.model == ROUTER
    assert line is not None and line["model"] == ROUTER and line["degraded"] is True


def test_a_chain_runs_openrouter_first_and_the_local_model_last(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    built: list[dict[str, Any]] = []
    monkeypatch.delenv(wiring.MODEL_ENV, raising=False)
    monkeypatch.setenv(wiring.CHAIN_ENV, "1")
    monkeypatch.setenv("ROUTER_API_KEY", "test-only-key")

    def gateway_with_fake_model(*args: Any, **kwargs: Any) -> Gateway:
        built.append(kwargs)
        return Gateway(*args, model_override=fake_model(answer({})), **kwargs)

    monkeypatch.setattr(wiring, "Gateway", gateway_with_fake_model)
    assert main(["check", str(fixture_path("sr-001"))], None) == EXIT_OK
    result, _ = _result(capsys)
    assert result.versions.model == "openrouter/deepseek-v4-flash"
    assert built[0]["fallback"] == ("openrouter/gemma-4-26b-a4b-parasail", PRIMARY)
    assert built[0]["switch_after_s"] == (4.0, 3.0)


@pytest.mark.parametrize(
    ("chain", "model", "message"), [("9", "", "unknown chain (chain=9)"), ("1", ROUTER, "not both")]
)
def test_a_wrong_chain_stops_with_a_usage_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], chain: str, model: str, message: str
) -> None:
    monkeypatch.setenv(wiring.CHAIN_ENV, chain)
    monkeypatch.setenv(wiring.MODEL_ENV, model)
    assert main(["check", str(fixture_path("sr-001"))], None) == EXIT_USAGE
    assert message in capsys.readouterr().err


WARM_CASES = [
    ({}, "gemma4:e4b-mlx"),
    ({wiring.CHAIN_ENV: "1"}, "gemma4:e4b-mlx"),
    ({wiring.CHAIN_ENV: "1", "ROUTER_API_KEY": "k"}, "gemma4:e4b-mlx"),
    ({wiring.MODEL_ENV: ROUTER, "ROUTER_API_KEY": "k"}, ""),
]


@pytest.mark.parametrize(("env", "warm"), WARM_CASES)
def test_make_run_warms_the_local_model_that_will_answer(env: dict[str, str], warm: str) -> None:
    assert wiring.local_model_id(env) == warm
