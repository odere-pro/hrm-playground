"""Test kit: fake models, a gateway on the repo `models.yaml`, a fixed clock and a synthetic stream builder.

Only tests import this module. No network, no sleep, no randomness.
"""

from __future__ import annotations

import asyncio
import json
import shutil
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel
from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from radar.contracts import Signature, Ticket
from radar.wiring import Deps, read_stream

APP_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = APP_ROOT.parent
FIXTURES = APP_ROOT / "tests" / "fixtures"
START = datetime(2026, 11, 30, 7, 0)
DEFAULT_TIMEOUT_S = 2.0
OTHER = Signature(object="other", action="other", symptom="other")
STREAM_FILE = "stream.jsonl"
SIDE_FILES = ("releases.jsonl", "owners.yaml")
PLANTED_FILE = "planted.yaml"
AUDIT_FILE = "audit.jsonl"


def _payload(output: BaseModel | dict[str, Any]) -> str:
    return output.model_dump_json() if isinstance(output, BaseModel) else json.dumps(output)


def fake_model(output: BaseModel | dict[str, Any]) -> FunctionModel:
    """A model that always answers with ``output`` as JSON."""
    payload = _payload(output)

    def reply(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[TextPart(payload)])

    return FunctionModel(reply)


def raw_model(text: str) -> FunctionModel:
    """A model that answers with ``text`` as it is, for bad JSON and schema breaks."""

    def reply(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[TextPart(text)])

    return FunctionModel(reply)


def failing_model(error: Exception | None = None) -> FunctionModel:
    """A model that raises on every call, like a model that is down."""
    failure = error if error is not None else ConnectionError("model down")

    def reply(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        raise failure

    return FunctionModel(reply)


def hanging_model() -> FunctionModel:
    """A model that never answers. The gateway timeout ends the call; no sleep is used."""

    async def reply(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        await asyncio.Event().wait()
        raise AssertionError("unreachable")

    return FunctionModel(reply)


def _user_prompts(messages: list[ModelMessage]) -> str:
    return " ".join(
        str(part.content) for m in messages for part in m.parts if getattr(part, "part_kind", "") == "user-prompt"
    )


def routing_model(
    routes: Mapping[str, BaseModel | dict[str, Any]], default: BaseModel | dict[str, Any]
) -> FunctionModel:
    """A model whose answer depends on the ticket: the first route key found in the lower-cased user prompt wins."""
    table = [(key.lower(), _payload(out)) for key, out in routes.items()]
    fallback = _payload(default)

    def reply(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        prompt = _user_prompts(messages).lower()
        return ModelResponse(parts=[TextPart(next((p for key, p in table if key in prompt), fallback))])

    return FunctionModel(reply)


@dataclass
class Capture:
    """What a capturing model received: the text of every user prompt part."""

    prompts: list[str]


def capturing_model(output: BaseModel | dict[str, Any]) -> tuple[FunctionModel, Capture]:
    """A model that answers with ``output`` and keeps each user prompt it received."""
    payload = _payload(output)
    seen = Capture(prompts=[])

    def reply(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        seen.prompts.extend(
            str(part.content) for m in messages for part in m.parts if getattr(part, "part_kind", "") == "user-prompt"
        )
        return ModelResponse(parts=[TextPart(payload)])

    return FunctionModel(reply), seen


def gateway(model: FunctionModel, timeout_s: float = DEFAULT_TIMEOUT_S) -> Gateway:
    """A gateway on the repo `models.yaml` that sends every call to ``model``."""
    return Gateway(load_config(REPO_ROOT / "models.yaml"), model_override=model, timeout_s=timeout_s)


@dataclass(frozen=True)
class FixedClock:
    """A clock that always reads the same time."""

    at: datetime = START

    def now(self) -> datetime:
        return self.at


def build_stream(
    minutes: Sequence[int],
    *,
    text: str,
    customers: Sequence[str] = ("C-01",),
    product_area: str = "lab",
    start: datetime = START,
    id_prefix: str = "S",
) -> tuple[Ticket, ...]:
    """One synthetic ticket per entry in `minutes`, at `start` plus that many minutes. Customers rotate."""
    if not customers:
        raise ValueError("customers must not be empty")
    return tuple(
        Ticket(
            id=f"{id_prefix}-{n:03d}",
            created_at=start + timedelta(minutes=m),
            customer=customers[n % len(customers)],
            product_area=product_area,
            text=text,
        )
        for n, m in enumerate(minutes)
    )


def write_stream(folder: Path, tickets: Sequence[Ticket]) -> Path:
    """Write ``tickets`` as `stream.jsonl` in ``folder``, beside copies of the fixture releases and owners."""
    folder.mkdir(parents=True, exist_ok=True)
    for name in SIDE_FILES:
        shutil.copyfile(FIXTURES / name, folder / name)
    path = folder / STREAM_FILE
    path.write_text("".join(t.model_dump_json() + "\n" for t in tickets), encoding="utf-8")
    return path


def replay_deps(tmp_path: Path, model: FunctionModel | None = None, timeout_s: float = DEFAULT_TIMEOUT_S) -> Deps:
    """Deps for an outcome test through `replay`: a fake gateway, a fixed clock, the file reader, audit in tmp."""
    return Deps(
        gateway=gateway(model if model is not None else fake_model(OTHER), timeout_s=timeout_s),
        clock=FixedClock(),
        read_stream=read_stream,
        audit_path=tmp_path / AUDIT_FILE,
    )


def write_pii_fixture(path: Path, values: Mapping[str, str]) -> None:
    """Write planted PII values (kind -> value) as YAML at ``path``. Never prints or returns the values."""
    if not values or not all(isinstance(v, str) and v for v in values.values()):
        raise ValueError("planted values must be non-empty strings")
    path.parent.mkdir(parents=True, exist_ok=True)
    header = "# Synthetic PII planted on purpose. Tests read the values here and never hold them.\n"
    path.write_text(header + yaml.safe_dump(dict(values), allow_unicode=True, sort_keys=True), encoding="utf-8")


def planted_pii(folder: Path) -> dict[str, str]:
    """The planted values (kind -> value) in ``folder``/`planted.yaml`."""
    data = yaml.safe_load((folder / PLANTED_FILE).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(isinstance(v, str) and v for v in data.values()):
        raise ValueError(f"{folder.name}/{PLANTED_FILE} must map kinds to non-empty strings")
    return {str(k): v for k, v in data.items()}
