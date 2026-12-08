"""Render `COMPARE.md` from eval summaries: one row per model, the rules-only baseline first, then the spread.

A metric with no items shows `0 of 0 (not measured)` and no verdict.
The first summary is the reference, normally the default model. A row whose case files, prompt version or run count
differ from the reference is marked `not comparable` and shows no verdicts.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

NO_VALUE = "-"
Summary = Mapping[str, Any]


def differences(row: Summary, reference: Summary) -> list[str]:
    ref_digests, row_digests = reference.get("digests", {}), row.get("digests", {})
    found = [name for name in sorted(ref_digests) if row_digests.get(name) != ref_digests[name]]
    found += [field for field in ("prompt_version", "runs") if row.get(field) != reference.get(field)]
    return found


def _cell(metric: Mapping[str, Any] | None) -> str:
    if not metric or metric.get("value") is None:
        return NO_VALUE
    hits, total, value = metric.get("hits"), metric.get("total"), float(metric["value"])
    if total == 0:
        return "0 of 0 (not measured)"
    shown = f"{hits} of {total} ({value:.3f})" if hits is not None else f"{value:.3f}"
    return shown if metric.get("status") == "REPORT" else f"{shown} {metric.get('status')}"


def _number(value: object, unit: str, digits: int) -> str:
    return NO_VALUE if not isinstance(value, int | float) else f"{value:.{digits}f}{unit}"


def _line(cells: Sequence[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def _model_row(row: Summary, reference: Summary, names: Sequence[str]) -> str:
    calls = row.get("calls", {})
    gaps = differences(row, reference)
    result = f"not comparable ({', '.join(gaps)})" if gaps else str(row.get("result"))
    metrics = [NO_VALUE if gaps else _cell(row["metrics"].get(m)) for m in names]
    degraded = f"{calls.get('degraded')} of {calls.get('n')}" if calls.get("n") else NO_VALUE
    head = [f"`{row.get('model')}`", str(row.get("route")), str(row.get("prompt_version")), str(row.get("date"))[:10]]
    tail = [degraded, _number(calls.get("p95_ms"), " ms", 0), _number(calls.get("usd_per_call"), "", 6)]
    return _line([*head, str(row.get("runs")), result, *metrics, *tail])


def _baseline_row(reference: Summary, names: Sequence[str]) -> list[str]:
    base = reference.get("baseline")
    if not isinstance(base, Mapping):
        return []
    date = str(reference.get("date"))[:10]
    cells = ["rules-only", NO_VALUE, NO_VALUE, date, str(reference.get("runs")), "baseline"]
    return [_line([*cells, *[_cell(base.get(m)) for m in names], NO_VALUE, NO_VALUE, "0.000000"])]


def _range(values: Sequence[float]) -> str:
    if not values:
        return NO_VALUE
    low, high = min(values), max(values)
    return f"{low:.3f}" if low == high else f"{low:.3f} to {high:.3f}"


def _spread(summaries: Sequence[Summary], history: Sequence[Summary], names: Sequence[str]) -> list[str]:
    reference = summaries[0]
    lines = ["", "## Spread between runs", ""]
    lines.append("Each row holds every kept run of one model on the same case files, prompt and run count.")
    lines += ["", _line(["Model", "Runs kept", *names]), "|" + "---|" * (len(names) + 2)]
    for row in summaries:
        kept = [h for h in history if h.get("model") == row.get("model") and not differences(h, reference)]
        values = {
            m: [float(h["metrics"][m]["value"]) for h in kept if h["metrics"].get(m, {}).get("value") is not None]
            for m in names
        }
        lines.append(_line([f"`{row.get('model')}`", str(len(kept)), *[_range(values[m]) for m in names]]))
    return lines


def render(app: str, summaries: Sequence[Summary], history: Sequence[Summary]) -> str:
    reference = summaries[0]
    names = sorted({m for s in summaries for m in s.get("metrics", {})})
    targets = {m: next(s["metrics"][m]["target"] for s in summaries if m in s["metrics"]) for m in names}
    head = ["Model", "Route", "Prompt", "Date", "Runs", "Result", *[f"{m} {targets[m]}" for m in names]]
    head += ["Degraded", "Call p95", "USD per call"]
    lines = [
        f"# Model comparison: {app}",
        "",
        "Each row is the last eval run of one model. The reference is the first model row, normally the default model.",
        "A row on other case files, another prompt or another run count is not comparable. It shows no verdicts.",
        "Source: `eval/metrics*.json` and `eval/metrics.history.jsonl` from `make eval`. Sample runs are left out.",
        "",
        _line(head),
        "|" + "---|" * len(head),
        *_baseline_row(reference, names),
        *[_model_row(s, reference, names) for s in summaries],
        *_spread(summaries, history, names),
    ]
    return "\n".join(lines) + "\n"
