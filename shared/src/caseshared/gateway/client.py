"""The one model door. Every app calls models only through `Gateway.run`.

Before a call: refuse unmasked PII. During: one structured output, retries on bad JSON, a hard
timeout. After a failure: a degraded result the app turns into its rules-only path.
"""

from __future__ import annotations

import asyncio
import os
import time
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, TypeVar

from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models import Model
from pydantic_ai.models.fallback import FallbackModel
from pydantic_ai.models.instrumented import InstrumentationSettings, instrument_model
from pydantic_ai.output import NativeOutput

from caseshared.gateway.config import ModelsConfig
from caseshared.gateway.factory import build_model, model_settings
from caseshared.privacy.mask import find_pii

T = TypeVar("T", bound=BaseModel)


class PiiRefusedError(ValueError):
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
        timeout_s: float | None = None,
        instrument: InstrumentationSettings | bool = False,
        env: Mapping[str, str] | None = None,
    ) -> None:
        self.config = config
        self.override = model_override
        self.timeout_s = timeout_s if timeout_s is not None else config.defaults.timeout_s
        self.instrument = instrument
        self.env = env if env is not None else os.environ

    def _model(self, role: str) -> tuple[Model, str, dict[str, Any]]:
        if self.override is not None:
            return self.override, "override", {}
        r = self.config.role(role)
        refs = [r.primary, *r.fallback]
        models = [build_model(self.config, ref, self.env) for ref in refs]
        model: Model = models[0] if len(models) == 1 else FallbackModel(*models)
        return model, r.primary, model_settings(self.config, r.primary)

    async def run(self, role: str, *, instructions: str, user_text: str, output_type: type[T]) -> GatewayResult[T]:
        found = find_pii(user_text)
        if found:
            raise PiiRefusedError(f"unmasked PII kinds: {sorted(found)}")
        model, label, settings = self._model(role)
        if self.instrument:
            model = instrument_model(model, self.instrument)
        agent = Agent(
            model,
            output_type=NativeOutput(output_type),
            instructions=instructions,
            retries=self.config.defaults.retries,
        )
        start = time.perf_counter()
        try:
            async with asyncio.timeout(self.timeout_s):
                result = await agent.run(user_text, model_settings=settings)
        except TimeoutError:
            return _degraded(label, start, "timeout")
        except Exception as exc:  # noqa: BLE001 - every model failure becomes the fallback path
            return _degraded(label, start, type(exc).__name__)
        usage = result.usage
        return GatewayResult(
            output=result.output,
            degraded=False,
            model=label,
            latency_ms=_ms(start),
            input_tokens=usage.input_tokens or 0,
            output_tokens=usage.output_tokens or 0,
        )


def _ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)


def _degraded(label: str, start: float, code: str) -> GatewayResult[Any]:
    return GatewayResult(output=None, degraded=True, model=label, latency_ms=_ms(start), error_code=code)
