# ADR 0008: Skills and agents have evals

**Status:** Accepted, 2026-12-02.

## Context

- A skill that does not load when needed, or loads when not needed, fails without a trace.
- `claude plugin eval` runs trigger, no-trigger and output cases for skills and agents.

## Decision

- `.claude-plugin/plugin.json` wraps the project skills and agents for `claude plugin eval`.
- Each skill and agent has at least one case in `claude-evals/`.
- `make skills-lint` is static and free, and runs in `make check`. `make eval-skills` uses tokens and runs by choice.

## Consequences

- `make eval-skills` needs the `claude` CLI signed in on this machine.
- Each eval run costs tokens; `MAX_USD` caps the cost.

**Held by:** `scripts/skill_lint.py`, `claude plugin validate`, `make eval-skills`.

**Update 2026-12-02:** `make skills-lint` runs `regkit_lints.skill_lint`. The eval cases for the plugin skills moved to each plugin's `evals/` folder.
