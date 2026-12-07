"""Root test setup: an empty price snapshot keeps the 1.6 MB bundled price table out of offline runs."""

from __future__ import annotations

import pytest
from genai_prices.data_snapshot import DataSnapshot, set_custom_snapshot


def pytest_configure(config: pytest.Config) -> None:
    if "not model" in str(config.getoption("markexpr", default="")):
        set_custom_snapshot(DataSnapshot(providers=[], from_auto_update=False))
