# TODO

**Bottom line:** this file is the current implementation plan and the open work. An agent team builds referral-check inside the 3-hour box. The orchestrator removes each done task from "Team tasks". The work log keeps the record. The owner items wait on you.

## Goal

Deliver the referral-check case study inside 180 minutes:

- a working prototype on synthetic data, with the 12 Musts (R-M1 to R-M12) traced to tests
- an eval of 20 cases × 5 runs against a rules-only baseline, in `referral-check/eval/RESULTS.md`
- slides and an evidence page with the real numbers
- a future-plans note and a complete AI work log

ticket-radar gets the same team and steps in a later run.

## Decisions (owner, 2026-12-06)

- Port the rehearsal code from `~/Git/cgm-rehearsal-backup/referral/`. Each work-log row says "ported from rehearsal".
- Fill `referral-check/spec/10-decide-before-build.md` with the rehearsal guesses, marked **[Assumption]**. The engineering manager proposes S7 and S17.
- Make the docx step repeatable with `make brief` and `docs/runbook.md`. Do not extract the brief again.
- Write all text in Simplified Technical English (STE).
- Run the build with no stop for the owner. The owner allows the team to run `make eval-freeze APP=referral-check` after task 5.

## Team

| Role | Agent file | Model | Duty |
|---|---|---|---|
| Orchestrator | `.claude/agents/orchestrator.md` | Sonnet | Keeps "Team tasks" in this file; removes done tasks; adds accepted follow-ups; picks the next task for each lane |
| Product manager | `.claude/agents/product-manager.md` | Opus | Validates tasks and follow-ups; decides add, cut or split; checks product fit and AC |
| Engineering manager | `.claude/agents/engineering-manager.md` | Opus | Writes specs and AC; checks design drift against the ADRs and hard rules |
| Compliance officer | `.claude/agents/compliance-officer.md` | Opus | Checks each phase against the declared regulations and the case-study red lines (`compliance-review` skill) |
| Developer | `.claude/agents/developer.md` | Sonnet | Builds code test first (`port-step`, `build-step`, `eval-run` skills) |
| Document author | `.claude/agents/document-author.md` | Sonnet | Writes docs in STE; owns the synthetic data set (`dataset` skill) |
| QA | `.claude/agents/qa.md` | Haiku | Runs the gates and the trace; checks each AC; sends a failed task back |

## How the run works

1. Start the workflow `.claude/workflows/team-build.js` with `{"mode": "build", "app": "referral-check", "tasks": "TODO.md"}`.
2. Plan: the product manager validates the tasks; the engineering manager writes the specs and AC.
3. Build: two lanes run in parallel. The code lane edits `src/`, `scripts/` and `Makefile`. The docs lane edits `data/`, `eval/cases.yaml`, `docs/` and `spec/`.
4. Each task: builder, then QA, then at most 2 fix rounds. A task that still fails goes to the product manager to cut or split.
5. Each closed phase: the product manager, the engineering manager and the compliance officer review in parallel. The product manager triages their follow-ups.
6. Time box: at 45, 85 and 110 minutes, the product manager decides what to cut, by the cut order in `referral-check/spec/5-delivery-plan.md`.
7. Handover: an agent that reads more than 15 files, or cannot complete its work, returns a handover note. The workflow starts a new copy of the role.
8. The run ends when "Team tasks" holds no open task.

## Proof that the process works (2026-12-06)

- `make skills-lint`: 0 problems; `claude plugin validate` passed.
- Hook tests: 38 passed.
- Team evals (`make eval-skills TAG=team`): 10 of 11 cases pass. Two cases pass in about half of the judge runs: the document author's STE case and the compliance verdict. The gates `make lint-style` and `make regcheck` hold the same rules.
- Dry run of the workflow: finished in 4 rounds, with 1 handover, 1 QA send-back, 1 accepted follow-up and no open task at the end.

## Run these yourself

### 1. Check the public marketplace install

Why: this proves that another person can install the plugins from GitHub. It uses an empty config folder, so your own setup does not change.

```bash
d=$(mktemp -d) && cd "$d" && CLAUDE_CONFIG_DIR="$d" claude plugin marketplace add odere-pro/regkit-claude-marketplace && CLAUDE_CONFIG_DIR="$d" claude plugin install pii-guard@regkit-claude-marketplace
```

### 2. Confirm the prep minutes (done 2026-12-06)

Why: only you can confirm the hours. Do this before `make worklog-start`. Run the first command and check the minutes it prints.

```bash
cd ~/Git/cgm-case-study && make worklog-prep
```

If the minutes are correct, store them:

```bash
cd ~/Git/cgm-case-study && make worklog-prep RECORD=1
```

### 3. The 15-minute drill

Why: your own minutes for one Must make the time-box numbers true. Follow `docs/drill.md`. Start it with this command:

```bash
cd ~/Git/cgm-case-study && git status --short && git switch -c drill/timing && make time-mark NOTE="drill start"
```

When the drill is done, delete the branch, then tell Claude your minutes:

```bash
cd ~/Git/cgm-case-study && git switch main && git branch -D drill/timing
```

### 4. Behaviour evals (postponed phase 5)

Why: the evals check that each skill and agent starts when it should. They use tokens, with a cap of 5 USD per run. Then ask Claude to fix each failing case, write `docs/harness-evals.md` and rescore.

```bash
claude auth status
```

```bash
cd ~/Git/cgm-case-study && make eval-skills TAG=smoke
```

