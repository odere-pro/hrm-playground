# Next session: how to continue

**Bottom line:** phases 1 to 4, 6 and 7 are done and committed (`6067ddb`). The open items wait on the owner, except the test time budget. The plan file is `~/.claude/plans/expore-the-repository-and-serialized-moler-of-8cbcb859-d292-43d5-bdee-410d4e48ff05.md`.

## Goal (keep this)

Prepare a 3-hour Tech Lead case study for CGM ("Acme"). The brief is `spec/Case Tech Lead.docx`. Two candidate apps: `referral-check/` (recommended) and `ticket-radar/`. One is submitted. Aim: every area at its ceiling; presentation and delivery are not scored.

Decisions from the owner:

- Build depth: scaffold plus rehearsals. The real build stays inside the owner's 3 hours.
- Both candidates get the same preparation.
- Hours: one honest total, prep plus build (`docs/hours.md`).
- Skills, PII hooks, rules, lints and the work log live in `~/Git/regkit-claude-marketplace`. This repo installs the 4 plugins. Only the format hook and the stop gate stay local.
- When work is blocked on the owner, give the exact command and keep working.

## Done

| Phase | Result |
|---|---|
| 1 Cleanup | Local PII and work-log hooks, scripts, skills and rules deleted; plugins are the only source. Two project hooks stay in `.claude/hooks/`: the format hook and the stop gate. Export zip passes `make check` in a clean folder. markdownlint runs. |
| 2 Dress rehearsal | All 24 Musts built in throwaway copies. Results in `docs/rehearsal.md`. Tool bugs fixed in regkit (`a5dd443`). Spec contradictions fixed. |
| 3 Measured numbers | Cost and latency measured in both `6-product.md`; `make cost`; prices in `models.yaml`; Part 5 baselines in `spec/01-shared/6-guardrails.md`. |
| 4 Done | Work-log rows for today; `docs/drill.md`; decide pages `<app>/spec/10-decide-before-build.md`; `built_by` in both `regulations.yaml`. |

## Open, in this order

1. **Test time budget.** On 2026-12-06 `make test` took 122 s, 45 s and 28 s in three runs (budget 30 s). No single test takes more than 1.5 s. Find out why the time varies before the build.
2. **Owner: the drill.** Follow `docs/drill.md` (15 min). Tell Claude the minutes.
3. **Owner: decide pages.** Fill the Decision column in both `10-decide-before-build.md` files, referral-check first.
4. **Owner: prep minutes.** Before you run `make worklog-start`, run `make worklog-prep`, confirm, then `make worklog-prep RECORD=1`.
5. **Owner: quiz and cuts.** Take `docs/quiz.md`. Approve or reject each row in `docs/cuts.md`.
6. **Phase 5, behaviour evals (postponed, see `TODO.md`).** Run `make eval-skills TAG=smoke` here and `make eval-plugin PLUGIN=<name>` for the 4 plugins in the marketplace. Record results in `docs/harness-evals.md`, then rescore `docs/score.md`.

## Rules that stay

- Synthetic data only. Never read `.env` or `~/Git/.env`.
- Do not push. Only the owner pushes, and only the `publish` branch goes to GitHub `hrm-playground` (`remote.origin.push` maps `publish` to `main`). Commit only when asked. No AI attribution lines.
- `.claude/settings.json` is owner-only. Write a proposal in `out/`.
- Do not invent minutes, labels, thresholds, owner values or the reflection.
