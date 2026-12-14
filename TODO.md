# TODO

**Bottom line:** this file is the plan and the open work for ticket-radar, the next candidate. The referral check is done and lives in its own repo, `odere-pro/acme-reference-check` on GitHub. An agent team builds ticket-radar. The orchestrator removes each done task from "Team tasks". The owner items wait on you.

## Goal

Deliver ticket-radar on synthetic data:

- a working prototype with the Musts (T-M1 to T-M12) traced to tests
- an eval against a keyword-count baseline, in `ticket-radar/eval/RESULTS.md`
- slides and an evidence page with the real numbers

## Team

| Role | Agent file | Model | Duty |
|---|---|---|---|
| Orchestrator | `.claude/agents/orchestrator.md` | Sonnet | Keeps "Team tasks" in this file; removes done tasks; adds accepted follow-ups; picks the next task for each lane |
| Product manager | `.claude/agents/product-manager.md` | Opus | Validates tasks and follow-ups; decides add, cut or split; checks product fit and AC |
| Engineering manager | `.claude/agents/engineering-manager.md` | Opus | Writes specs and AC; checks design drift against the ADRs and hard rules |
| Compliance officer | `.claude/agents/compliance-officer.md` | Opus | Checks each phase against the declared regulations (`compliance-review` skill) |
| Developer | `.claude/agents/developer.md` | Sonnet | Builds code test first (`port-step`, `build-step`, `eval-run` skills) |
| Document author | `.claude/agents/document-author.md` | Sonnet | Writes docs in STE; owns the synthetic data set (`dataset` skill) |
| QA | `.claude/agents/qa.md` | Haiku | Runs the gates and the trace; checks each AC; sends a failed task back |

## How the run works

1. Start the workflow `.claude/workflows/team-build.js` with `{"mode": "build", "app": "ticket-radar", "tasks": "TODO.md"}`.
2. Plan: the product manager validates the tasks; the engineering manager writes the specs and AC. They agree in at most 2 rounds.
3. Build: two lanes run in parallel. The code lane edits `src/`, `scripts/` and `Makefile`. The docs lane edits `data/`, `eval/`, `docs/` and `spec/`.
4. Each task: builder, then QA, then at most 2 fix rounds. A task that still fails goes to the product manager to cut or split.
5. Each closed phase: the product manager, the engineering manager and the compliance officer review in parallel. The product manager triages their follow-ups.
6. Handover: an agent that reads more than 15 files, or cannot complete its work, returns a handover note. The workflow starts a new copy of the role.
7. The run ends when "Team tasks" holds no open task.

## Decide yourself

- [ ] Decide the open values in `ticket-radar/spec/10-decide-before-build.md` before the build.
- [ ] Apply the settings change in `out/settings-proposal.md`. `.claude/settings.json` is owner-only.
- [ ] Add `ticket-radar/spec/red-lines.yaml`. The compliance officer reads `<app>/spec/red-lines.yaml`, and ticket-radar has none yet.
- [ ] Choose a new guard for `approved_by` and `approved_on` in the acceptance file. The `work-log` plugin had this guard, and the kit no longer ships that plugin.
- [ ] Decide the `extract` role in `models.yaml`. Only the referral check used it. The shared gateway tests and the 2 fallback chains still use it. Remove it or move the chains to `classify`.
- [ ] Add the interview date in `spec/04-open-questions.md`.

## Team tasks

No task yet. The product manager writes the first list from `ticket-radar/spec/5-delivery-plan.md` at the plan step.
