"""Contract: caseshared.privacy is the devkit_privacy implementation, and the gateway refuses unmasked text."""

import asyncio
from importlib import resources
from pathlib import Path

import devkit_privacy.mask
import pytest
from pydantic import BaseModel

from caseshared import privacy
from caseshared.gateway.client import Gateway, PiiRefusedError
from caseshared.gateway.config import load_config
from caseshared.privacy import fence
from caseshared.privacy import mask as mask_module

pytestmark = pytest.mark.req("SH-PII")
ROOT = Path(__file__).resolve().parents[4]


class Out(BaseModel):
    status: str


def _synthetic_name() -> str:
    raw = resources.files("devkit_privacy").joinpath("names.txt").read_text(encoding="utf-8")
    word = next(w.strip() for w in raw.splitlines() if w.strip() and not w.startswith("#"))
    return word[:1].upper() + word[1:]


def test_reexport_is_the_marketplace_implementation() -> None:
    assert mask_module.mask is devkit_privacy.mask.mask
    assert privacy.MaskResult is devkit_privacy.mask.MaskResult
    assert mask_module.find_pii is devkit_privacy.mask.find_pii
    assert fence.fenced is privacy.fenced


def test_reexport_masks_a_synthetic_name() -> None:
    name = _synthetic_name()
    result = mask_module.mask(f"Seen today: {name} with chest pain.")
    assert name not in result.text
    assert result.counts
    assert privacy.find_pii(result.text) == {}


def test_gateway_refuses_unmasked_name_before_any_call() -> None:
    gateway = Gateway(load_config(ROOT / "models.yaml"))
    with pytest.raises(PiiRefusedError):
        asyncio.run(gateway.run("extract", instructions="x", user_text=f"Seen {_synthetic_name()}.", output_type=Out))
