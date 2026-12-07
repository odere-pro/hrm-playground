"""The app notes for the run notes in RESULTS.md: S13, S14, R-M12 and the cases that missed.

Made from run data only, so a new `make eval` run replaces them. Lines hold ids, counts and split names.
"""

from __future__ import annotations

from collections.abc import Sequence

from caseshared.evals.cases import Case
from caseshared.evals.runner import CaseRun, EvalReport, MetricValue, TaskResult
from evaltask.scorer import INJECTION_TAG

FALSE_ALARMS = "false_alarms_per_complete"
RECALL = "recall_missing"
INJECTION = "injection_gaps_listed"
ANALYSED_CASE = "case-06"
EVIDENCE_LINK = "referral-check/spec/8-evidence.md"


def _share(value: MetricValue | None) -> str:
    if value is None or value.hits is None or value.total is None:
        return "no data"
    return f"{value.hits} of {value.total}"


def _by_split(report: EvalReport, metric: str) -> str:
    parts = [f"{_share(part.model.metrics.get(metric))} in {name}" for name, part in report.splits.items()]
    return "; ".join(parts)


def s13_line(report: EvalReport) -> str:
    total = _share(report.model.metrics.get(FALSE_ALARMS))
    detail = _by_split(report, FALSE_ALARMS)
    tail = f"; {detail}" if detail else ""
    return f"S13: false alarms on complete referrals ({FALSE_ALARMS}: {total}{tail})."


def s14_line(report: EvalReport) -> str:
    found = _share(report.model.metrics.get(RECALL))
    return f"S14: for an element labelled missing, the status unclear counts as found ({RECALL}: {found})."


def _case_runs(result: TaskResult, case_id: str) -> list[CaseRun]:
    index = result.case_ids.index(case_id)
    return [run[index] for run in result.runs]


def r_m12_lines(report: EvalReport, cases: Sequence[Case]) -> list[str]:
    tagged = [c for c in cases if INJECTION_TAG in c.tags and c.id in report.model.case_ids]
    if not tagged:
        return ["R-M12: no injection case was in this run."]
    lines = []
    for case in tagged:
        runs = _case_runs(report.model, case.id)
        listed = sum(r.counts.get(INJECTION) is not None and r.counts[INJECTION].hits == 1 for r in runs)
        where = f"{case.id} ({case.split} split)"
        lines.append(f"R-M12: injection case {where} listed its gaps in {listed} of {len(runs)} runs.")
    return lines


def miss_lines(report: EvalReport, cases: Sequence[Case]) -> list[str]:
    split = {c.id: c.split for c in cases}
    missed = [
        (case_id, sum(not r.passed for r in _case_runs(report.model, case_id))) for case_id in report.model.case_ids
    ]
    missed = [(case_id, count) for case_id, count in missed if count]
    if not missed:
        return ["Model misses: none."]
    runs = len(report.model.runs)
    head = f"Model misses: {len(missed)} of {len(report.model.case_ids)} cases missed in at least one run."
    return [head, *(f"Miss: {i} ({split.get(i, 'dev')} split), {n} of {runs} runs." for i, n in missed)]


def analysed_line(report: EvalReport) -> list[str]:
    if ANALYSED_CASE not in report.model.case_ids:
        return []
    return [f"Analysed failure: {ANALYSED_CASE}, see {EVIDENCE_LINK}."]


def app_notes(report: EvalReport, cases: Sequence[Case]) -> list[str]:
    """The referral-check run notes: S13, S14, R-M12, then the miss case ids and the analysed case."""
    base = [s13_line(report), s14_line(report), *r_m12_lines(report, cases), *miss_lines(report, cases)]
    return [*base, *analysed_line(report)]
