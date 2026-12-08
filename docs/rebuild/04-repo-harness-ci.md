# Stage 4: Repo, harness, work log, CI

**Bottom line:** one pod makes the GitHub repo and the harness from the kit. Then 2 pods add CI and the time logger at the same time. A last card pushes `main` and sets the branch rule. From stage 5 on, every card is a PR.

| Field | Value |
|---|---|
| Goal | A public repo where each later card runs through one gate, in CI and on the laptop |
| Input | The local repo of stages 1 to 3; `.claude/settings.json` from stage 0; [github.md](github.md) |
| Output | `pyproject.toml`, `uv.lock`, `Makefile`, `devkit.toml`, `AGENTS.md`, `.gitignore`, `README.md`, `scripts/timelog.py`, `.github/workflows/ci.yml`, `.github/pull_request_template.md`, the branch rule on `main` |
| Pods | 1, then 2, then 1 |
| Box | 20 min (expected), preparation |
| PRs | No. Local signed commits. Card S4-protect pushes `main` and turns on the branch rule |
| Next stage reads | `AGENTS.md`, `devkit.toml`, `Makefile` |

## Cards

| Card | Kind | Files | Deps |
|---|---|---|---|
| S4-repo | code | `pyproject.toml`, `uv.lock`, `Makefile`, `devkit.toml`, `AGENTS.md`, `.gitignore`, `README.md`, `.claude/settings.json`, `src/refgap/__init__.py`, `tests/test_placeholder.py` | |
| S4-time | code | `scripts/timelog.py`, `scripts/test_timelog.py`, `docs/timetable.md` | S4-repo |
| S4-ci | code | `.github/workflows/ci.yml`, `.github/pull_request_template.md` | S4-repo |
| S4-protect | doc | `docs/github-setup.md` | S4-time, S4-ci |

## S4-repo: the harness from the kit

1. `pyproject.toml`: Python 3.12, uv. Pin `pydantic-ai-slim[openai]==2.77.0`, `pydantic-evals==2.77.0`, `fhir.resources==8.4.0`, `opentelemetry-sdk==1.45.3`. Dev tools: ruff, mypy (strict), pytest, pytest-cov, pytest-socket. Add the kit from Git at tag `v0.3.0`: `agentic-dev-kit @ git+https://github.com/odere-pro/agentic-dev-kit@v0.3.0`.
2. `devkit.toml`: `[project] apps = ["."]`, `[lints] ste_level = 1`, `[slice] max_lines = 300`. Read the "Settings" table of the kit README for the keys.
3. `Makefile`: the gate calls the kit lints, never a copy. When a module flag is unknown, run the module with `--help`. Do not invent flags.
   - Build and test: `setup`, `fmt`, `lint`, `type`, `test`, `test-fast`, `check`.
   - Lints: `lint-code`, `lint-tests`, `lint-style`, `pii-scan`, `secrets`, `docs`, `slice-check`, `mutation`.
   - Rules and eval: `route`, `regcheck`, `verify`, `eval`, `label-check`, `ai-inventory`.
   - Work log: `worklog-start`, `worklog-add`, `worklog-status`, `worklog`.
4. `check` runs `lint`, `lint-code`, `lint-tests`, `lint-style`, `type`, `test`, `pii-scan`, `secrets`, `docs` and `regcheck REG=all`.
5. `AGENTS.md`: the 10 hard rules of the first build, in STE.
   - Synthetic data only. One model door. Code before model. No content in logs.
   - Declared regulations. Traced requirements. Deterministic tests. Small modules.
   - Git rules for PRs. Never read `.env`.
6. `.gitignore`: `.env`, `inputs/`, `out/`, `*.docx`, `.venv`, caches.
7. `README.md`: what the tool does, the intended purpose, "all data is synthetic", how to run `make check`.
8. `.claude/settings.json`: keep the stage 0 file. Check it with `claude plugin list`.
9. Run `make route` and compare the result with `spec/regulations.yaml` of stage 3. Report each difference in the card summary.

## S4-time: the time logger

The time logger is project code. It is the one harness part that does not come from the kit.

- `uv run python scripts/timelog.py stage-start --stage N`, `stage-end --stage N`, `card-end --card ID`.
- Each call adds one row to `docs/timetable.md` and prints one JSON line: `timestamp` (UTC, ISO 8601) and `clock_minutes` (minutes since `make worklog-start`, or `null` before it).
- Code takes the time from the system clock in UTC. A model never writes a time.
- Copy the timestamps of stages 1 to 3 from `PROGRESS.md` into the table.
- Tests use a fixed clock. They cover the empty table, a missing clock start and a stage end with no start.

## S4-ci: CI and the PR template

Write both files as [github.md](github.md) says. CI runs `make check` with the fake model only. A second job runs the PII scan and `gitleaks`.

## S4-protect: push and protect

1. Create the repo: `gh repo create odere-pro/referral-gap-check --public --source . --remote origin`.
2. Run the public-repo checks of [github.md](github.md). Then push `main`.
3. Set the branch rule of [github.md](github.md) with `gh api`.
4. `docs/github-setup.md` records the commands and their exit codes. No token, no output with an account detail.

## Acceptance commands

```bash
make check
claude plugin list
uv run python scripts/timelog.py stage-end --stage 4
git ls-files | grep -ciE '\.docx$|(^|/)\.env$'
shasum -a 256 ~/.claude/settings.json | diff - ~/Git/cleanroom-inputs/user-scope.sha256
```

## Done when

- `make check` exits 0 on the laptop and in CI on `main`.
- `claude plugin list` shows the 7 kit plugins at project scope: `pii-guard`, `reg-check`, `house-rules`, `eval-kit`, `work-log`, `gateway-guard`, `team-build`.
- The user-scope settings hash equals the stage 0 hash. Nothing in `~/.claude/agents` or `~/.claude/skills` changed.
- `git ls-files` lists no `.docx` and no `.env`.
- `gh api repos/odere-pro/referral-gap-check/branches/main/protection` shows the rule.
