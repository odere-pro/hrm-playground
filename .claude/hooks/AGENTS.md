# AGENTS.md: hooks

Two local hooks stay here: the format hook and the stop gate. The PII guards, the gateway and command guards, the approval guard, the house rules and the work-log activity hook come from the `agentic-dev-kit` plugins. Wiring: `.claude/settings.json` (owner-only). Decision: `docs/adr/0004`.

Public names: `read_event`, `block`, `decide`, `changed`.

## Rules

- **Do not add a PII hook here.** Change the `pii-guard` plugin in the kit.
- **The stop gate fails closed:** an internal error blocks one time, with one reason. It never blocks twice in a row.
- **The format hook fails open:** it is silent and never blocks.
- **Report kinds and counts, never values.**
- **Each hook has a test** that runs it the way Claude Code does: JSON on stdin.

## Local files

| File | Event | Does |
|---|---|---|
| `post_edit_format.py` | PostToolUse Write/Edit/MultiEdit | Runs ruff format and safe fixes on the edited Python file |
| `stop_gate.py` | Stop | Runs ruff, the PII scan and the regulation checks when files changed; warns, never blocks, when the slice is over the `[slice]` budget |
| `hooklib.py` | – | Reads the event; builds the block answer |
| `hooks_test.py` | – | Tests the format hook and the stop gate |
| `harness_test.py` | – | Tests the wiring: local hooks, plugins, deny rules, layers, gates |
| `subtly_wrong_rule_test.py` | – | Tests that the "subtly wrong" rule loads for its paths and that the reviewer cites it |

## Plugins (`<name>@agentic-dev-kit`, enabled in `settings.json`)

| Plugin | Event | Does |
|---|---|---|
| `pii-guard` | UserPromptSubmit | Blocks a prompt with PII |
| `pii-guard` | PreToolUse Write/Edit/MultiEdit | Blocks a write of PII outside synthetic data |
| `pii-guard` | PreToolUse Read/Bash | Blocks a read of a file with PII |
| `pii-guard` | PostToolUse | Warns when tool output held PII |
| `house-rules` | SessionStart | Adds `working.md` and `writing.md` to the context |
| `work-log` | Stop | Logs a time stamp for the work log |
| `work-log` | PreToolUse Write/Edit/MultiEdit | Blocks an agent edit of `approved_by` or `approved_on` |
| `gateway-guard` | PreToolUse Write/Edit/MultiEdit | Blocks a provider import, a host off `allowed_hosts` and an HTTP client outside the gateway |
| `gateway-guard` | PreToolUse Bash | Blocks a command that names a host off `allowed_hosts` or sets a provider key variable |
| `reg-check` | – | Gives the regulation skills; no hook |

`harness_test.py` reads the plugins in the kit folder that the editable install points to. It fails if a plugin or a hook script is missing. It skips the plugin checks when that folder is not on this machine. It skips the settings checks until the owner runs `out/apply_settings_patch_kit.py`.

## Check

`uv run pytest -q .claude/hooks`; `make test-claude` (opt-in, real CLI).
