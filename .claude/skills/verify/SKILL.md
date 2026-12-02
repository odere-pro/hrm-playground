---
name: verify
description: "Prove work before reporting it done: run the right checks for the changed files and report in a fixed shape. Use before saying a task is finished, when a check fails, or when asked if the repo is green."
allowed-tools: Read, Glob, Grep, Bash(make *), Bash(uv run pytest*), Bash(uv run ruff*), Bash(uv run mypy*), Bash(git status*), Bash(git diff*)
---

# verify

## Which check

| Changed | Run |
|---|---|
| `*.py` | `make test-fast`, `make lint-tests`, `make lint`, `make type` |
| `*/spec/*`, `*.md` | `make docs` |
| prompts, models.yaml, data, logs, intended purpose | `make regcheck APP=<app>` and the matching `reg-check:<id>` skill |
| eval cases or thresholds | `/eval-run` |
| anything before a commit | `make check` |

## Report shape

```text
verify: <files changed>
PASS make test-fast (N passed)
FAIL make docs: <path:line message>
Left: <what is not done, or "nothing">
```

Never write "all good" without the command output above it. A change counts as verified only when an outcome test covers it (`make verify APP=<app>` shows `traced`).
