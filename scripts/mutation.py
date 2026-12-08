"""Mutation score gate for the decision code of one app (opt-in, not in make check).

Runs mutmut in the app folder (config: `[tool.mutmut]` in `<app>/pyproject.toml`), reads the counts and the
survivors, writes `<app>/docs/mutation.md`, and compares the score with `regkit.toml` `[mutation]`.
Exit 0 at or over `threshold`, 1 below it, 2 on a bad config or a failed run. `target` is reported only.
Offline: mutmut runs the local tests. Prints counts and mutant names, never data values.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

EXIT_OK, EXIT_BELOW, EXIT_ERROR = 0, 1, 2
STAGE = Path("out/mutate")
STATS_NAME = "mutmut-cicd-stats.json"
SURVIVED_SUFFIX = ": survived"
COUNTED = ("killed", "survived", "suspicious", "timeout", "no_tests")

Runner = Callable[[list[str], Path], str]


class MutationError(Exception):
    """The config, the app folder or the mutmut run is not usable."""


@dataclass(frozen=True)
class Thresholds:
    threshold: float
    target: float


@dataclass(frozen=True)
class Outcome:
    killed: int
    total: int
    survivors: list[str]

    @property
    def score(self) -> float:
        return 100.0 if self.total == 0 else 100.0 * self.killed / self.total


def load_thresholds(root: Path) -> Thresholds:
    try:
        section = tomllib.loads((root / "regkit.toml").read_text(encoding="utf-8"))["mutation"]
        threshold, target = section["threshold"], section["target"]
    except (OSError, KeyError, tomllib.TOMLDecodeError):
        raise MutationError("regkit.toml needs a [mutation] section with threshold and target") from None
    values = (threshold, target)
    if not all(isinstance(v, int | float) and not isinstance(v, bool) and 0 <= v <= 100 for v in values):
        raise MutationError("regkit.toml [mutation] threshold and target must be numbers from 0 to 100")
    return Thresholds(float(threshold), float(target))


def outcome_from(stats: dict[str, int], survivors: list[str]) -> Outcome:
    total = sum(int(stats.get(key, 0)) for key in COUNTED)
    return Outcome(int(stats.get("killed", 0)), total, sorted(survivors))


def verdict(outcome: Outcome, limits: Thresholds) -> int:
    return EXIT_OK if outcome.score >= limits.threshold else EXIT_BELOW


def changed_lines(diff: str) -> str:
    removed = [ln[1:].strip() for ln in diff.splitlines() if ln.startswith("-") and not ln.startswith("---")]
    added = [ln[1:].strip() for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++")]
    clean = [text.replace("`", "'").replace("|", "/") for text in (" ".join(removed), " ".join(added))]
    return f"`{clean[0]}` became `{clean[1]}`"


def survivor_line(name: str, diff: str) -> str:
    return f"- `{name}`: {changed_lines(diff)}."


def render_report(app: str, outcome: Outcome, limits: Thresholds, today: date, lines: list[str]) -> str:
    head = [
        f"# Mutation test: {app}",
        "",
        f"- Date: {today.isoformat()}",
        f"- Score: {outcome.score:.1f} percent ({outcome.killed} of {outcome.total} mutants killed)",
        f"- Threshold: {limits.threshold:g} percent (the script exits 1 below it)",
        f"- Target: {limits.target:g} percent ({'met' if outcome.score >= limits.target else 'not met'})",
        "- Scope: `merge/`, `validate/`, `rules/`",
        "- Command: `make mutate APP=" + app + "` (opt-in, not in `make check`)",
        "",
        f"## Survivors ({len(outcome.survivors)})",
        "",
    ]
    return "\n".join([*head, *(lines or ["None."]), ""])


def run_mutmut(args: list[str], cwd: Path) -> str:
    done = subprocess.run([sys.executable, "-m", "mutmut", *args], cwd=cwd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise MutationError(f"mutmut {args[0]} failed with exit {done.returncode}")
    return done.stdout


def survivor_names(listing: str) -> list[str]:
    return [ln.strip()[: -len(SURVIVED_SUFFIX)] for ln in listing.splitlines() if ln.strip().endswith(SURVIVED_SUFFIX)]


def collect(app_dir: Path, run: Runner) -> tuple[Outcome, list[str]]:
    run(["run"], app_dir)
    run(["export-cicd-stats"], app_dir)
    names = survivor_names(run(["results"], app_dir))
    lines = [survivor_line(name, run(["show", name], app_dir)) for name in names]
    stats_path = _stats_path(app_dir)
    try:
        stats = json.loads(stats_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise MutationError("mutmut wrote no usable stats file") from None
    return outcome_from(stats, names), sorted(lines)


def _stats_path(app_dir: Path) -> Path:
    return (app_dir / ".." / STAGE / app_dir.name / STATS_NAME).resolve()


def stage(root: Path) -> None:
    (root / STAGE).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / "models.yaml", root / STAGE / "models.yaml")


def mutate(root: Path, app: str, today: date, run: Runner = run_mutmut) -> int:
    app_dir = root / app
    if "[tool.mutmut]" not in _read(app_dir / "pyproject.toml"):
        raise MutationError(f"{app}/pyproject.toml has no [tool.mutmut] section")
    limits = load_thresholds(root)
    stage(root)
    outcome, lines = collect(app_dir, run)
    report = app_dir / "docs" / "mutation.md"
    report.write_text(render_report(app, outcome, limits, today, lines), encoding="utf-8")
    code = verdict(outcome, limits)
    state = "ok" if code == EXIT_OK else "FAIL below threshold"
    print(f"mutate: {app} score={outcome.score:.1f} threshold={limits.threshold:g} target={limits.target:g} {state}")
    print(f"mutate: survivors={len(outcome.survivors)} report={report.relative_to(root)}")
    return code


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        return mutate(args.root, args.app, date.today())
    except MutationError as exc:
        print(f"mutate: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
