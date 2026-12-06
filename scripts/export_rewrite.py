"""Rewrite a staged export so it runs alone: one app, and regkit vendored at `vendor/regkit-claude-marketplace`.

Usage: python scripts/export_rewrite.py --dest DIR --app referral-check
"""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path

APPS = {"referral-check": "refcheck", "ticket-radar": "radar"}
VENDOR = "vendor/regkit-claude-marketplace"
VENDOR_PATHS = {"pyproject.toml": VENDOR, "shared/pyproject.toml": f"../{VENDOR}"}
REGKIT_SOURCE = re.compile(r"^regkit\s*=\s*\{[^}]*\}$", flags=re.M)
TOML_FILES = ("pyproject.toml", "shared/pyproject.toml", "regkit.toml")


def _drop_items(text: str, names: list[str]) -> str:
    """Remove quoted list items and `name = {...}` source lines for the given names."""
    for name in names:
        item = re.escape(f'"{name}"')
        text = re.sub(rf",\s*{item}(?=\s*[,\]])", "", text)
        text = re.sub(rf"{item}\s*,\s*", "", text)
        text = re.sub(rf"^{re.escape(name)}\s*=\s*\{{[^}}]*\}}\n", "", text, flags=re.M)
    return text


def rewrite_toml(rel: str, text: str, app: str) -> str:
    """Drop the other app from a TOML file and point regkit at the vendored copy."""
    other = next(a for a in APPS if a != app)
    text = _drop_items(text, [other, f"{other}/src", APPS[other]])
    if rel in VENDOR_PATHS:
        source = f'regkit = {{ path = "{VENDOR_PATHS[rel]}", editable = true }}'
        text = REGKIT_SOURCE.sub(source, text, count=1)
    if rel == "regkit.toml":
        text = re.sub(r"^skip = \[", 'skip = ["vendor", ', text, count=1, flags=re.M)
    tomllib.loads(text)
    return text


def rewrite_makefile(text: str, app: str) -> str:
    """Drop Makefile recipe lines that run a target for the other app only. Help text stays."""
    other = next(a for a in APPS if a != app)
    lines = text.splitlines(keepends=True)
    return "".join(line for line in lines if not (line.startswith("\t") and f"APP={other}" in line))


def rewrite(dest: Path, app: str) -> list[str]:
    """Rewrite the staged copy in place. Returns the files changed."""
    changed: list[str] = []
    for rel in (*TOML_FILES, "Makefile"):
        path = dest / rel
        if not path.is_file():
            continue
        old = path.read_text(encoding="utf-8")
        new = rewrite_makefile(old, app) if rel == "Makefile" else rewrite_toml(rel, old, app)
        if new != old:
            path.write_text(new, encoding="utf-8")
            changed.append(rel)
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--app", choices=sorted(APPS), required=True)
    args = parser.parse_args(argv)
    changed = rewrite(args.dest, args.app)
    print(f"export_rewrite: {len(changed)} files changed: {', '.join(changed)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
