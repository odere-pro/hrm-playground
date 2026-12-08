"""Test kit: fake models, a fixed clock, a gateway on the repo `models.yaml`, fake deps and the fixture loader.

Only tests import this module. Fakes stand in for the model, so tests need no network and no real model.
"""

from __future__ import annotations

import asyncio
import dataclasses
import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel
from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.models.instrumented import InstrumentationSettings

from caseshared.errors import DetailedValueError
from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from refcheck.wiring import Deps, read_bundle

APP_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = APP_ROOT.parent
FIXTURES = APP_ROOT / "tests" / "fixtures"
FIXED_NOW = datetime(2026, 12, 2, 9, 0, tzinfo=UTC)
DEFAULT_TIMEOUT_S = 2.0
TEST_REQUEST_ID = "req-test"
AUDIT_FILE = "audit.jsonl"


def fake_model(output: BaseModel | dict[str, Any]) -> FunctionModel:
    """A model that always answers with ``output`` as JSON."""
    payload = output.model_dump_json() if isinstance(output, BaseModel) else json.dumps(output)

    def answer(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[TextPart(payload)])

    return FunctionModel(answer)


def raw_model(text: str) -> FunctionModel:
    """A model that answers with ``text`` as it is, for bad JSON and schema breaks."""

    def answer(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[TextPart(text)])

    return FunctionModel(answer)


def failing_model(error: Exception | None = None) -> FunctionModel:
    """A model that raises on every call, like a model that is down."""
    failure = error if error is not None else ConnectionError("model down")

    def answer(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        raise failure

    return FunctionModel(answer)


def hanging_model() -> FunctionModel:
    """A model that never answers. The gateway timeout ends the call; no sleep is used."""

    async def answer(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        await asyncio.Event().wait()
        raise AssertionError("unreachable")

    return FunctionModel(answer)


def gateway(
    model: FunctionModel,
    timeout_s: float = DEFAULT_TIMEOUT_S,
    instrument: InstrumentationSettings | bool | None = None,
) -> Gateway:
    """A gateway on the repo `models.yaml` that sends every call to ``model``; ``instrument`` goes to the gateway."""
    return Gateway(
        load_config(REPO_ROOT / "models.yaml"),
        model_override=model,
        timeout_s=timeout_s,
        instrument=instrument if instrument is not None else False,
    )


def answer(findings: Mapping[str, tuple[str, str | None]]) -> dict[str, Any]:
    """A model answer in the extract output shape: ``{element: (status, quote)}`` becomes ``{"elements": [...]}``."""
    return {
        "elements": [
            {"element": element, "status": status, "quote": quote} for element, (status, quote) in findings.items()
        ]
    }


@dataclass(frozen=True)
class FixedClock:
    """A clock that always returns the same instant."""

    at: datetime = FIXED_NOW

    def now(self) -> datetime:
        return self.at


def fixture_path(name: str = "sr-001") -> Path:
    """The path of a synthetic FHIR bundle in `tests/fixtures/`."""
    return FIXTURES / f"{name}.json"


def load_bundle(name: str = "sr-001") -> dict[str, Any]:
    """A synthetic FHIR bundle from `tests/fixtures/` as a plain dict."""
    data: dict[str, Any] = json.loads(fixture_path(name).read_text(encoding="utf-8"))
    return data


def bundle_with(name: str, tmp_path: Path, mutate: Callable[[dict[str, Any]], None]) -> Path:
    """Copy fixture bundle ``name`` into ``tmp_path``, apply ``mutate`` to the copy and return its path."""
    bundle = load_bundle(name)
    mutate(bundle)
    path = tmp_path / f"{name}.json"
    path.write_text(json.dumps(bundle, ensure_ascii=False), encoding="utf-8")
    return path


def planted_pii(name: str) -> list[str]:
    """The PII values planted in fixture ``name``, read from `tests/fixtures/<name>.planted.yaml`."""
    values = yaml.safe_load((FIXTURES / f"{name}.planted.yaml").read_text(encoding="utf-8"))
    if not isinstance(values, list) or not all(isinstance(v, str) and v for v in values):
        raise DetailedValueError("planted file must be a list of non-empty strings", name=name)
    return values


def fake_deps(tmp_path: Path, model: FunctionModel | None = None, timeout_s: float = DEFAULT_TIMEOUT_S) -> Deps:
    """Deps for an outcome test: a fake gateway, a fixed clock, the file reader, an audit file under ``tmp_path``."""
    return Deps(
        gateway=gateway(model if model is not None else fake_model(answer({})), timeout_s=timeout_s),
        clock=FixedClock(),
        read_bundle=read_bundle,
        audit_path=tmp_path / AUDIT_FILE,
        new_request_id=lambda: TEST_REQUEST_ID,
    )


def replace_deps(deps: Deps, **changes: Any) -> Deps:
    """A copy of ``deps`` with ``changes`` applied; unknown field names raise ``TypeError``."""
    return dataclasses.replace(deps, **changes)


@dataclass
class Capture:
    """What a capturing model received: the text of every user prompt part."""

    prompts: list[str]


def capturing_model(output: BaseModel | dict[str, Any]) -> tuple[FunctionModel, Capture]:
    """A model that answers with ``output`` and keeps each user prompt it received."""
    payload = output.model_dump_json() if isinstance(output, BaseModel) else json.dumps(output)
    seen = Capture(prompts=[])

    def answer(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
        seen.prompts.extend(
            str(part.content) for m in messages for part in m.parts if getattr(part, "part_kind", "") == "user-prompt"
        )
        return ModelResponse(parts=[TextPart(payload)])

    return FunctionModel(answer), seen


def patient_names(bundle: dict[str, Any]) -> list[str]:
    """The given and family names of each Patient in a synthetic bundle, for masking tests."""
    names: list[str] = []
    for entry in bundle.get("entry", []):
        resource = entry.get("resource", {})
        if resource.get("resourceType") != "Patient":
            continue
        for name in resource.get("name", []):
            names.extend(name.get("given", []))
            if name.get("family"):
                names.append(name["family"])
    return names
