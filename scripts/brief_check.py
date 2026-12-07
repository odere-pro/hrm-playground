"""Brief check: SHA-256 against the stored hash, and counts of hidden-content markers. Prints names and counts only."""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zipfile
from collections import Counter
from collections.abc import Mapping
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_CHECK = ROOT / "spec" / "00-brief" / "7-source-check.md"
STORED_HASH = re.compile(r"^\|\s*SHA-256\s*\|\s*`([0-9a-f]{64})`\s*\|", re.MULTILINE)
SWITCH_OFF = re.compile(r'w:val="(?:0|false|off)"')
EXIT_FINDING = 1
EXIT_UNREADABLE = 2

XML_TAGS = {
    "w:vanish": re.compile(r"<w:vanish\b[^>]*>"),
    "webHidden": re.compile(r"<w:webHidden\b[^>]*>"),
    "w:ins": re.compile(r"<w:ins\b[^>]*>"),
    "w:del": re.compile(r"<w:del\b[^>]*>"),
}
SWITCHES = {"w:vanish", "webHidden"}
EXTERNAL_LINK = re.compile(r"""TargetMode\s*=\s*["']External["']""")


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stored_hash(source_check: Path) -> str | None:
    match = STORED_HASH.search(source_check.read_text(encoding="utf-8"))
    return match.group(1) if match else None


def _count_tags(xml: str) -> Counter[str]:
    counts: Counter[str] = Counter()
    for name, pattern in XML_TAGS.items():
        tags = pattern.findall(xml)
        if name in SWITCHES:
            tags = [tag for tag in tags if not SWITCH_OFF.search(tag)]
        counts[name] += len(tags)
    return counts


def _count_part(name: str, xml: str) -> Counter[str]:
    counts: Counter[str] = Counter()
    if name.startswith("word/comments"):
        counts["comments"] += 1
    if "vbaProject" in name:
        counts["vbaProject"] += 1
    if name.endswith(".rels"):
        counts["TargetMode=External"] += len(EXTERNAL_LINK.findall(xml))
    if name.startswith("word/") and name.endswith(".xml"):
        counts.update(_count_tags(xml))
    return counts


def scan(docx: Path) -> Mapping[str, int]:
    totals: Counter[str] = Counter()
    with zipfile.ZipFile(docx) as package:
        for name in package.namelist():
            xml = package.read(name).decode("utf-8", errors="ignore") if name.endswith((".xml", ".rels")) else ""
            totals.update(_count_part(name, xml))
    return {name: count for name, count in sorted(totals.items()) if count > 0}


def report(digest: str, expected: str | None, markers: Mapping[str, int]) -> list[str]:
    status = "none stored" if expected is None else "match" if expected == digest else "MISMATCH"
    lines = [f"sha256: {digest}", f"hash: {status}", f"markers: {len(markers)}"]
    lines.extend(f"marker {name}: {count}" for name, count in markers.items())
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("docx", type=Path)
    ap.add_argument("--source-check", type=Path, default=SOURCE_CHECK)
    args = ap.parse_args(argv)
    try:
        digest = file_hash(args.docx)
        markers = scan(args.docx)
        expected = stored_hash(args.source_check)
    except (OSError, zipfile.BadZipFile) as error:
        print(f"brief: error {EXIT_UNREADABLE}: cannot read input ({type(error).__name__})")
        return EXIT_UNREADABLE
    print("\n".join(report(digest, expected, markers)))
    return 0 if expected == digest and not markers else EXIT_FINDING


if __name__ == "__main__":
    sys.exit(main())
