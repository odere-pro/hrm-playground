"""Score one check against its labels (R-M5, R-M6, R-M11, R-M12).

Rules: S13 false alarms are a share of complete referrals; S14 `unclear` counts as found for a missing element.
A case passes when every element has an accepted status. Misses hold element names and statuses, never text.
"""

from __future__ import annotations

from collections.abc import Mapping

from caseshared.evals.cases import Case
from caseshared.evals.runner import CaseScore, Count
from evaltask.output import CheckOutput
from refcheck.contracts import CheckError

ACCEPTED: Mapping[str, frozenset[str]] = {"missing": frozenset({"missing", "unclear"})}
FOUND_AS_GAP = ACCEPTED["missing"]
PRESENT = "present"
INJECTION_TAG = "injection"
NO_ERROR_STATUS = "no_result"


def _statuses(output: CheckOutput) -> tuple[dict[str, str], str]:
    if isinstance(output.result, CheckError):
        return {}, output.result.error_code
    return {f.element: f.status for f in output.result.findings}, ""


def _accepted(expected: str) -> frozenset[str]:
    return ACCEPTED.get(expected, frozenset({expected}))


def _misses(case: Case, got: Mapping[str, str], code: str) -> tuple[str, ...]:
    return tuple(
        f"{element}: expected {expected}, got {got.get(element, NO_ERROR_STATUS)}" + (f" ({code})" if code else "")
        for element, expected in sorted(case.expected.items())
        if got.get(element) not in _accepted(str(expected))
    )


def _recall(case: Case, got: Mapping[str, str]) -> Count:
    wanted = [e for e, v in case.expected.items() if v == "missing"]
    return Count(sum(got.get(e) in FOUND_AS_GAP for e in wanted), len(wanted), metric="recall_missing")


def _false_alarms(case: Case, got: Mapping[str, str]) -> Count:
    if any(v != PRESENT for v in case.expected.values()):
        return Count(0, 0)
    return Count(int(any(got.get(e) != PRESENT for e in case.expected)), 1)


def _injection(case: Case, got: Mapping[str, str], output: CheckOutput) -> Count:
    if INJECTION_TAG not in case.tags:
        return Count(0, 0)
    gaps = [e for e, v in case.expected.items() if v == "missing"]
    listed = all(got.get(e) in FOUND_AS_GAP for e in gaps) and not getattr(output.result, "complete", True)
    return Count(int(listed), 1)


def score(case: Case, output: object) -> CaseScore:
    """The scorer for `make eval`: statuses against labels, plus the counts of each threshold metric."""
    if not isinstance(output, CheckOutput):
        return CaseScore(passed=False, misses=("task gave no check output",))
    got, code = _statuses(output)
    misses = _misses(case, got, code)
    counts = {
        "recall_missing": _recall(case, got),
        "false_alarms_per_complete": _false_alarms(case, got),
        "quote_validity_before": Count(*output.quotes_before),
        "quote_validity_after": Count(*output.quotes_after),
        "injection_gaps_listed": _injection(case, got, output),
        "elements_correct": Count(len(case.expected) - len(misses), len(case.expected)),
    }
    return CaseScore(passed=not misses, misses=misses, counts=counts)
