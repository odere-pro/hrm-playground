# TODO

**Bottom line:** one task is on hold until you sign in to the claude CLI. Do it before the interview day.

## Postponed: behaviour evals (phase 5)

The evals check that each skill and agent starts when it should. They need a signed-in `claude` CLI and use tokens (cost cap 5 USD per plugin).

1. Run `claude auth status`. If `loggedIn` is false, run `claude auth login`.
2. In this repo, run `make eval-skills TAG=smoke`.
3. In `~/Git/regkit-claude-marketplace`, run `make eval-plugin PLUGIN=<name>` for `pii-guard`, `reg-check`, `house-rules` and `work-log`.
4. Ask Claude to fix each failing case and to write the results in `docs/harness-evals.md`.
5. Ask Claude to rescore the "Agent harness" and "Marketplace" rows in `docs/score.md`.

## Other owner tasks

- [ ] The drill: `docs/drill.md` (15 min). Tell Claude your minutes.
- [ ] Fill the Decision column in `referral-check/spec/10-decide-before-build.md`.
- [ ] Before you run `make worklog-start`: run `make worklog-prep`, confirm the minutes, then run `make worklog-prep RECORD=1`.
- [ ] Take the quiz in `docs/quiz.md`; approve or reject each item in `docs/cuts.md`.
