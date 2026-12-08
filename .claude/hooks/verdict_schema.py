import json
import re
from pathlib import Path

EXPLAIN_COUNT = 3
PATH_LINE = re.compile(r"[^\s:]*[A-Za-z/.][^\s:]*:\d+")
SCHEMA_PATTERN = re.compile(r'`(\{"decision".*?\})`')
EXPLAIN_PATTERN = re.compile(r'"explain": \[((?:"[^"]*"(?:, )?)+)\]\}$')


def load_explain_count(reviewer_md: Path) -> int:
    match = SCHEMA_PATTERN.search(reviewer_md.read_text())
    if match is None:
        raise ValueError("verdict schema not found")
    explain = EXPLAIN_PATTERN.search(match.group(1))
    if explain is None:
        raise ValueError("explain field not found in verdict schema")
    return len(re.findall(r'"[^"]*"', explain.group(1)))


def check_verdict(verdict_file: Path, expected: int) -> list[str]:
    verdict = json.loads(verdict_file.read_text())
    items = verdict.get("explain")
    if not isinstance(items, list):
        return ["explain is missing"]
    errors = []
    if len(items) != expected:
        errors.append(f"explain has {len(items)} items, expected {expected}")
    errors.extend(
        f"explain item {i} has no path:line"
        for i, item in enumerate(items, 1)
        if not (isinstance(item, str) and PATH_LINE.search(item))
    )
    return errors
