"""Model selection: the rule table of MODEL and ROUTER_API_KEY, and a gateway that builds only the chosen model."""

import asyncio
import json
from pathlib import Path

import pytest
from pydantic import BaseModel
from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart
from pydantic_ai.models.fallback import FallbackModel
from pydantic_ai.models.function import AgentInfo, FunctionModel

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from caseshared.gateway.select import Selection, SelectionError, results_slug, select_model

pytestmark = pytest.mark.req("SH-GATEWAY")
CFG = load_config(Path(__file__).resolve().parents[4] / "models.yaml")
PRIMARY = "local/gemma4:e4b-mlx"
ROUTER = "openrouter/mistral-small-2603"
KEY = {"ROUTER_API_KEY": "test-only-key"}


class Out(BaseModel):
    status: str


def _broken() -> FunctionModel:
    def fn(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        raise ConnectionError("down")

    return FunctionModel(fn)


def _reply() -> FunctionModel:
    def fn(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[TextPart(json.dumps({"status": "ok"}))])

    return FunctionModel(fn)


@pytest.mark.parametrize("requested", [None, ""])
def test_no_model_selects_the_primary_with_or_without_a_key(requested: str | None) -> None:
    for env in ({}, KEY):
        assert select_model(CFG, "extract", requested, env) == Selection(PRIMARY, "local", False, "", True)


def test_an_openrouter_model_with_its_key_is_selected() -> None:
    assert select_model(CFG, "extract", ROUTER, KEY) == Selection(ROUTER, "openrouter", False, "", False)


def test_an_openrouter_model_without_its_key_falls_back_to_the_primary() -> None:
    choice = select_model(CFG, "extract", ROUTER, {})
    assert (choice.ref, choice.route, choice.fell_back, choice.default) == (PRIMARY, "local", True, True)
    assert choice.reason == "ROUTER_API_KEY not set"
    assert choice.notice() == f"model: ROUTER_API_KEY not set; using {PRIMARY}"


def test_an_unknown_model_is_refused() -> None:
    with pytest.raises(SelectionError, match="unknown model") as raised:
        select_model(CFG, "extract", "openrouter/nope", KEY)
    assert raised.value.fields == {"model": "openrouter/nope"}


def test_the_primary_named_on_purpose_is_the_default() -> None:
    assert select_model(CFG, "extract", PRIMARY, {}).default


def test_slug_names_a_results_file_for_each_model() -> None:
    assert results_slug(ROUTER) == "openrouter-mistral-small-2603"
    assert results_slug("local/qwen3.5:4b") == "local-qwen3.5-4b"


def test_gateway_without_a_selection_names_the_primary() -> None:
    assert Gateway(CFG).model_ref("extract") == PRIMARY
    assert Gateway(CFG, model_override=_reply()).model_ref("extract") == PRIMARY


def test_gateway_names_the_selected_model() -> None:
    assert Gateway(CFG, model_ref=ROUTER, env=KEY).model_ref("extract") == ROUTER


def test_a_selected_model_other_than_the_primary_gets_no_fallback_models() -> None:
    model = Gateway(CFG, model_ref=ROUTER, env=KEY)._model("extract")
    assert not isinstance(model, FallbackModel)
    settings = model.settings or {}
    assert settings["openrouter_provider"] == {"data_collection": "deny", "zdr": True, **CFG.models[ROUTER].provider}
    assert "openai_reasoning_effort" not in settings


def test_the_primary_keeps_its_own_settings() -> None:
    settings = Gateway(CFG)._model("extract").settings or {}
    assert settings["openai_reasoning_effort"] == "none" and settings["temperature"] == 0


def test_a_missing_key_gives_a_degraded_result_not_an_error() -> None:
    gw = Gateway(CFG, model_ref=ROUTER, env={})
    res = asyncio.run(gw.run("extract", instructions="x", user_text="Chest pain.", output_type=Out))
    assert res.degraded and res.output is None
    assert res.error_code == "ConfigError" and res.model == ROUTER


def test_a_failed_selected_model_is_degraded_and_does_not_fall_back() -> None:
    gw = Gateway(CFG, model_override=_broken(), model_ref=ROUTER, env=KEY)
    res = asyncio.run(gw.run("extract", instructions="x", user_text="Chest pain.", output_type=Out))
    assert res.degraded and res.model == ROUTER
