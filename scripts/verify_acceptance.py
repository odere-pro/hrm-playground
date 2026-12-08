"""Acceptance status: the requirement trace plus the approval of each acceptance intent.

Runs `regkit-worklog trace`, then changes the status `traced` to `intent not approved` for each ID whose
acceptance entry has no approved_by or no approved_on. With --strict, exit 1 while a Must is in that state.
Prints IDs, counts and statuses, never file content.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import yaml

EXIT_OK, EXIT_UNAPPROVED, EXIT_ERROR = 0, 1, 2
TRACED = "traced"
NOT_APPROVED = "intent not approved"
MUST_PREFIXES = ("R-M", "T-M")
ID_COLUMN, TESTS_COLUMN, STATUS_COLUMN = 0, 2, 4


def acceptance_path(app: str, root: Path) -> Path:
    return root / app / "spec" / "acceptance.yaml"


def load_approved_ids(path: Path) -> set[str]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    entries = raw.get("requirements", [])
    return {
        entry["id"]
        for entry in entries
        if str(entry.get("approved_by") or "").strip() and str(entry.get("approved_on") or "").strip()
    }


def split_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def is_data_row(line: str) -> bool:
    cells = split_row(line)
    return line.startswith("|") and len(cells) > STATUS_COLUMN and cells[ID_COLUMN][:2] in {"R-", "T-"}


def mark_row(line: str, approved: set[str]) -> tuple[str, str | None]:
    cells = split_row(line)
    has_tests = cells[TESTS_COLUMN].isdigit() and int(cells[TESTS_COLUMN]) > 0
    if cells[STATUS_COLUMN] != TRACED or not has_tests or cells[ID_COLUMN] in approved:
        return line, None
    return "| " + " | ".join([*cells[:STATUS_COLUMN], NOT_APPROVED]) + " |", cells[ID_COLUMN]


def apply_intent(trace: str, approved: set[str]) -> tuple[str, list[str]]:
    lines: list[str] = []
    unapproved: list[str] = []
    for line in trace.splitlines():
        if not is_data_row(line):
            lines.append(line)
            continue
        marked, flagged = mark_row(line, approved)
        lines.append(marked)
        if flagged:
            unapproved.append(flagged)
    return "\n".join(lines) + "\n", unapproved


def run_trace(app: str) -> str:
    done = subprocess.run(["regkit-worklog", "trace", "--app", app], capture_output=True, text=True, check=False)
    if done.returncode != 0:
        sys.stderr.write(done.stderr)
        raise SystemExit(EXIT_ERROR)
    return done.stdout


def main(argv: list[str] | None = None, root: Path = Path(".")) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", required=True)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    path = acceptance_path(args.app, root)
    if not path.is_file():
        sys.stderr.write(f"no acceptance file: {path}\n")
        return EXIT_ERROR
    report, unapproved = apply_intent(run_trace(args.app), load_approved_ids(path))
    sys.stdout.write(report)
    musts = [req for req in unapproved if req.startswith(MUST_PREFIXES)]
    sys.stdout.write(f"Intent not approved: {len(unapproved)} (Must: {len(musts)})\n")
    return EXIT_UNAPPROVED if args.strict and musts else EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
