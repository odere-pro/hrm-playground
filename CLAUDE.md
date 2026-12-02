@AGENTS.md

## Claude Code notes

- Plugins from the `regkit` marketplace (installed with `--scope project`): `pii-guard`, `reg-check`, `house-rules`, `work-log`.
- Hooks in `.claude/hooks/` format Python after each edit and run the fast gate on stop. The `pii-guard` plugin hooks block PII-shaped prompts, reads and writes outside synthetic data. The `work-log` plugin hook records activity.
- Project skills: `build-step`, `verify`, `eval-run`, `export` (manual only).
- Plugin skills: `reg-check:<id>` (one per regulation, auto), `pii-guard:check-privacy`, `work-log:work-log`.
- Agents: `tester` writes tests only; `reviewer` reads a diff and returns one JSON verdict.
