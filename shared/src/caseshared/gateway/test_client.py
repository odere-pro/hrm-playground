"""Gateway client: PII refusal, output, fallback, content-free traces. pii-scan: synthetic"""

import asyncio
import json
from pathlib import Path

import pytest
from pydantic import BaseModel
from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from caseshared.gateway.client import Gateway, PiiRefusedError
from caseshared.gateway.config import load_config
from caseshared.gateway.tracing import JsonlSpanExporter, tracing

pytestmark = pytest.mark.req("SH-GATEWAY")
ROOT = Path(__file__).resolve().parents[4]


class Out(BaseModel):
    status: str


def _reply(payload: dict[str, str]) -> FunctionModel:
    def fn(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[TextPart(json.dumps(payload))])

    return FunctionModel(fn)


def _broken() -> FunctionModel:
    def fn(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        raise ConnectionError("down")

    return FunctionModel(fn)


def _slow() -> FunctionModel:
    async def fn(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        await asyncio.Event().wait()
        return ModelResponse(parts=[TextPart('{"status": "late"}')])

    return FunctionModel(fn)


def _gateway(model: FunctionModel, timeout_s: float = 2.0) -> Gateway:
    return Gateway(load_config(ROOT / "models.yaml"), model_override=model, timeout_s=timeout_s)


def test_structured_output_comes_back() -> None:
    res = asyncio.run(
        _gateway(_reply({"status": "missing"})).run(
            "extract", instructions="x", user_text="Chest pain.", output_type=Out
        )
    )
    assert res.output == Out(status="missing")
    assert not res.degraded and res.model and res.latency_ms >= 0


def test_unmasked_pii_is_refused_before_any_call() -> None:
    with pytest.raises(PiiRefusedError, match="unmasked PII kinds") as raised:
        asyncio.run(
            _gateway(_reply({"status": "x"})).run("extract", instructions="x", user_text="mail a@b.se", output_type=Out)
        )
    assert raised.value.fields == {"kinds": ["email"]}


def test_model_error_gives_degraded_result() -> None:
    res = asyncio.run(_gateway(_broken()).run("extract", instructions="x", user_text="Chest pain.", output_type=Out))
    assert res.degraded and res.output is None and res.error_code


def test_timeout_gives_degraded_result() -> None:
    res = asyncio.run(
        _gateway(_slow(), timeout_s=0.05).run("extract", instructions="x", user_text="Chest pain.", output_type=Out)
    )
    assert res.degraded and res.error_code == "timeout"


def test_traces_hold_no_prompt_text(tmp_path: Path) -> None:
    out = tmp_path / "spans.jsonl"
    with tracing(JsonlSpanExporter(out)) as settings:
        gw = Gateway(load_config(ROOT / "models.yaml"), model_override=_reply({"status": "ok"}), instrument=settings)
        asyncio.run(
            gw.run("extract", instructions="secret rules", user_text="Chest pain on exertion.", output_type=Out)
        )
    text = out.read_text()
    assert text, "spans were written"
    assert "exertion" not in text and "secret rules" not in text
