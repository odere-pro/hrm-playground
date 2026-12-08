# AGENTS.md: claude-evals

Behaviour evals for the project skills and agents. Decision: `docs/adr/0008`.

The eval cases for the plugin skills (`reg-check:*`, `pii-guard:check-privacy`, `work-log:work-log`, the `house-rules` code-over-model case) live in each plugin's `evals/` folder in `regkit-claude-marketplace`.

## Rules

- **Format:** `<case>/prompt.md` plus `graders/*.md`, as `claude plugin eval` reads them.
- **Each project skill and agent has a case.** Manual skills get a no-trigger case.
- **Regex graders:** leave out `match`, or use `not_contains` or `count:N`. One backslash per escape.
- **Prompts say "Do not edit any file".** Cases must not change the repo.
- **Cases that need repo files** use `case.yaml` with `context.scaffold_script`. The script copies the case `fixture/` folder into the run folder. `make eval-skills` passes `--scaffold` and `--allow-tools Write`. The `slice-plan-*` cases do this; their prompts ask for `out/slice-plan.md`. `agent-reviewer-explain` builds a small git repo with one uncommitted change.

## Check

`make skills-lint` (static, free); `make eval-skills TAG=smoke` (uses tokens, needs a signed-in `claude` CLI).
