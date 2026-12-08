"""The one model door. Every app calls models only through `Gateway.run`.

Before a call: refuse unmasked PII. During: one structured output, retries on bad JSON, a hard
timeout. A model without a native JSON-schema mode gets the schema in its instructions; it never
gets tools. After a failure: a degraded result the app turns into its rules-only path.
"""

from __future__ import annotations

import asyncio
import os
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, TypeVar

from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models import Model
from pydantic_ai.models.fallback import FallbackModel
from pydantic_ai.models.instrumented import InstrumentationSettings, instrument_model
from pydantic_ai.output import NativeOutput, OutputSpec, PromptedOutput

from caseshared.errors import Detailed
from caseshared.gateway.config import ModelsConfig
from caseshared.gateway.factory import build_model, model_settings
from caseshared.privacy.mask import find_pii

T = TypeVar("T", bound=BaseModel)


class PiiRefusedError(Detailed, ValueError):
    """Text still holds PII. Only kinds are named, never values."""


@dataclass(frozen=True)
class GatewayResult[T: BaseModel]:
    output: T | None
    degraded: bool
    model: str
    latency_ms: int
    error_code: str = ""
    input_tokens: int = 0
    output_tokens: int = 0


class Gateway:
    def __init__(
        self,
        config: ModelsConfig,
        *,
        model_override: Model | None = None,
        model_ref: str | None = None,
        timeout_s: float | None = None,
        instrument: InstrumentationSettings | bool = False,
        env: Mapping[str, str] | None = None,
        fallback: Sequence[str] | None = None,
        switch_after_s: Sequence[float] = (),
    ) -> None:
        self.config = config
        self.fallback = tuple(fallback) if fallback is not None else None
        self.switch_after_s = tuple(switch_after_s)
        self.override = model_override
        self.ref = model_ref
        self.timeout_s = timeout_s if timeout_s is not None else config.defaults.timeout_s
        self.instrument = instrument
        self.env = env if env is not None else os.environ

    def model_ref(self, role: str) -> str:
        return self.ref or self.config.role(role).primary

    def _refs(self, role: str, ref: str) -> list[str]:
        if self.fallback is not None:
            return [ref, *self.fallback]
        r = self.config.role(role)
        return [ref, *r.fallback] if ref == r.primary else [ref]

    def _settings(self, ref: str, step: int) -> dict[str, Any]:
        settings = model_settings(self.config, ref)
        if step < len(self.switch_after_s):
            settings["timeout"] = self.switch_after_s[step]
        return settings

    def _model(self, role: str) -> Model:
        if self.override is not None:
            return self.override
        refs = self._refs(role, self.model_ref(role))
        steps = len(self.switch_after_s)
        models = [
            build_model(self.config, m, self.env, self._settings(m, i), retries=0 if i < steps else None)
            for i, m in enumerate(refs)
        ]
        return models[0] if len(models) == 1 else FallbackModel(*models)

    async def run(self, role: str, *, instructions: str, user_text: str, output_type: type[T]) -> GatewayResult[T]:
        found = find_pii(user_text)
        if found:
            raise PiiRefusedError("unmasked PII kinds", kinds=sorted(found))
        label = self.ref or ("override" if self.override is not None else self.model_ref(role))
        start = time.perf_counter()
        try:
            model = self._model(role)
            agent = Agent(
                instrument_model(model, self.instrument) if self.instrument else model,
                output_type=self._output(model, output_type),
                instructions=instructions,
                retries=self.config.defaults.retries,
            )
            async with asyncio.timeout(self.timeout_s):
                result = await agent.run(user_text)
        except TimeoutError:
            return _degraded(label, start, "timeout")
        except Exception as exc:  # noqa: BLE001 - every model failure becomes the fallback path
            return _degraded(label, start, type(exc).__name__)
        usage = result.usage
        return GatewayResult(
            output=result.output,
            degraded=False,
            model=self._answered_by(role, label, result.response.model_name),
            latency_ms=_ms(start),
            input_tokens=usage.input_tokens or 0,
            output_tokens=usage.output_tokens or 0,
        )

    def _output(self, model: Model, output_type: type[T]) -> OutputSpec[T]:
        each = model.models if isinstance(model, FallbackModel) else [model]
        if self.override is not None or all(m.profile.get("supports_json_schema_output") for m in each):
            return NativeOutput(output_type)
        return PromptedOutput(output_type)

    def _answered_by(self, role: str, label: str, model_name: str | None) -> str:
        if self.override is not None:
            return label
        return next((m for m in self._refs(role, label) if self.config.models[m].id == model_name), label)


def _ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)


def _degraded(label: str, start: float, code: str) -> GatewayResult[Any]:
    return GatewayResult(output=None, degraded=True, model=label, latency_ms=_ms(start), error_code=code)
