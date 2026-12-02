"""Every fixture patient name is masked before a model sees it. A precondition for R-M4, not its outcome test."""

from __future__ import annotations

import asyncio

import pytest
from pydantic import BaseModel

from caseshared.privacy.mask import mask
from refcheck.testkit import FIXTURES, capturing_model, gateway, load_bundle, patient_names

pytestmark = pytest.mark.req("R-SCAFFOLD")
BUNDLES = sorted(p.stem for p in FIXTURES.glob("*.json"))


class Ack(BaseModel):
    ok: bool


@pytest.mark.parametrize("bundle", BUNDLES)
def test_fixture_patient_names_are_masked(bundle: str) -> None:
    names = patient_names(load_bundle(bundle))
    assert names
    masked = mask("Referral for " + " ".join(names) + ". Chest pain.").text
    assert not [n for n in names if n in masked]


@pytest.mark.parametrize("bundle", BUNDLES)
def test_masked_names_never_reach_the_model(bundle: str) -> None:
    names = patient_names(load_bundle(bundle))
    model, seen = capturing_model(Ack(ok=True))
    text = mask("Referral for " + " ".join(names) + ". Chest pain.").text
    asyncio.run(gateway(model).run("extract", instructions="x", user_text=text, output_type=Ack))
    assert seen.prompts
    assert not [n for p in seen.prompts for n in names if n in p]
