# AGENTS.md: hooks

Five local hooks stay here: the format hook, the stop gate, the gateway guard, the command guard and the approval guard. All PII guards, the house rules and the work-log activity hook come from the `regkit` plugins. Wiring: `.claude/settings.json` (owner-only). Decision: `docs/adr/0004`.

Public names: `read_event`, `block`, `decide`, `changed`, `feature_problems`, `problem_kinds`, `load_config`, `off_allowlist`, `error_marker`, `fail_closed_once`. The allowlist reader and the fail-once logic live in `hooklib.py` only.

## Rules

- **Do not add a PII hook here.** Change the `pii-guard` plugin in the marketplace.
- **The stop gate fails closed:** an internal error blocks one time, with one reason. It never blocks twice in a row.
- **The gateway guard fails closed once:** an error blocks one time; the next error does not. Its block message holds kinds and paths, never the matched text.
- **The command guard fails closed once**, the same way. Its block message holds kinds only: no command text, host or key value. `curl` and `wget` stay in the settings deny rules.
- **The format hook fails open:** it is silent and never blocks.
- **Report kinds and counts, never values.**
- **Each hook has a test** that runs it the way Claude Code does: JSON on stdin.

## Local files

| File | Event | Does |
|---|---|---|
| `post_edit_format.py` | PostToolUse Write/Edit/MultiEdit | Runs ruff format and safe fixes on the edited Python file |
| `stop_gate.py` | Stop | Runs ruff, the PII scan and the regulation checks when files changed; warns, never blocks, when the slice is over the `[slice]` budget |
| `gateway_guard.py` | PreToolUse Write/Edit/MultiEdit | Blocks a provider import outside the gateway factory, a URL host off `allowed_hosts` and an HTTP client outside the gateway (hard rule 2). Wiring: `out/settings-patch.md` |
| `command_guard.py` | PreToolUse Bash | Blocks a command that names a host off `allowed_hosts` and a python call that sets a provider key variable (hard rules 2 and 10). Wiring: `out/settings-patch.md` |
| `approval_guard.py` | PreToolUse Write/Edit/MultiEdit | Blocks an agent edit of `approved_by` or `approved_on` in `acceptance.yaml` (hard rule 6). Wiring: `out/settings-patch.md` |
| `hooklib.py` | – | Reads the event; builds the block answer; reads `allowed_hosts`; fail-once helper |
| `hooks_test.py` | – | Tests the format hook and the stop gate |
| `gateway_guard_test.py` | – | Tests the gateway guard with JSON on stdin |
| `command_guard_test.py` | – | Tests the command guard with JSON on stdin |
| `approval_guard_test.py` | – | Tests the approval guard with JSON on stdin |
| `harness_test.py` | – | Tests the wiring: local hooks, plugins, deny rules, layers, gates |
| `subtly_wrong_rule_test.py` | – | Tests that the "subtly wrong" rule loads for its paths and that the reviewer cites it |

## Plugins (`<name>@regkit-claude-marketplace`, enabled in `settings.json`)

| Plugin | Event | Does |
|---|---|---|
| `pii-guard` | UserPromptSubmit | Blocks a prompt with PII |
| `pii-guard` | PreToolUse Write/Edit/MultiEdit | Blocks a write of PII outside synthetic data |
| `pii-guard` | PreToolUse Read/Bash | Blocks a read of a file with PII |
| `pii-guard` | PostToolUse | Warns when tool output held PII |
| `house-rules` | SessionStart | Adds `working.md` and `writing.md` to the context |
| `work-log` | Stop | Logs a time stamp for the work log |
| `reg-check` | – | Gives the regulation skills; no hook |

The marketplace path is in `extraKnownMarketplaces`. Claude Code loads the plugins from that folder, so `harness_test.py` reads them there. It fails if a plugin or a hook script is missing. It skips the plugin checks when the folder is not on this machine, for example in a fresh clone.

## Check

`uv run pytest -q .claude/hooks`; `make test-claude` (opt-in, real CLI).
