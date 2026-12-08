"""Realism profile check: make profile-check APP=<app>.

Reads <app>/data/profile.yaml, the rules in <app>/data/text_rules.yaml, and the bundles in <app>/data/synthetic/ and
those that <app>/eval/cases.yaml lists (the eval set). When <app>/data/synthetic/realism/ holds bundles, that realism
set decides coverage, and each row also shows the eval-set measure.
Code measures them (scripts/profile_measure.py). It prints one row per profile field (covered or not covered)
and one coverage number. It does not use eval tags.
A field with no source, no owner, or no [Assumption] mark while O-4 is open is a finding.
Exit 0 when clean and all fields are covered, 1 on a finding or a field not covered, 2 on a missing or bad file.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import yaml

from scripts import profile_measure

EXIT_OK, EXIT_FINDING, EXIT_ERROR = 0, 1, 2
MARK = "[Assumption]"
O4_OPEN = "open"

Field = dict[str, Any]


def load(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} is not a mapping")
    return data


def findings(fields: list[Field], o4: str) -> list[str]:
    found: list[str] = []
    for item in fields:
        name = str(item.get("name", "?"))
        if not str(item.get("source") or "").strip():
            found.append(f"{name}: no source")
        if not str(item.get("owner") or "").strip():
            found.append(f"{name}: no owner")
        if o4 == O4_OPEN and item.get("mark") != MARK:
            found.append(f"{name}: no {MARK} mark")
    return found


def rows(
    fields: list[Field], samples: list[profile_measure.Sample], rules: profile_measure.Rules
) -> list[tuple[str, bool, str]]:
    table = []
    for item in fields:
        name = str(item["name"])
        measure = profile_measure.MEASURES.get(name)
        covered, detail = measure(samples, rules, item.get("value")) if measure else (False, "no measure")
        table.append((name, covered, detail))
    return table


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check the realism profile against the synthetic bundles and the eval cases (cases.yaml)."
    )
    parser.add_argument("--app", required=True)
    return parser.parse_args(argv)


def main(argv: Sequence[str], *, root: Path) -> int:
    args = parse(argv)
    app_dir = root / args.app
    try:
        profile = load(app_dir / "data" / "profile.yaml")
        rules = profile_measure.load_rules(app_dir / "data" / "text_rules.yaml")
        fields = list(profile["fields"])
        sets = profile_measure.collect_sets(app_dir)
        decider = sets["realism"] or sets["eval"]
        table = rows(fields, decider, rules)
        eval_table = rows(fields, sets["eval"], rules) if sets["realism"] else []
    except (OSError, ValueError, KeyError, TypeError, StopIteration, yaml.YAMLError) as error:
        print(f"profile-check: cannot read profile, rules or bundles: {type(error).__name__}", file=sys.stderr)
        return EXIT_ERROR
    eval_details = {name: detail for name, _, detail in eval_table}
    for name, covered, detail in table:
        extra = f"  eval set: {eval_details[name]}" if name in eval_details else ""
        print(f"{name:<20} {'covered' if covered else 'not covered':<12} {detail}{extra}")
    covered_count = sum(1 for _, covered, _ in table if covered)
    scope = " (realism set)" if sets["realism"] else ""
    print(f"coverage: {covered_count} of {len(table)}{scope}")
    found = findings(fields, str(profile.get("o4", O4_OPEN)))
    for line in found:
        print(f"finding: {line}")
    return EXIT_FINDING if found or covered_count < len(table) else EXIT_OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], root=Path.cwd()))
