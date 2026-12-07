"""The eval task selects its model from CASE_MODEL, like the CLI, and its gateway runs that model."""

from __future__ import annotations

import pytest

from caseshared.gateway.select import SelectionError
from evaltask.task import RecordingGateway, eval_deps, model_selection
from refcheck.wiring import MODEL_ENV

pytestmark = pytest.mark.req("R-M11")
PRIMARY = "local/gemma4:e4b-mlx"
ROUTER = "openrouter/mistral-small-2603"


def test_no_model_selects_the_default_primary(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(MODEL_ENV, raising=False)
    choice = model_selection()
    assert (choice.ref, choice.route, choice.default, choice.fell_back) == (PRIMARY, "local", True, False)


def test_an_openrouter_model_with_its_key_is_selected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(MODEL_ENV, ROUTER)
    monkeypatch.setenv("ROUTER_API_KEY", "test-only-key")
    choice = model_selection()
    assert (choice.ref, choice.route, choice.default) == (ROUTER, "openrouter", False)
    gateway = eval_deps().gateway
    assert gateway.model_ref("extract") == ROUTER
    assert RecordingGateway(gateway).model_ref("extract") == ROUTER


def test_a_missing_key_is_marked_as_a_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(MODEL_ENV, ROUTER)
    monkeypatch.delenv("ROUTER_API_KEY", raising=False)
    assert model_selection().fell_back


def test_an_unknown_model_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(MODEL_ENV, "openrouter/nope")
    with pytest.raises(SelectionError):
        model_selection()
