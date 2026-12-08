"""UX data pack: one synthetic check output for each UI state, written under `<app>/data/synthetic/ux/`.

Pure code. No model, no gateway and no network: each file is built from the output contract of `refcheck.contracts`.
The seed only picks between fixed synthetic phrases, so the same seed gives the same bytes. Prints paths and counts.
Exit 0 when written, 2 when the output folder is not inside a `data/synthetic` folder.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from refcheck.audit_line import MISSING_KEY
from refcheck.contracts import CheckError, CheckResult, Finding, Source, Status, Versions
from refcheck.extract.call import PROMPT_VERSION
from refcheck.fhir.bundle import BAD_BUNDLE
from refcheck.rules.checklist import BAD_CHECKLIST

EXIT_OK, EXIT_BAD_FOLDER = 0, 2
DEFAULT_SEED = 7
SPECIALTY = "cardiology"
RULES_VERSION = "cardiology-v1"
FAKE_MODEL = "fake-model"
SYNTHETIC_PARTS = ("data", "synthetic")
INDEX_NAME = "index.md"
QUOTES = ("synthetic quote one", "synthetic quote two", "synthetic quote three")
ELEMENTS = ("clinical_question", "current_medication", "ecg", "recent_labs")


@dataclass(frozen=True)
class UxState:
    """One UI state: its file stem, the group it belongs to and what the page shows."""

    name: str
    group: str
    shows: str
    build: Callable[[str, random.Random], CheckResult | CheckError]


def _finding(element: str, status: Status, source: Source, rng: random.Random, with_quote: bool = False) -> Finding:
    quote = rng.choice(QUOTES) if with_quote else None
    hint = "1 matching record item" if status == "conflict" else None
    return Finding(element=element, status=status, source=source, evidence=quote, ehr_hint=hint)


def _result(name: str, findings: tuple[Finding, ...], *, complete: bool, degraded: bool = False) -> CheckResult:
    model = None if degraded else FAKE_MODEL
    return CheckResult(
        referral_id=f"ux-{name}",
        specialty=SPECIALTY,
        complete=complete,
        degraded=degraded,
        findings=findings,
        versions=Versions(rules=RULES_VERSION, prompt=PROMPT_VERSION, model=model),
    )


def _with_status(status: Status, source: Source, quoted: bool) -> Callable[[str, random.Random], CheckResult]:
    def build(name: str, rng: random.Random) -> CheckResult:
        main = _finding(ELEMENTS[0], status, source, rng, with_quote=quoted)
        rest = tuple(_finding(element, "present", "rule", rng) for element in ELEMENTS[1:])
        return _result(name, (main, *rest), complete=status in ("present", "stated_absent"))

    return build


def _degraded(name: str, rng: random.Random) -> CheckResult:
    findings = tuple(_finding(element, "unclear", "rule", rng) for element in ELEMENTS)
    return _result(name, findings, complete=False, degraded=True)


def _error(code: str) -> Callable[[str, random.Random], CheckError]:
    def build(name: str, rng: random.Random) -> CheckError:
        return CheckError(error_code=code)

    return build


def _all_present(name: str, rng: random.Random) -> CheckResult:
    findings = tuple(_finding(element, "present", "ai", rng, with_quote=True) for element in ELEMENTS)
    return _result(name, findings, complete=True)


def _mixed(name: str, rng: random.Random) -> CheckResult:
    findings = (
        _finding(ELEMENTS[0], "missing", "rule", rng),
        _finding(ELEMENTS[1], "conflict", "ehr", rng, with_quote=True),
        _finding(ELEMENTS[2], "unclear", "ai", rng, with_quote=True),
        _finding(ELEMENTS[3], "outdated", "ehr", rng),
    )
    return _result(name, findings, complete=False)


STATES: tuple[UxState, ...] = (
    UxState("ok-complete", "ok", "No finding to act on", _all_present),
    UxState("ok-mixed", "ok", "Four findings with four statuses", _mixed),
    UxState("status-missing", "status", "One missing element", _with_status("missing", "rule", False)),
    UxState("status-unclear", "status", "One unclear element", _with_status("unclear", "ai", True)),
    UxState("status-conflict", "status", "Text and record disagree", _with_status("conflict", "ehr", True)),
    UxState("status-outdated", "status", "The record is too old", _with_status("outdated", "ehr", False)),
    UxState("status-present", "status", "One element found", _with_status("present", "ai", True)),
    UxState("status-stated-absent", "status", "The text says it is absent", _with_status("stated_absent", "ai", True)),
    UxState("degraded-model-down", "degraded", "Rules-only result, model down", _degraded),
    UxState("degraded-model-slow", "degraded", "Rules-only result, model over 10 s", _degraded),
    UxState("degraded-pii-refused", "degraded", "Rules-only result, gateway refused PII", _degraded),
    UxState("error-bad-bundle", "error", "The bundle file is not valid", _error(BAD_BUNDLE)),
    UxState("error-bad-checklist", "error", "The checklist file is not valid", _error(BAD_CHECKLIST)),
    UxState("error-audit-key-missing", "error", "The audit key is not set", _error(MISSING_KEY)),
)


def render_file(state: UxState, seed: int) -> str:
    """The stable JSON text of one state: sorted keys, 2-space indent, one final newline."""
    rng = random.Random(f"{seed}:{state.name}")  # noqa: S311
    payload: Any = state.build(state.name, rng).model_dump(mode="json")
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def render_index(states: Sequence[UxState]) -> str:
    """The index page: one table row for each file in the pack."""
    rows = [f"| `{state.name}.json` | {state.group} | {state.shows} |" for state in states]
    head = ["# UX data pack", "", "Each file is one UI state. All data is synthetic.", ""]
    table = ["| File | Group | The page shows |", "|---|---|---|"]
    return "\n".join([*head, *table, *rows]) + "\n"


def default_out_dir(app: str) -> Path:
    """The pack folder of an app."""
    return Path(app) / "data" / "synthetic" / "ux"


def inside_synthetic(out_dir: Path) -> bool:
    """True when ``out_dir`` sits under a `data/synthetic` folder (hard rule 1)."""
    parts = out_dir.resolve().parts
    return any(parts[i : i + len(SYNTHETIC_PARTS)] == SYNTHETIC_PARTS for i in range(len(parts)))


def write_pack(out_dir: Path, seed: int = DEFAULT_SEED) -> list[Path]:
    """Write one file for each state plus the index, remove stale pack files, return the paths written."""
    out_dir.mkdir(parents=True, exist_ok=True)
    wanted = {f"{state.name}.json" for state in STATES}
    for stale in out_dir.glob("*.json"):
        if stale.name not in wanted:
            stale.unlink()
    paths = []
    for state in STATES:
        path = out_dir / f"{state.name}.json"
        path.write_text(render_file(state, seed), encoding="utf-8")
        paths.append(path)
    index = out_dir / INDEX_NAME
    index.write_text(render_index(STATES), encoding="utf-8")
    return [*paths, index]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ux_pack", description=__doc__)
    parser.add_argument("--app", default="referral-check")
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args(argv)
    out_dir = args.out_dir if args.out_dir is not None else default_out_dir(args.app)
    if not inside_synthetic(out_dir):
        print(f"ux-pack: refused, {out_dir} is not inside a data/synthetic folder")
        return EXIT_BAD_FOLDER
    paths = write_pack(out_dir, args.seed)
    print(f"ux-pack: {len(paths)} files in {out_dir}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
