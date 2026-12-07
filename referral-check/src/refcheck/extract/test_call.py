"""R-M4: planted PII is masked before the model; the gateway refuses the rest; the request is fenced and closed."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest
from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from caseshared.gateway.client import PiiRefusedError
from refcheck.contracts import CheckResult
from refcheck.extract.call import FENCE_TAG, PII_REFUSED, ROLE
from refcheck.extract.schema import ExtractResult
from refcheck.testkit import (
    answer,
    capturing_model,
    fake_deps,
    fixture_path,
    gateway,
    load_bundle,
    planted_pii,
)
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M4")
NO_ELEMENTS = answer({})
MIN_PLANTED = 4


def _prompts(tmp_path: Path, bundle: str = "sr-002") -> list[str]:
    model, seen = capturing_model(NO_ELEMENTS)
    result = check_bundle(fixture_path(bundle), fake_deps(tmp_path, model))
    assert isinstance(result, CheckResult)
    return seen.prompts


def test_planted_pii_never_reaches_the_model(tmp_path: Path) -> None:
    prompts = _prompts(tmp_path)
    planted = planted_pii("sr-002")
    assert prompts
    assert len(planted) >= MIN_PLANTED
    leaked = [p for p in planted if any(p in prompt for prompt in prompts)]
    assert len(leaked) == 0


def test_each_masked_kind_reaches_the_model_once_as_a_token(tmp_path: Path) -> None:
    sent = "\n".join(_prompts(tmp_path))
    for token in ("[NAME-1]", "[PNR-1]", "[PHONE-1]", "[ADDRESS-1]"):
        assert sent.count(token) >= 1


def test_referral_sits_inside_the_untrusted_text_fence(tmp_path: Path) -> None:
    (sent,) = _prompts(tmp_path)
    assert sent.startswith(f"<{FENCE_TAG}>")
    assert sent.rstrip().endswith(f"</{FENCE_TAG}>")


def test_gateway_refuses_unmasked_referral_text() -> None:
    model, seen = capturing_model(NO_ELEMENTS)
    text = load_bundle("sr-002")["entry"][0]["resource"]["note"][0]["text"]
    with pytest.raises(PiiRefusedError):
        asyncio.run(gateway(model).run(ROLE, instructions="x", user_text=text, output_type=ExtractResult))
    assert seen.prompts == []


def test_request_has_no_tools_and_asks_for_the_closed_schema(tmp_path: Path) -> None:
    infos: list[object] = []

    def spy(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        infos.append(info)
        return ModelResponse(parts=[TextPart(json.dumps(NO_ELEMENTS))])

    check_bundle(fixture_path("sr-001"), fake_deps(tmp_path, FunctionModel(spy)))
    (info,) = infos
    assert [*info.function_tools, *info.output_tools] == []  # type: ignore[attr-defined]
    schema = ExtractResult.model_json_schema()
    assert schema["additionalProperties"] is False
    assert info.model_request_parameters.output_object.json_schema["additionalProperties"] is False  # type: ignore[attr-defined]


def test_model_answer_with_an_extra_field_is_refused(tmp_path: Path) -> None:
    bad = {**NO_ELEMENTS, "complete": True}
    model, _ = capturing_model(bad)
    result = check_bundle(fixture_path("sr-001"), fake_deps(tmp_path, model))
    assert isinstance(result, CheckResult)
    assert result.degraded
    assert [f for f in result.findings if f.source == "ai"] == []


@pytest.mark.req("R-M8")
def test_pii_refusal_gives_rules_only_and_one_audit_line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    model, seen = capturing_model(NO_ELEMENTS)
    deps = fake_deps(tmp_path, model)
    monkeypatch.setattr("refcheck.extract.call.mask", lambda text: type("Masked", (), {"text": text})())
    result = check_bundle(fixture_path("sr-002"), deps)
    assert isinstance(result, CheckResult)
    assert result.degraded is True and result.versions.model is None
    assert [f for f in result.findings if f.source == "ai"] == []
    assert seen.prompts == []
    lines = deps.audit_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    line = json.loads(lines[0])
    assert line["result"] == PII_REFUSED and line["degraded"] is True and line["model"] == ""
