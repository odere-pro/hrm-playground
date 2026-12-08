"""Command line entry: `python -m refcheck check <bundle.json>` prints one JSON result."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from caseshared.errors import describe
from caseshared.gateway.select import SelectionError
from refcheck.contracts import CheckError
from refcheck.schema import SCHEMA_PATH, write_schema
from refcheck.wiring import Deps, check_bundle

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_ERROR = 3


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="refcheck", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check one FHIR R4 bundle file")
    check.add_argument("bundle", type=Path)
    schema = commands.add_parser("schema", help="write the JSON schema of the check output")
    schema.add_argument("--out", type=Path, default=SCHEMA_PATH)
    return parser


def main(argv: Sequence[str] | None = None, deps: Deps | None = None) -> int:
    """Run the CLI. Tests pass ``deps`` to use fakes; production leaves it out."""
    args = _parser().parse_args(argv)
    if args.command == "schema":
        write_schema(args.out)
        print(f"schema written: {args.out}")
        return EXIT_OK
    try:
        result = check_bundle(args.bundle, deps)
    except SelectionError as exc:
        print(f"model: {describe(exc)}", file=sys.stderr)
        return EXIT_USAGE
    print(result.model_dump_json())
    return EXIT_ERROR if isinstance(result, CheckError) else EXIT_OK
