"""Errors carry a fixed message; the identifiers travel in fields that only developer tools print."""

import pytest

from caseshared.errors import Detailed, DetailedValueError, describe

pytestmark = pytest.mark.req("SH-GATEWAY")


class _Probe(Detailed, RuntimeError):
    pass


def test_str_holds_only_the_fixed_message() -> None:
    error = DetailedValueError("unknown role", name="primary")

    assert str(error) == "unknown role"


def test_fields_are_kept_for_developer_tools() -> None:
    error = DetailedValueError("unknown role", name="primary", line=3)

    assert error.fields == {"name": "primary", "line": 3}


def test_describe_adds_the_fields_to_the_message() -> None:
    error = DetailedValueError("unknown role", name="primary", line=3)

    assert describe(error) == "unknown role (name=primary, line=3)"


def test_describe_leaves_a_plain_error_as_it_is() -> None:
    assert describe(KeyError("x")) == str(KeyError("x"))


def test_describe_leaves_a_message_alone_without_fields() -> None:
    assert describe(DetailedValueError("unknown role")) == "unknown role"


def test_mixin_keeps_the_other_base_class() -> None:
    assert isinstance(_Probe("x"), RuntimeError)
    assert isinstance(DetailedValueError("x"), ValueError)
