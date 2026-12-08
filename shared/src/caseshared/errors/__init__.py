"""Errors with a fixed message and separate fields.

A message travels to logs and screens, so it never holds a variable. The identifiers (a file name, a
model key, a count) go in `fields`. Only developer tools print them, through `describe`.
"""

from __future__ import annotations


class Detailed(Exception):
    """Base: a fixed message and the fields beside it."""

    def __init__(self, message: str, **fields: object) -> None:
        super().__init__(message)
        self.fields = dict(fields)


class DetailedValueError(Detailed, ValueError):
    pass


class DetailedTypeError(Detailed, TypeError):
    pass


def describe(error: BaseException) -> str:
    """The message with the fields appended, for a developer's terminal only."""
    fields = getattr(error, "fields", None)
    if not fields:
        return str(error)
    pairs = ", ".join(f"{key}={value}" for key, value in fields.items())
    return f"{error!s} ({pairs})"
