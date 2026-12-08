import asyncio
from pathlib import Path

import pytest
from pydantic import BaseModel

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import ConfigError, load_config
from caseshared.gateway.factory import build_model, model_settings

pytestmark = pytest.mark.req("SH-GATEWAY")
CFG = load_config(Path(__file__).resolve().parents[4] / "models.yaml")


def test_local_model_builds_without_network() -> None:
    assert build_model(CFG, "local/gemma4:e4b-mlx", {}).model_name == "gemma4:e4b-mlx"


def test_openrouter_needs_a_key_from_the_environment() -> None:
    with pytest.raises(ConfigError, match="missing API key") as raised:
        build_model(CFG, "openrouter/granite-4.2-8b", {})
    assert raised.value.fields == {"variable": "ROUTER_API_KEY"}
    assert build_model(CFG, "openrouter/granite-4.2-8b", {"ROUTER_API_KEY": "k"}).model_name


def test_openrouter_settings_always_carry_zdr_and_no_data_collection() -> None:
    s = model_settings(CFG, "openrouter/granite-4.2-8b")
    assert s["openrouter_provider"] == {"data_collection": "deny", "zdr": True}


def test_local_settings_turn_reasoning_off() -> None:
    assert model_settings(CFG, "local/gemma4:e4b-mlx")["openai_reasoning_effort"] == "none"


class Status(BaseModel):
    status: str


@pytest.mark.model
def test_real_local_model_answers_in_schema() -> None:
    """Opt-in (make test-model): needs Ollama with gemma4:e4b-mlx. Synthetic text only."""
    gw = Gateway(CFG)
    res = asyncio.run(
        gw.run(
            "extract",
            instructions="Say status 'missing' or 'present' for ECG.",
            user_text="Chest pain. No ECG mentioned.",
            output_type=Status,
        )
    )
    assert not res.degraded, res.error_code
    assert res.latency_ms < 8000