```bash
cd ~/Git/regkit-claude-marketplace && for p in pii-guard reg-check house-rules work-log; do make eval-plugin PLUGIN=$p || break; done
```

## Decide yourself

- [ ] Take the quiz in `docs/quiz.md`. Approve or reject each item in `docs/cuts.md`.
- [ ] Add the interview date in `spec/04-open-questions.md`.

## At the end of the run

- Review the 15 assumed decisions in `referral-check/spec/10-decide-before-build.md`, S7 and S17 first.
- Run `make export APP=referral-check`, record the backup demo, and send the email in `spec/00-brief/6-deliverables.md`.

## Team tasks

Open tasks only. App: `referral-check`. Rehearsal backup: `~/Git/cgm-rehearsal-backup/referral/`. Brief: `~/Git/cgm-case-study/spec/Case Tech Lead.docx`.

### 1 · code · A · `make brief`

- Waits on: none.
- Do: add `scripts/brief_check.py` and the `brief` target in `Makefile`. The script unzips the docx, prints its SHA-256 and lists hidden-content markers (`w:vanish`, `webHidden`, comments, tracked changes, macros, external links).
- AC:
  - A test in `scripts/test_scripts.py` builds a small docx in `tmp_path` with one planted marker, and the script reports it.
  - `make brief BRIEF=<docx>` exits with 0 when the hash matches the one in `spec/00-brief/7-source-check.md`. If that file has no hash, the task adds it.
  - `make gates APP=referral-check` is green.

### 2 · docs · A · Runbook

- Waits on: none.
- Do: write `docs/runbook.md`: docx → spec → decide → data → build → eval → present → export.
- AC:
  - Each step has one command and one work-log row (`make worklog-add` fields).
  - `make docs` and `make lint-style` are green.

### 3 · docs · A · Decide page

- Waits on: none.
- Do: fill the Decision column of `referral-check/spec/10-decide-before-build.md` with the rehearsal guesses. The engineering manager proposes S7 and S17.
- AC:
  - 15 rows are filled and each is marked **[Assumption]**.
  - `make lint-style` is green.

### 4 · code · A · Port map

- Waits on: none.
- Do: compare each rehearsal file with `HEAD`. Write `out/team/port-map.md`: file, requirement IDs, action (copy, merge or skip), reason.
- AC: each file in the backup's `referral-check/` folder has one row.

### 5 · docs · B · Synthetic data

- Waits on: none.
- Do: use the `dataset` skill. Write `referral-check/data/generate.py`, 20 bundles in `referral-check/data/synthetic/`, and `referral-check/eval/cases.yaml`.
- AC:
  - The same seed gives the same bytes (test).
  - Tag counts match `referral-check/spec/4-data-and-eval.md`; the split is 15 dev and 5 test (test).
  - Each bundle is valid FHIR R4 for `fhir.resources` (test).
  - `make pii-scan` and `make label-check APP=referral-check` are green.

### 6 · code · B · Port R-M1, R-M2, R-M10

- Waits on: 4.
- Do: use the `port-step` skill. Set `stage: build` in `referral-check/spec/regulations.yaml`.
- AC: tests marked with the IDs pass; each bundle in `data/synthetic/` loads (if task 5 is done); `make gates` is green; `make verify` shows the IDs traced.

### 7 · code · B · Port R-M3, R-M8

- Waits on: 6.
- AC: same as task 6, for these IDs.

### 8 · code · B · Port R-M4, R-M5, R-M6

- Waits on: 7.
- AC: same as task 6; planted PII never reaches the fake model.

### 9 · code · B · Port R-M7, R-M9, R-M12

- Waits on: 8.
- Do: replace the `not_built` tests in `test_cli.py` and `test_wiring.py`.
- AC: same as task 6; `failing_model` and `hanging_model` give `degraded: true`; injected text cannot give `complete: true`.

### 10 · code · C · Eval harness R-M11

- Waits on: 5, 9. Run `make eval-freeze APP=referral-check` first (the owner allows it).
- Do: port `evaltask/` (task reads `case.bundle`, rules-only baseline, scorer). Run `make doctor`, then one warm call, then `make eval` with 5 runs.
- AC: `referral-check/eval/RESULTS.md` holds each name from `thresholds.yaml`, the baseline and one analysed miss; `make verify` shows R-M11 traced.

### 11 · docs · D · Presentation

- Waits on: 10.
- Do: update `referral-check/spec/7-presentation.md` and `8-evidence.md`; write `referral-check/docs/slides.md`.
- AC: about 10 slides; each number matches `RESULTS.md` or a gate output; `make lint-style` is green.

### 12 · docs · D · Future plans

- Waits on: none.
- Do: write `referral-check/docs/future.md`.
- AC: holds R-S1 to R-S3, CDS Hooks, HL7, the DPIA, the async check and the ticket-radar build; `make lint-style` is green.

### 13 · docs · D · Work log

- Waits on: 11.
- Do: `make worklog-reflect`, `make worklog APP=referral-check`, update `docs/hours.md`.
- AC: the work log renders; the hours are one honest total; each task has a row with minutes, QA send-backs and handovers.

### 14 · qa · D · Final gate

- Waits on: all other tasks.
- AC: `make check`, `make verify APP=referral-check` and `make regcheck REG=all APP=all` are green; the compliance officer gives `pass: true`; no file in `ticket-radar/` changed.
