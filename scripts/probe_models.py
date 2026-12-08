"""Send one tiny synthetic request to each named model or chain and print OK or each provider's error.

The request has the same shape as the gateway's: JSON-schema output, or the schema in the prompt, and no tools.
A chain (`chain:1`) runs its models in turn through the gateway's own fallback.

Usage: uv run --env-file .env python scripts/probe_models.py openrouter/<id> chain:2 [...]
Prints the name, then OK with the model that answered, or each error class, HTTP status and error body. Never the key.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from pydantic import BaseModel
from pydantic_ai import Agent

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from caseshared.gateway.select import select_chain

ROOT = Path(__file__).resolve().parents[1]
BODY_CHARS = 400
ROLE = "extract"
CHAIN_PREFIX = "chain:"


class Probe(BaseModel):
    status: str


def _gateway(name: str) -> Gateway:
    cfg = load_config(ROOT / "models.yaml")
    if not name.startswith(CHAIN_PREFIX):
        return Gateway(cfg, model_ref=name, env=os.environ)
    choice = select_chain(cfg, ROLE, name.removeprefix(CHAIN_PREFIX), os.environ)
    return Gateway(
        cfg, model_ref=choice.ref, fallback=choice.fallback, switch_after_s=choice.switch_after_s, env=os.environ
    )


def _describe(exc: BaseException) -> str:
    inner = getattr(exc, "exceptions", None)
    if inner:
        return " | ".join(_describe(e) for e in inner)
    body = getattr(exc, "body", None) or str(exc)
    return f"{type(exc).__name__} {getattr(exc, 'status_code', '')} {str(body)[:BODY_CHARS]}"


def probe(name: str) -> str:
    gw = _gateway(name)
    model = gw._model(ROLE)
    agent = Agent(model, output_type=gw._output(model, Probe))
    try:
        result = asyncio.run(agent.run("Reply with status ok."))
    except Exception as exc:  # noqa: BLE001 - the probe reports every failure
        return _describe(exc)
    return f"OK {result.response.model_name}"


def main(names: list[str]) -> int:
    for name in names:
        print(name, probe(name))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
