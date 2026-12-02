"""Markdown checks: relative links resolve, code fences close. Prints path:line: message."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from regkit_config import apps

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
SKIP = {".venv", ".git", "node_modules", "out", "tmp", ".pytest_cache", "vendor"}
CANDIDATE_APPS = ("referral-check", "ticket-radar")


def _absent_app(target: Path, root: Path, present: set[str]) -> bool:
    """True when a link points into a candidate app that this copy leaves out, as in a one-app export."""
    try:
        top = target.resolve().relative_to(root.resolve()).parts[0]
    except (ValueError, IndexError):
        return False
    return top in CANDIDATE_APPS and top not in present


def md_files(root: Path) -> list[Path]:
    return [p for p in root.rglob("*.md") if not SKIP & set(p.relative_to(root).parts)]


def check_file(path: Path, root: Path) -> list[str]:
    problems = []
    present = set(apps(root)) if (root / "regkit.toml").is_file() else set(CANDIDATE_APPS)
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(root)
    if text.count("```") % 2:
        problems.append(f"{rel}:1: unclosed code fence")
    in_fence = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for target in LINK.findall(line):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            file_part = target.split("#")[0]
            linked = path.parent / file_part
            if file_part and not linked.exists() and not _absent_app(linked, root, present):
                problems.append(f"{rel}:{n}: broken link {target}")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    problems = [p for f in md_files(args.root) for p in check_file(f, args.root)]
    print("\n".join(problems) if problems else "", end="\n" if problems else "")
    print(f"docs: {len(problems)} problems in {len(md_files(args.root))} files")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
