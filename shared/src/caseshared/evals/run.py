"""CLI: `python -m caseshared.evals.run --app <app> --runs 5 --task <module:function> [--baseline ...]`.

Exit 0 when every threshold passes, 1 when one fails or has no data, 2 when the eval cannot start.
"""

from __future__ import annotations

import argparse
import asyncio
import importlib
import os
import shlex
import sys
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

from caseshared.errors import describe
from caseshared.evals.calls import call_rows
from caseshared.evals.cases import EvalError, load_cases
from caseshared.evals.compare import summary, write_summary
from caseshared.evals.files import summary_name
from caseshared.evals.notes import NotesFn
from caseshared.evals.runner import EvalPlan, RunInfo, Scorer, Task, Timer, exact_match, is_sample_run, run_eval
from caseshared.gateway.config import ConfigError
from caseshared.gateway.select import results_slug

NOT_SET = "not set"
MODEL_ENV = "CASE_MODEL"


def load_callable(ref: str) -> Callable[..., object]:
    """Import `package.module:function` and return the function."""
    module_name, sep, attr = ref.partition(":")
    if not sep or not module_name or not attr:
        raise EvalError("use module:function", ref=ref)
    try:
        target = getattr(importlib.import_module(module_name), attr)
    except (ImportError, AttributeError) as exc:
        raise EvalError("cannot import", ref=ref, kind=type(exc).__name__) from exc
    if not callable(target):
        raise EvalError("not callable", ref=ref)
    return cast(Callable[..., object], target)


def prompt_version(task_ref: str, given: str) -> str:
    """The prompt version from the task module's `PROMPT_VERSION`, so the report names the prompt that ran.

    A typed `--prompt-version` is kept only when the task module has none. A typed label that differs from the
    code stops the eval, because the report would name a prompt that did not run.
    """
    code = getattr(importlib.import_module(task_ref.partition(":")[0]), "PROMPT_VERSION", None)
    if not isinstance(code, str):
        return given
    if given not in (NOT_SET, code):
        raise EvalError("--prompt-version differs from PROMPT_VERSION in the task code", given=given, code=code)
    return code


def model_label(task_ref: str, model: str, route: str) -> tuple[str, str, str]:
    """The model, the route and the results slug from the task module's `model_selection()`.

    Without it, the typed labels stay, and a set `CASE_MODEL` stops the eval, because no code would run it.
    A typed label that differs from the selection, an unknown model or a missing key also stops the eval,
    because the report would name a model that did not run.
    """
    select = getattr(importlib.import_module(task_ref.partition(":")[0]), "model_selection", None)
    if not callable(select):
        if os.environ.get(MODEL_ENV):
            raise EvalError("model variable is set, but the task module has no model_selection()", variable=MODEL_ENV)
        return model, route, ""
    try:
        choice = select()
    except ConfigError as exc:
        raise EvalError("model selection failed", reason=describe(exc)) from exc
    if choice.fell_back:
        raise EvalError("model fell back; the eval measures only the model it was asked for", reason=choice.reason)
    for flag, given, code in (("--model", model, choice.name), ("--route", route, choice.route)):
        if given not in (NOT_SET, code):
            raise EvalError("flag differs from the selected value", flag=flag, given=given, selected=code)
    return choice.name, choice.route, "" if choice.default else results_slug(choice.name)


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="python -m caseshared.evals.run", description=__doc__)
    ap.add_argument("--app", required=True)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--task", required=True, help="module:function, an async function of one Case")
    ap.add_argument("--baseline", help="module:function, the rules-only or keyword task")
    ap.add_argument("--scorer", help="module:function returning CaseScore; default exact_match")
    ap.add_argument("--notes", help="module:function of (report, cases) returning the app's run note lines")
    ap.add_argument("--warm-up", action="store_true", help="run one model call before the scored runs and time it")
    ap.add_argument("--model", default=NOT_SET, help="only a check: the task module's model_selection() decides")
    ap.add_argument("--route", default=NOT_SET, help="only a check, like --model")
    ap.add_argument("--prompt-version", default=NOT_SET, help="only when the task module has no PROMPT_VERSION")
    ap.add_argument("--command", help="entry point line to record in the report; default: this python call")
    ap.add_argument("--root", type=Path, default=Path.cwd())
    return ap


def build_plan(args: argparse.Namespace, argv: list[str], now: datetime, timer: Timer) -> EvalPlan:
    task = cast(Task, load_callable(args.task))
    model, route, slug = model_label(args.task, args.model, args.route)
    info = RunInfo(
        app=args.app,
        date=now,
        model=model,
        route=route,
        prompt_version=prompt_version(args.task, args.prompt_version),
        command=args.command or shlex.join(["python", "-m", "caseshared.evals.run", *argv]),
        runs=args.runs,
    )
    return EvalPlan(
        eval_dir=args.root / args.app / "eval",
        info=info,
        task=task,
        scorer=cast(Scorer, load_callable(args.scorer)) if args.scorer else exact_match,
        baseline=cast(Task, load_callable(args.baseline)) if args.baseline else None,
        timer=timer,
        notes=cast(NotesFn, load_callable(args.notes)) if args.notes else None,
        warm_up=args.warm_up,
        results_slug=slug,
    )


def main(argv: list[str] | None = None, now: datetime | None = None, timer: Timer = time.perf_counter) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    args = _parser().parse_args(raw)
    try:
        if args.runs < 1:
            raise EvalError("--runs must be 1 or more", got=args.runs)
        plan = build_plan(args, raw, now or datetime.now(UTC), timer)
        report = asyncio.run(run_eval(plan))
    except EvalError as exc:
        print(f"eval: {describe(exc)}", file=sys.stderr)
        return 2
    failed = [v.metric for v in report.verdicts if v.status in {"FAIL", "NO DATA"}]
    model = report.model
    print(f"eval: {args.app}: {model.cases_all_pass} of {len(model.case_ids)} cases pass in all {args.runs} runs")
    written = args.root / args.app / "eval" / report.results_file
    sample = is_sample_run(load_cases(plan.eval_dir).cases)
    data = summary(report, call_rows([report.model]), args.root, sample=sample, default=not plan.results_slug)
    write_summary(plan.eval_dir, summary_name(sample, plan.results_slug), data)
    print(f"eval: wrote {written}; failed thresholds: {', '.join(failed) or 'none'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
