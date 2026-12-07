"""Test setup: a synthetic audit key, so checks that write an audit line find one in the environment."""

from __future__ import annotations

import pytest

from caseshared.audit.audit import ENV_KEY


@pytest.fixture(autouse=True)
def audit_key_in_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV_KEY, "test-only-audit-key")
