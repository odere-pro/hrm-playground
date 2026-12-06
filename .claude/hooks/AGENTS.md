# AGENTS.md: hooks

Two local hooks stay here: the format hook and the stop gate. All PII guards, the house rules and the work-log activity hook come from the `regkit` plugins. Wiring: `.claude/settings.json` (owner-only). Decision: `docs/adr/0004`.

Public names: `read_event`, `block`, `decide`, `changed`, `feature_problems`.

## Rules

- **Do not add a PII hook here.** Change the `pii-guard` plugin in the marketplace.
- **The stop gate fails closed:** an internal error blocks one time, with one reason. It never blocks twice in a row.
- **The format hook fails open:** it is silent and never blocks.
- **Report kinds and counts, never values.**
- **Each hook has a test** that runs it the way Claude Code does: JSON on stdin.

## Local files

| File | Event | Does |
|---|---|---|
| `post_edit_format.py` | PostToolUse Write/Edit/MultiEdit | Runs ruff format and safe fixes on the edited Python file |
| `stop_gate.py` | Stop | Runs ruff, the PII scan and the regulation checks when files changed |
| `hooklib.py` | – | Reads the event; builds the block answer |
| `hooks_test.py` | – | Tests the two hooks |
| `harness_test.py` | – | Tests the wiring: local hooks, plugins, deny rules, layers, gates |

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
