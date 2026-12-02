"""The wiring seam: fake dependencies go in through the one entry point, and the default ones build offline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from refcheck.contracts import CheckError
from refcheck.testkit import FIXED_NOW, FixedClock, fake_model, fixture_path, gateway, load_bundle
from refcheck.wiring import AUDIT_PATH, DEFAULT_USER, NOT_BUILT, Deps, check_bundle, default_deps, read_bundle

pytestmark = pytest.mark.req("R-SCAFFOLD")


def _fake_deps() -> Deps:
    def reader(path: Path) -> dict[str, Any]:
        return load_bundle(path.stem)

    return Deps(gateway=gateway(fake_model({})), clock=FixedClock(), read_bundle=reader)


def test_entry_point_takes_fake_deps_and_says_not_built() -> None:
    """Scaffold only: replace at R-M1."""
    deps = _fake_deps()
    result = check_bundle(fixture_path("sr-001"), deps)
    assert result == CheckError(error_code=NOT_BUILT)
    assert deps.clock.now() == FIXED_NOW


def test_entry_point_without_deps_says_not_built() -> None:
    """Scaffold only: replace at R-M1."""
    assert check_bundle(fixture_path("sr-001")) == CheckError(error_code=NOT_BUILT)


def test_default_deps_build_without_network() -> None:
    deps = default_deps()
    assert deps.gateway.override is None
    assert deps.clock.now().tzinfo is not None
    assert deps.read_bundle(fixture_path("sr-001")) == load_bundle("sr-001")
    assert deps.audit_path == AUDIT_PATH and deps.audit_path.parent.name == "out"
    assert deps.user == DEFAULT_USER == "cli"
    first, second = deps.new_request_id(), deps.new_request_id()
    assert first and first != second


def test_read_bundle_returns_the_fixture_as_a_dict() -> None:
    assert read_bundle(fixture_path("sr-001"))["resourceType"] == "Bundle"
