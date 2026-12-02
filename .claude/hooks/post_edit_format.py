"""PostToolUse (Edit|Write): format the edited Python file with ruff. Silent; never blocks."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from hooklib import ROOT, read_event


def main() -> int:
    try:
        path = Path(str((read_event().get("tool_input") or {}).get("file_path", "")))
    except ValueError:
        return 0
    if path.suffix != ".py" or not path.is_file():
        return 0
    ruff = ROOT / ".venv/bin/ruff"
    if ruff.is_file():
        for args in (["format", "--quiet"], ["check", "--fix", "--quiet", "--exit-zero"]):
            subprocess.run([str(ruff), *args, str(path)], cwd=ROOT, capture_output=True, timeout=8, check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
