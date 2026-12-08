"""Mask, fence and ask the model for a status and a quote per element, through the gateway (R-M4)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from caseshared.gateway.client import Gateway, PiiRefusedError
from caseshared.privacy.fence import fenced
from caseshared.privacy.mask import mask
from refcheck.extract.schema import ExtractResult

PROMPT_VERSION = "extract@v1"
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / f"{PROMPT_VERSION}.md"
ROLE = "extract"
FENCE_TAG = "untrusted_referral"
PII_REFUSED = "pii_refused"


@dataclass(frozen=True)
class Extraction:
    """What the model returned and what it was sent. ``sent_text`` is masked and fenced. No call: ``model`` is None."""

    sent_text: str
    masked_text: str
    result: ExtractResult | None
    degraded: bool
    model: str | None
    latency_ms: int = 0
    error_code: str = ""
    input_tokens: int = 0
    output_tokens: int = 0


def instructions(elements: Sequence[str]) -> str:
    """The versioned prompt with the element list filled in."""
    template = PROMPT_PATH.read_text(encoding="utf-8")
    return template.replace("{elements}", "\n".join(f"- `{name}`" for name in elements))


async def extract(gateway: Gateway, text: str, elements: Sequence[str]) -> Extraction:
    """Mask the referral text, then ask the model. A refusal or model failure gives a degraded extraction."""
    masked = mask(text).text
    sent = fenced(masked, FENCE_TAG)
    try:
        res = await gateway.run(ROLE, instructions=instructions(elements), user_text=sent, output_type=ExtractResult)
    except PiiRefusedError:
        return Extraction(
            sent_text=sent, masked_text=masked, result=None, degraded=True, model=None, error_code=PII_REFUSED
        )
    return Extraction(
        sent_text=sent,
        masked_text=masked,
        result=res.output,
        degraded=res.degraded,
        model=res.model if res.model in gateway.config.models else gateway.model_ref(ROLE),
        latency_ms=res.latency_ms,
        error_code=res.error_code,
        input_tokens=res.input_tokens,
        output_tokens=res.output_tokens,
    )
