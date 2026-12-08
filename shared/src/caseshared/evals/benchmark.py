"""Rank the last eval run of every model in one scoreboard, written into a doc between two markers.

Code decides each verdict: `Could not run` when half the calls or more failed, `Fail` when a threshold failed,
`Pass, too slow` when the call p95 is at or over the 10 s production limit, else `Pass`. Rows sort by verdict,
then stable cases, false alarms and call p95.
CLI: `python -m caseshared.evals.benchmark --app <app> --doc <path> [--csv <path>]`.
Exit 0 with the doc updated, 2 when no summary can be read or the doc has no markers.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from caseshared.errors import describe
from caseshared.evals.compare import read_summaries
from caseshared.gateway.config import ConfigError, load_config

START = "<!-- benchmark:start -->"
END = "<!-- benchmark:end -->"
LIMIT_MS = 10_000
FAILED_SHARE = 0.5
REFERRALS = 1000
VERDICTS = ("Pass", "Pass, too slow", "Fail", "Could not run")
NO_VALUE = "-"
HEAD = ["Rank", "Model", "Maker", "Weights", "Runs on", "Verdict", "Stable cases", "False alarms", "Call p95"]
HEAD += ["Cost per 1,000 referrals", "Run date"]
Summary = Mapping[str, Any]
CSV_FIELDS = ["rank", "model", "maker", "weights", "runs_on", "verdict", "result", "stable_cases", "cases", "pass_k"]
CSV_FIELDS += ["false_alarms", "complete_elements", "recall_missing", "quotes_valid", "calls", "degraded"]
CSV_FIELDS += ["p50_ms", "p95_ms", "usd_per_call", "usd_per_1000_referrals", "prompt_version", "runs", "run_date"]


def verdict(row: Summary) -> str:
    calls = row.get("calls", {})
    planned = int(row.get("cases", 0)) * int(row.get("runs", 0))
    answered = int(calls.get("n", 0)) - int(calls.get("degraded", 0))
    if answered <= planned * FAILED_SHARE:
        return "Could not run"
    if row.get("result") != "PASS":
        return "Fail"
    p95 = calls.get("p95_ms")
    return "Pass, too slow" if isinstance(p95, int | float) and p95 >= LIMIT_MS else "Pass"


def _value(row: Summary, metric: str) -> float | None:
    found = row.get("metrics", {}).get(metric, {}).get("value")
    return None if found is None else float(found)


def _sort_key(row: Summary) -> tuple[int, float, float, float]:
    alarms = _value(row, "false_alarms_per_complete")
    p95 = row.get("calls", {}).get("p95_ms")
    return (
        VERDICTS.index(verdict(row)),
        -(_value(row, "pass_k") or 0.0),
        alarms if alarms is not None else 1.0,
        float(p95) if isinstance(p95, int | float) else float("inf"),
    )


def _heritage(root: Path) -> Mapping[str, Mapping[str, object]]:
    try:
        cfg = load_config(root / "models.yaml")
    except (ConfigError, OSError):
        return {}
    return {ref: entry.heritage for ref, entry in cfg.models.items()}


def _cells(rank: int, row: Summary, heritage: Mapping[str, Mapping[str, object]]) -> list[str]:
    ref = str(row.get("model"))
    own = heritage.get(ref, {})
    flag = own.get("open_weights")
    weights = "open" if flag is True else "closed" if flag is False else NO_VALUE
    stable = _value(row, "pass_k")
    cases = int(row.get("cases", 0))
    alarms = row.get("metrics", {}).get("false_alarms_per_complete", {})
    calls = row.get("calls", {})
    p95, usd = calls.get("p95_ms"), calls.get("usd_per_call")
    return [
        str(rank),
        f"`{ref}`",
        str(own.get("maker", NO_VALUE)),
        weights,
        "local" if row.get("route") == "local" else "OpenRouter",
        verdict(row),
        NO_VALUE if stable is None else f"{round(stable * cases)} of {cases}",
        f"{alarms['hits']} of {alarms['total']}" if alarms.get("total") else NO_VALUE,
        f"{p95 / 1000:.1f} s" if isinstance(p95, int | float) else NO_VALUE,
        f"${usd * REFERRALS:.2f}" if isinstance(usd, int | float) else NO_VALUE,
        str(row.get("date", ""))[:10],
    ]


def _metric(row: Summary, metric: str, field: str) -> object:
    return row.get("metrics", {}).get(metric, {}).get(field)


def _record(rank: int, row: Summary, heritage: Mapping[str, Mapping[str, object]]) -> dict[str, object]:
    cells = dict(zip(HEAD, _cells(rank, row, heritage), strict=True))
    calls = row.get("calls", {})
    usd = calls.get("usd_per_call")
    stable = _value(row, "pass_k")
    return {
        "rank": rank,
        "model": row.get("model"),
        "maker": cells["Maker"],
        "weights": cells["Weights"],
        "runs_on": cells["Runs on"],
        "verdict": cells["Verdict"],
        "result": row.get("result"),
        "stable_cases": "" if stable is None else round(stable * int(row.get("cases", 0))),
        "cases": row.get("cases"),
        "pass_k": stable,
        "false_alarms": _metric(row, "false_alarms_per_complete", "hits"),
        "complete_elements": _metric(row, "false_alarms_per_complete", "total"),
        "recall_missing": _value(row, "recall_missing"),
        "quotes_valid": _metric(row, "quote_validity_after", "hits"),
        "calls": calls.get("n"),
        "degraded": calls.get("degraded"),
        "p50_ms": calls.get("p50_ms"),
        "p95_ms": calls.get("p95_ms"),
        "usd_per_call": usd,
        "usd_per_1000_referrals": round(usd * REFERRALS, 4) if isinstance(usd, int | float) else None,
        "prompt_version": row.get("prompt_version"),
        "runs": row.get("runs"),
        "run_date": cells["Run date"],
    }


def write_csv(path: Path, summaries: Sequence[Summary], heritage: Mapping[str, Mapping[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for rank, row in enumerate(sorted(summaries, key=_sort_key), start=1):
            writer.writerow(_record(rank, row, heritage))


def scoreboard(summaries: Sequence[Summary], heritage: Mapping[str, Mapping[str, object]]) -> str:
    ranked = sorted(summaries, key=_sort_key)
    lines = ["| " + " | ".join(HEAD) + " |", "|" + "---|" * len(HEAD)]
    lines += ["| " + " | ".join(_cells(i, row, heritage)) + " |" for i, row in enumerate(ranked, start=1)]
    return "\n".join(lines)


def _replace(text: str, block: str) -> str | None:
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        return None
    head, rest = text.split(START)
    return f"{head}{START}\n{block}\n{END}{rest.split(END)[1]}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m caseshared.evals.benchmark", description=__doc__)
    ap.add_argument("--app", required=True)
    ap.add_argument("--doc", type=Path, required=True)
    ap.add_argument("--root", type=Path, default=Path.cwd())
    ap.add_argument("--csv", type=Path, help="also write every model as one CSV row")
    args = ap.parse_args(argv)
    try:
        summaries = read_summaries(args.root / args.app / "eval")
    except ValueError as exc:
        print(f"benchmark: {describe(exc)}", file=sys.stderr)
        return 2
    heritage = _heritage(args.root)
    new = _replace(args.doc.read_text(encoding="utf-8"), scoreboard(summaries, heritage))
    if not summaries or new is None:
        print(f"benchmark: {args.app}: no summary, or {args.doc} has no {START} ... {END} block", file=sys.stderr)
        return 2
    args.doc.write_text(new, encoding="utf-8")
    if args.csv:
        write_csv(args.csv, summaries, heritage)
    print(f"benchmark: {args.app}: {len(summaries)} models; wrote {args.doc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
