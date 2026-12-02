"""Signature step (T-M4): one closed-list signature per scrubbed ticket, through the gateway."""

from __future__ import annotations

from pathlib import Path

PROMPT_VERSION = "signature@v1"
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / f"{PROMPT_VERSION}.md"
GATEWAY_ROLE = "classify"
FENCE_TAG = "untrusted_ticket"
