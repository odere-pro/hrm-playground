"""Each OpenRouter model sends one request, with zero data retention, through a fake network layer. No real call."""

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx2
import pytest
from openai import AsyncOpenAI
from pydantic import BaseModel
from pydantic_ai.output import NativeOutput
from pydantic_ai.providers.openrouter import OpenRouterProvider

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from caseshared.gateway.factory import build_model

pytestmark = pytest.mark.req("SH-GATEWAY")
CFG = load_config(Path(__file__).resolve().parents[4] / "models.yaml")
ROUTER_MODELS = sorted(ref for ref, entry in CFG.models.items() if CFG.routes[entry.route].kind == "openrouter")
KEY = {"ROUTER_API_KEY": "test-only-key"}
ALWAYS_REASONS = {"openrouter/gpt-6.2-sol"}


class Out(BaseModel):
    status: str


def _completion(model_id: str) -> dict[str, Any]:
    message = {"role": "assistant", "content": json.dumps({"status": "missing"})}
    return {
        "id": "c1",
        "object": "chat.completion",
        "created": 0,
        "model": model_id,
        "provider": "fake",
        "choices": [{"index": 0, "message": message, "finish_reason": "stop", "native_finish_reason": "stop"}],
        "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
    }


def _fake_network(monkeypatch: pytest.MonkeyPatch, bodies: list[dict[str, Any]]) -> None:
    def answer(request: httpx2.Request) -> httpx2.Response:
        body = json.loads(request.content)
        bodies.append(body)
        return httpx2.Response(200, json=_completion(body["model"]))

    def provider(api_key: str) -> OpenRouterProvider:
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
            http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(answer)),
        )
        return OpenRouterProvider(openai_client=client)

    monkeypatch.setattr("caseshared.gateway.factory.OpenRouterProvider", provider)


@pytest.mark.parametrize("ref", ROUTER_MODELS)
def test_each_openrouter_model_sends_one_request_with_zero_retention(ref: str, monkeypatch: pytest.MonkeyPatch) -> None:
    bodies: list[dict[str, Any]] = []
    _fake_network(monkeypatch, bodies)
    gw = Gateway(CFG, model_ref=ref, env=KEY)
    res = asyncio.run(gw.run("extract", instructions="x", user_text="Chest pain.", output_type=Out))
    assert not res.degraded, res.error_code
    assert res.output == Out(status="missing") and res.model == ref
    assert len(bodies) == 1
    assert bodies[0]["model"] == CFG.models[ref].id
    assert bodies[0]["provider"] == {"data_collection": "deny", "zdr": True, **CFG.models[ref].provider}
    assert bodies[0].get("temperature") == (None if ref in ALWAYS_REASONS else 0)
    assert "tools" not in bodies[0]
    assert bodies[0].get("reasoning") == CFG.models[ref].settings.get("openrouter_reasoning")
    native = build_model(CFG, ref, KEY).profile.get("supports_json_schema_output")
    if native:
        assert bodies[0]["response_format"]["type"] == "json_schema"
    else:
        assert "response_format" not in bodies[0]
        assert "status" in json.dumps(bodies[0]["messages"])


def test_the_local_primary_keeps_native_output() -> None:
    gw = Gateway(CFG)
    primary = CFG.role("extract").primary
    assert isinstance(gw._output(gw._model("extract"), Out), NativeOutput)
    assert gw.model_ref("extract") == primary


def test_a_pinned_model_sends_its_provider_and_no_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    pin = {"order": ["google-vertex"], "allow_fallbacks": False}
    entry = CFG.models["openrouter/gemma-4-26b-a4b"].model_copy(update={"provider": pin})
    cfg = CFG.model_copy(update={"models": {**CFG.models, "openrouter/pinned": entry}})
    bodies: list[dict[str, Any]] = []
    _fake_network(monkeypatch, bodies)
    gw = Gateway(cfg, model_ref="openrouter/pinned", env=KEY)
    res = asyncio.run(gw.run("extract", instructions="x", user_text="Chest pain.", output_type=Out))
    assert not res.degraded, res.error_code
    assert bodies[0]["provider"] == {"data_collection": "deny", "zdr": True, **pin}


def test_qwen_27b_asks_for_low_reasoning() -> None:
    assert CFG.models["openrouter/qwen3.5-27b"].settings == {"openrouter_reasoning": {"effort": "low"}}
