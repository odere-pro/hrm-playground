"""What the eval task returns for one case: the check result and the quote counts the scorer needs."""

from __future__ import annotations

from dataclasses import dataclass

from refcheck.contracts import CheckError, CheckResult

QuoteCount = tuple[int, int]
NO_QUOTES: QuoteCount = (0, 0)


@dataclass(frozen=True)
class CheckOutput:
    """``quotes_before`` and ``quotes_after`` are (valid, total) for the model quotes, before and after the check."""

    result: CheckResult | CheckError
    quotes_before: QuoteCount = NO_QUOTES
    quotes_after: QuoteCount = NO_QUOTES
