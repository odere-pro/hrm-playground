"""Compare models: a summary file per eval run, a history of all runs, and one table of all models.

Each eval run writes `eval/metrics.json` (default model) or `eval/metrics.<slug>.json` (another model): the model,
the route, the prompt version, the hashes of the case files, each threshold metric with its counts and verdict, the
rules-only baseline and the call numbers. Never text. A run that is not a sample also adds one line to
`eval/metrics.history.jsonl`. CLI: `python -m caseshared.evals.compare --app <app>` writes `eval/COMPARE.md`.
Exit 0 with a table, 2 when no summary can be read.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from caseshared.errors import DetailedValueError, describe
from caseshared.evals.calls import CallRow
from caseshared.evals.cases import Threshold
from caseshared.evals.compare_table import render
from caseshared.evals.cost import MODELS_FILE, load_prices, summarise
from caseshared.evals.metrics import percentile
from caseshared.evals.runner import EvalReport, Verdict, judge

SCHEMA = "eval-summary"
VERSION = 1
COMPARE_FILE = "COMPARE.md"
HISTORY_FILE = "metrics.history.jsonl"
SUMMARY_GLOB = "metrics*.json"
MODEL_TASK = "model"
PER_CALL = ("p50_ms", "p95_ms", "input_tokens_per_call", "output_tokens_per_call", "usd_per_call")
DIGITS = 6


def _target(bar: Threshold) -> str:
    if bar.report:
        return "report"
    return f">= {bar.min:g}" if bar.min is not None else f"<= {bar.max:g}"


def _metric(verdict: Verdict) -> dict[str, Any]:
    value = verdict.value
    return {
        "value": None if value is None else value.value,
        "hits": None if value is None else value.hits,
        "total": None if value is None else value.total,
        "status": verdict.status,
        "target": _target(verdict.threshold),
    }


def _calls(rows: Sequence[CallRow], root: Path) -> dict[str, Any]:
    models_file = root / MODELS_FILE
    mine = [r for r in rows if r.task == MODEL_TASK]
    costs = summarise(mine, load_prices(models_file) if models_file.exists() else {})
    if not mine:
        return {"n": 0, "degraded": 0, **dict.fromkeys(PER_CALL)}
    latencies = [float(r.latency_ms) for r in mine]
    priced = all(c.usd_per_call is not None for c in costs)
    return {
        "n": len(mine),
        "degraded": sum(r.degraded for r in mine),
        "p50_ms": percentile(latencies, 0.50),
        "p95_ms": percentile(latencies, 0.95),
        "input_tokens_per_call": sum(r.input_tokens for r in mine) / len(mine),
        "output_tokens_per_call": sum(r.output_tokens for r in mine) / len(mine),
        "usd_per_call": sum((c.usd_per_call or 0.0) * c.n for c in costs) / len(mine) if priced else None,
        "models": {c.model: c.n for c in costs},
    }


def summary(report: EvalReport, rows: Sequence[CallRow], root: Path, *, sample: bool, default: bool) -> dict[str, Any]:
    info = report.info
    bars = {v.metric: v.threshold for v in report.verdicts}
    baseline = None if report.baseline is None else {v.metric: _metric(v) for v in judge(report.baseline.metrics, bars)}
    return {
        "schema": SCHEMA,
        "version": VERSION,
        "app": info.app,
        "model": info.model,
        "route": info.route,
        "prompt_version": info.prompt_version,
        "date": info.date.isoformat(timespec="seconds"),
        "runs": info.runs,
        "cases": len(report.model.case_ids),
        "sample": sample,
        "default": default,
        "digests": dict(report.facts.files_after),
        "result": "PASS" if report.passed else "FAIL",
        "metrics": {v.metric: _metric(v) for v in report.verdicts},
        "baseline": baseline,
        "calls": _calls(rows, root),
    }


def _rounded(value: Any) -> Any:
    if isinstance(value, float):
        return round(value, DIGITS)
    if isinstance(value, dict):
        return {k: _rounded(v) for k, v in value.items()}
    return value


def write_summary(eval_dir: Path, name: str, data: Mapping[str, Any]) -> None:
    data = _rounded(dict(data))
    (eval_dir / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if not data["sample"]:
        with (eval_dir / HISTORY_FILE).open("a", encoding="utf-8") as history:
            history.write(json.dumps(data, sort_keys=True) + "\n")


def _checked(data: object, where: str) -> dict[str, Any]:
    if not isinstance(data, dict) or data.get("schema") != SCHEMA or data.get("version") != VERSION:
        raise DetailedValueError("not a summary of the supported version", file=where, version=VERSION)
    if not isinstance(data.get("metrics"), dict) or not isinstance(data.get("digests"), dict):
        raise DetailedValueError("not a summary (metrics or digests)", file=where)
    return data


def _load(path: Path) -> dict[str, Any]:
    try:
        return _checked(json.loads(path.read_text(encoding="utf-8")), path.name)
    except (OSError, json.JSONDecodeError) as exc:
        raise DetailedValueError("not a summary", file=path.name, kind=type(exc).__name__) from exc


def read_summaries(eval_dir: Path) -> list[dict[str, Any]]:
    found = [_load(path) for path in sorted(eval_dir.glob(SUMMARY_GLOB))]
    real = [s for s in found if s.get("sample") is False]
    return sorted(real, key=lambda s: (s.get("default") is not True, str(s.get("model"))))


def read_history(eval_dir: Path) -> list[dict[str, Any]]:
    path = eval_dir / HISTORY_FILE
    if not path.exists():
        return []
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        try:
            rows.append(_checked(json.loads(line), f"{HISTORY_FILE} line {number}"))
        except json.JSONDecodeError as exc:
            raise DetailedValueError(
                "history line is not a summary", file=HISTORY_FILE, line=number, kind=type(exc).__name__
            ) from exc
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m caseshared.evals.compare", description=__doc__)
    ap.add_argument("--app", required=True)
    ap.add_argument("--root", type=Path, default=Path.cwd())
    args = ap.parse_args(argv)
    eval_dir = args.root / args.app / "eval"
    try:
        summaries, history = read_summaries(eval_dir), read_history(eval_dir)
    except ValueError as exc:
        print(f"compare: {describe(exc)}", file=sys.stderr)
        return 2
    if not summaries:
        print(f"compare: {args.app}: no summary in {eval_dir}; run make eval for each model first", file=sys.stderr)
        return 2
    out = eval_dir / COMPARE_FILE
    out.write_text(render(args.app, summaries, history), encoding="utf-8")
    print(f"compare: {args.app}: {len(summaries)} models; wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
