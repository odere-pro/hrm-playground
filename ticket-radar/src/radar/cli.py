"""Entry point: `python -m radar replay <stream.jsonl>`. Prints one JSON object with ids and codes only."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from radar import wiring

EXIT_OK = 0
EXIT_NOT_BUILT = 3


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="radar", description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    rp = sub.add_parser("replay", help="replay a synthetic ticket stream")
    rp.add_argument("stream", type=Path)
    return ap


def main(argv: Sequence[str] | None = None, deps: wiring.Deps | None = None) -> int:
    """Run the CLI. Tests pass ``deps`` to use fakes; production leaves it out."""
    args = _parser().parse_args(argv)
    result = wiring.replay(args.stream, deps)
    print(json.dumps(result, sort_keys=True))
    return EXIT_NOT_BUILT if result.get("error_code") == wiring.NOT_BUILT else EXIT_OK
