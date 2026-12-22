# TODO

**Bottom line:** this file is the open work for ticket-radar, the only case in this repo. The order, the tests and the reasons are in the [delivery plan](ticket-radar/spec/5-delivery-plan.md). Remove each done slice from "Team tasks". The owner items wait on you.

## Goal

Deliver ticket-radar on synthetic data:

- a working prototype with the Musts (T-M1 to T-M12) traced to tests
- an eval against a keyword-count baseline, in `ticket-radar/eval/RESULTS.md`, with one failure and its fix
- slides and an evidence page with the real numbers

## Team

| Role | Agent | Model | Duty |
|---|---|---|---|
| Orchestrator | `team-build:orchestrator` | Sonnet | Keeps "Team tasks" in this file; removes done tasks; adds accepted follow-ups; picks the next task for each lane |
| Product manager | `team-build:product-manager` | Opus | Validates tasks and follow-ups; decides add, cut or split; checks product fit and AC |
| Engineering manager | `team-build:engineering-manager` | Opus | Writes specs and AC; checks design drift against the ADRs and hard rules |
| Compliance officer | `.claude/agents/compliance-officer.md` | Opus | Checks each phase against the declared regulations (`compliance-review` skill) |
| Developer | `team-build:developer` | Sonnet | Builds code test first (`port-step`, `build-step`, `eval-run` skills) |
| Document author | `team-build:document-author` | Sonnet | Writes docs in STE; owns the synthetic data set (`dataset` skill) |
| QA | `team-build:qa` | Haiku | Runs the gates and the trace; checks each AC; sends a failed task back |

The `team-build` plugin gives the `team-build:*` agents. The compliance officer is a file in this repo.

## How the run works

**Default:** one session works slices C1 to C13 in order, because each one needs the slice before it. A second session can work D1 after C1. The owner reads each slice before the next one starts.

**With the team workflow** (it does not run yet, see "Decide yourself"):

1. Start the workflow `.claude/workflows/team-build.js` with `{"mode": "build", "app": "ticket-radar", "tasks": "TODO.md"}`.
2. Plan: the product manager validates the tasks; the engineering manager writes the specs and AC. They agree in at most 2 rounds.
3. Build: two lanes run in parallel. The code lane edits `src/`, `scripts/` and `Makefile`. The docs lane edits `data/`, `eval/`, `docs/` and `spec/`.
4. Each task: builder, then QA, then at most 2 fix rounds. A task that still fails goes to the product manager to cut or split.
5. Each closed phase: the product manager, the engineering manager and the compliance officer review in parallel. The product manager triages their follow-ups.
6. Handover: an agent that reads more than 15 files, or cannot complete its work, returns a handover note. The workflow starts a new copy of the role.
7. The run ends when "Team tasks" holds no open task.

## Decide yourself

- [ ] Read the proposed decisions in `ticket-radar/spec/10-decide-before-build.md`. Start with S4, S8, S16 and S21. Change a row or confirm it.
- [ ] Change `ticket-radar/eval/thresholds.yaml` as S16 proposes, before slice D3. Today a radar that finds no incident gets PASS on 2 thresholds.
- [ ] Label the 25 eval cases (slice D2) before a model runs on them.
- [ ] Fix the mask of the `pii-guard` plugin in `agentic-dev-kit`. It misses 9 of 14 personnummer forms, and the gateway uses the same search. Slice C4 cleans the text first, so the build does not wait.
- [ ] Pick one version of `agentic-dev-kit` after slice D5. The Python packages are v0.3.0, but the plugins load from the clone folder, and that clone is newer than v0.4.0.
- [ ] Apply the settings change in `out/settings-proposal.md`. `.claude/settings.json` is owner-only.
- [ ] Add `ticket-radar/spec/red-lines.yaml`. The compliance officer reads `<app>/spec/red-lines.yaml`, and ticket-radar has none yet.
- [ ] Choose a new guard for `approved_by` and `approved_on` in the acceptance file. The `work-log` plugin had this guard, and the kit no longer ships that plugin.
- [ ] Decide the `extract` role in `models.yaml`. No app uses it. The shared gateway tests and the 2 fallback chains still use it. Remove it or move the chains to `classify`.
- [ ] Choose the team workflow. `.claude/workflows/team-build.js` reads `.claude/agents/<role>.md`, and only `compliance-officer.md` exists there. Point it at the `team-build:*` agents, or use the workflow of the `team-build` plugin.
- [ ] Add the interview date in `spec/04-open-questions.md`.

## Team tasks

One line is one slice of the [delivery plan](ticket-radar/spec/5-delivery-plan.md). Its row there gives the port file, the faults to fix and the test.

**Code lane, in this order**

- [ ] C1 Contract (T-M9)
- [ ] C2 Input (T-M1)
- [ ] C3 Audit (T-M10)
- [ ] C4 Scrub (T-M2)
- [ ] C5 Normalise (T-M3)
- [ ] C6 Keyword key (T-M11)
- [ ] C7 Group (T-M5)
- [ ] C8 Burst (T-M6)
- [ ] C9 Alert (T-M9)
- [ ] C10 Confirm (T-M8). Milestone A: works with no model
- [ ] C11 Signature (T-M4)
- [ ] C12 Model faults (T-M11)
- [ ] C13 Injection (T-M7). Milestone B: works with the model

**Data and eval lane, after C1**

- [ ] D1 Streams (T-M12)
- [ ] D2 Labels (T-M12). Owner
- [ ] D3 Eval task (T-M12). Needs C11, D1 and the thresholds
- [ ] D4 First run (T-M12). Needs D2 and D3
- [ ] D5 One fix (T-M12). Milestone C: measured

**Talk lane, after D5**

- [ ] P1 Numbers
- [ ] P2 Slides
- [ ] P3 Demo. Milestone D: ready to talk
