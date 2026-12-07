# AGENTS.md: scripts

Repo tooling that is specific to this case. The regkit plugins hold the shared checks, lints and the work log.

Public names: `check_docs`, `doctor`, `brief_check`.

## Rules

- **Run as modules:** `uv run python -m scripts.<name>`, so imports work.
- **Print places and counts,** never data values.
- **Exit 1 on a finding,** 0 when clean, so `make check` can gate on it.
- **Each script has a test** in `test_scripts.py`.
- **Do not add a copy of a plugin tool here.** Change the plugin in `regkit-claude-marketplace` instead.

## Files

| Script | Make target | Checks |
|---|---|---|
| `check_docs.py` | `docs` | links and code fences |
| `doctor.py` | `doctor` | tools, local model, router key and audit key present |
| `brief_check.py` | `brief` | brief docx hash and hidden-content markers |
| `export.sh` | `export` | one app zip, PII-scanned |

## Tools from the plugins

| Module | Plugin | Make target |
|---|---|---|
| `regkit_privacy.scan` | `pii-guard` | `pii-scan` |
| `regkit_regcheck` | `reg-check` | `regcheck` |
| `regkit_lints.lint_tests`, `lint_code`, `lint_style`, `skill_lint` | `house-rules` | `lint-tests`, `lint-code`, `lint-style`, `skills-lint` |
| `regkit-worklog` | `work-log` | `worklog*`, `verify` |
