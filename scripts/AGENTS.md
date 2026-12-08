# AGENTS.md: scripts

Repo tooling that is specific to this case. The regkit plugins hold the shared checks, lints and the work log.

Public names: `check_docs`, `doctor`, `brief_check`, `ai_inventory`, `slice_check`, `changed_files`, `test_intent`, `red_green`, `import_rules`, `mutation`, `ux_pack`, `profile_check`, `profile_measure`.

## Rules

- **Run as modules:** `uv run python -m scripts.<name>`, so imports work.
- **Print places and counts,** never data values.
- **Exit 1 on a finding,** 0 when clean, so `make check` can gate on it.
- **Each script has a test** in `test_scripts.py`, or in its own `test_<name>.py`.
- **Do not add a copy of a plugin tool here.** Change the plugin in `regkit-claude-marketplace` instead.

## Files

| Script | Make target | Checks |
|---|---|---|
| `check_docs.py` | `docs` | links and code fences |
| `doctor.py` | `doctor` | tools, local model, router key and audit key present |
| `brief_check.py` | `brief` | brief docx hash and hidden-content markers |
| `ai_inventory.py` | `ai-inventory` | roles have owners, gateway call sites, no model call outside the gateway, `docs/ai-inventory.md` current |
| `slice_check.py` | `slice-check` | added production lines and requirement IDs of the diff stay inside `regkit.toml` `[slice]`; `REPORT=1` prints counts and exits 0 |
| `verify_acceptance.py` | `verify` | requirement trace plus approval of each intent in `<app>/spec/acceptance.yaml`; status `intent not approved`; `STRICT=1` exits 1 for a Must in that state, and is not in `make check` |
| `approve.py` | `approve` | a person approves the intent in `<app>/spec/acceptance.yaml`, one requirement at a time: a = approve, n = not approved, s = skip, q = quit; it lists the IDs not approved at the end; `ALL=1` asks again about each one, and n clears an approval; refuses with exit 3 when no terminal is open, so an agent cannot approve |
| `changed_files.py` | – | the one changed-file reader: tracked diff against the merge base plus untracked files git does not ignore |
| `test_intent.py` | `test-intent` | writes `<app>/docs/test-intent.md`: per Must, the criteria, the tests with its ID, the entry point and the asserts; flags a call count and a private helper |
| `red_green.py` | `test-fast RECORD=1` | pytest plugin; writes `out/red-green.jsonl` (test id, requirement ID, last two different results, two time stamps); reads as `red then green` or `no red run`; clock is injected |
| `import_rules.py` | – | loads the `regkit.toml` `[imports]` keys (`provider_pattern`, `models_allowlist`, `http_client_pattern`, `http_call_pattern`, `http_client_exempt_paths`); to move to the marketplace (see `docs/marketplace-map.md`) |
| `mutation.py` | `mutate` | opt-in, not in `check`: runs mutmut on `merge/`, `validate/`, `rules/` of an app, writes `<app>/docs/mutation.md` (score, date, one line per survivor); exit 1 below `regkit.toml` `[mutation]` threshold, target is reported only |
| `export.sh` | `export` | one app zip, PII-scanned |

## Tools from the plugins

| Module | Plugin | Make target |
|---|---|---|
| `regkit_privacy.scan` | `pii-guard` | `pii-scan` |
| `regkit_regcheck` | `reg-check` | `regcheck` |
| `regkit_lints.lint_tests`, `lint_code`, `lint_style`, `skill_lint` | `house-rules` | `lint-tests`, `lint-code`, `lint-style`, `skills-lint` |
| `regkit-worklog` | `work-log` | `worklog*`, `verify` |
| `ux_pack.py` | `ux-pack` | writes `<app>/data/synthetic/ux/`: one result file per UI state plus `index.md`; built from the output contract, no model; refuses a folder outside `data/synthetic`; same seed, same bytes |
| `profile_check.py` | `profile-check` | `<app>/data/profile.yaml`: 6 production-data limits; code measures the bundles with `<app>/data/text_rules.yaml` (via `profile_measure.py`), a row per field (covered or not), one coverage number; exits 1 on a field not covered, or a field with no source, no owner, or no `[Assumption]` mark while O-4 is open |
