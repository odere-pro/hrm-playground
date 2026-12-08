"""CHAIN runs OpenRouter models in turn, with the local model as the last resort: selection, keys and switching."""

import asyncio
import json
from pathlib import Path
from typing import Any

import httpx2
import pytest
from openai import AsyncOpenAI
from pydantic import BaseModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.providers.openrouter import OpenRouterProvider

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from caseshared.gateway.select import SelectionError, select_chain

pytestmark = pytest.mark.req("SH-GATEWAY")
CFG = load_config(Path(__file__).resolve().parents[4] / "models.yaml")
KEY = {"ROUTER_API_KEY": "test-only-key"}
LOCAL = "local/gemma4:e4b-mlx"
CHAIN_1 = ("openrouter/deepseek-v4-flash", "openrouter/gemma-4-26b-a4b-parasail", LOCAL)
CHAIN_2 = ("openrouter/gemma-4-26b-a4b-parasail", "openrouter/mistral-small-3.2-24b", LOCAL)
ROUTER_HOST = "openrouter.ai"


class Out(BaseModel):
    status: str


@pytest.mark.parametrize(("name", "chain"), [("1", CHAIN_1), ("2", CHAIN_2)])
def test_a_chain_runs_openrouter_first_and_the_local_model_last(name: str, chain: tuple[str, ...]) -> None:
    choice = select_chain(CFG, "extract", name, KEY)
    assert (choice.ref, choice.fallback, choice.fell_back) == (chain[0], chain[1:], False)
    assert (choice.name, choice.route) == (f"chain-{name}", "openrouter+local")
    assert len(choice.switch_after_s) == 2 and sum(choice.switch_after_s) < 10


def test_an_unknown_chain_is_refused() -> None:
    with pytest.raises(SelectionError, match="unknown chain") as raised:
        select_chain(CFG, "extract", "9", KEY)
    assert raised.value.fields == {"chain": "9"}


def test_a_chain_without_the_router_key_runs_the_local_model_alone() -> None:
    choice = select_chain(CFG, "extract", "1", {})
    assert (choice.ref, choice.fallback, choice.switch_after_s, choice.fell_back) == (LOCAL, (), (), True)
    assert choice.notice() == f"model: ROUTER_API_KEY not set; using {LOCAL}"


def _completion(model_id: str) -> dict[str, Any]:
    message = {"role": "assistant", "content": json.dumps({"status": "ok"})}
    return {
        "id": "c1",
        "object": "chat.completion",
        "created": 0,
        "model": model_id,
        "provider": "fake",
        "choices": [{"index": 0, "message": message, "finish_reason": "stop", "native_finish_reason": "stop"}],
        "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5},
    }


def _fake(monkeypatch: pytest.MonkeyPatch, sent: list[str], down: set[str], error: type[Exception]) -> None:
    def answer(request: httpx2.Request) -> httpx2.Response:
        body = json.loads(request.content)
        sent.append(body["model"])
        if body["model"] in down:
            raise error("model down")
        return httpx2.Response(200, json=_completion(body["model"]))

    def client(base_url: str, api_key: str) -> AsyncOpenAI:
        transport = httpx2.MockTransport(answer)
        return AsyncOpenAI(api_key=api_key, base_url=base_url, http_client=httpx2.AsyncClient(transport=transport))

    def local(base_url: str | None = None, openai_client: AsyncOpenAI | None = None) -> OllamaProvider:
        return OllamaProvider(openai_client=openai_client or client(str(base_url), "local"))

    def router(api_key: str | None = None, openai_client: AsyncOpenAI | None = None) -> OpenRouterProvider:
        return OpenRouterProvider(openai_client=openai_client or client(f"https://{ROUTER_HOST}/api/v1", str(api_key)))

    monkeypatch.setattr("caseshared.gateway.factory.OllamaProvider", local)
    monkeypatch.setattr("caseshared.gateway.factory.OpenRouterProvider", router)


def _gateway(name: str) -> Gateway:
    choice = select_chain(CFG, "extract", name, KEY)
    return Gateway(CFG, model_ref=choice.ref, fallback=choice.fallback, switch_after_s=choice.switch_after_s, env=KEY)


def _run(name: str) -> Any:
    return asyncio.run(_gateway(name).run("extract", instructions="x", user_text="Chest pain.", output_type=Out))


def test_the_first_openrouter_model_answers_when_it_is_up(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[str] = []
    _fake(monkeypatch, sent, set(), httpx2.ConnectError)
    res = _run("1")
    assert not res.degraded and res.model == CHAIN_1[0]
    assert sent == ["deepseek/deepseek-v4-flash"]


@pytest.mark.parametrize("error", [httpx2.ConnectError, httpx2.ReadTimeout])
def test_the_second_openrouter_model_answers_when_the_first_fails(
    monkeypatch: pytest.MonkeyPatch, error: type[Exception]
) -> None:
    sent: list[str] = []
    _fake(monkeypatch, sent, {"deepseek/deepseek-v4-flash"}, error)
    res = _run("1")
    assert not res.degraded, res.error_code
    assert res.model == CHAIN_1[1]


def test_the_local_model_answers_when_every_openrouter_model_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[str] = []
    _fake(
        monkeypatch, sent, {"google/gemma-4-26b-a4b-it", "mistralai/mistral-small-3.2-24b-instruct"}, httpx2.ReadTimeout
    )
    res = _run("2")
    assert not res.degraded, res.error_code
    assert res.model == LOCAL
    assert sent[-1] == "gemma4:e4b-mlx"


def test_every_step_but_the_last_has_its_switch_time_and_no_retries() -> None:
    gw = _gateway("1")
    first, second, last = gw._model("extract").models
    assert [(m.settings or {}).get("timeout") for m in (first, second, last)] == [*gw.switch_after_s, None]
    assert (first.client.max_retries, second.client.max_retries) == (0, 0)
    assert last.client.max_retries > 0


def test_a_model_alone_keeps_its_client_retries() -> None:
    model = Gateway(CFG, model_ref=LOCAL, env=KEY)._model("extract")
    assert model.client.max_retries > 0
