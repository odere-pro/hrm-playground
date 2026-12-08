@AGENTS.md

## Claude Code notes

- Plugins from the `agentic-dev-kit` marketplace (installed with `--scope project`): `pii-guard`, `reg-check`, `house-rules`, `work-log`, `gateway-guard`, `eval-kit`, `team-build`.
- Hooks in `.claude/hooks/` format Python after each edit and run the fast gate on stop. The `pii-guard` plugin hooks block PII-shaped prompts, reads and writes outside synthetic data. The `work-log` plugin hook records activity.
- Project skills: `port-step`, `compliance-review`, `export` (manual only). The kit gives `build-step`, `verify`, `slice-plan`, `eval-run` and `dataset`.
- Plugin skills: `reg-check:<id>` (one per regulation, auto), `pii-guard:check-privacy`, `work-log:work-log`.
- Agents: `compliance-officer` reads `referral-check/spec/red-lines.yaml`. The kit gives `tester`, `reviewer` and the team agents.
