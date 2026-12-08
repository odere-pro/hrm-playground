# AGENTS.md: scripts

Repo tooling that is specific to this case. The `agentic-dev-kit` plugins hold the shared checks, lints, the evidence tools and the work log.

Public names: `check_docs`, `doctor`, `brief_check`, `ux_pack`, `profile_check`, `profile_measure`.

## Rules

- **Run as modules:** `uv run python -m scripts.<name>`, so imports work.
- **Print places and counts,** never data values.
- **Exit 1 on a finding,** 0 when clean, so `make check` can gate on it.
- **Each script has a test** in `test_scripts.py`, or in its own `test_<name>.py`.
- **Do not add a copy of a plugin tool here.** Change the plugin in `agentic-dev-kit` instead.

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
| `devkit_privacy.scan` | `pii-guard` | `pii-scan` |
| `devkit_regcheck` | `reg-check` | `regcheck` |
| `devkit_lints.lint_tests`, `lint_code`, `lint_style`, `skill_lint` | `house-rules` | `lint-tests`, `lint-code`, `lint-style`, `skills-lint` |
| `devkit_lints.slice_check`, `evidence`, `intent`, `mutation`, `red_green` | `house-rules` | `slice-check`, `evidence`, `test-intent`, `mutate`, `test-fast RECORD=1` |
| `devkit_regcheck.ai_inventory` | `reg-check` | `ai-inventory` |
| `devkit_worklog` (`devkit-worklog`, `acceptance`, `approve`) | `work-log` | `worklog*`, `verify`, `approve` |
| `ux_pack.py` | `ux-pack` | writes `<app>/data/synthetic/ux/`: one result file per UI state plus `index.md`; built from the output contract, no model; refuses a folder outside `data/synthetic`; same seed, same bytes |
| `profile_check.py` | `profile-check` | `<app>/data/profile.yaml`: 6 production-data limits; code measures the bundles with `<app>/data/text_rules.yaml` (via `profile_measure.py`), a row per field (covered or not), one coverage number; exits 1 on a field not covered, or a field with no source, no owner, or no `[Assumption]` mark while O-4 is open |
