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
- Evals are optional from now on. They run async and never block a task. (owner, 2026-12-07)
- Close-out: the team closes owner tasks 39, 33 and 5b-2 as **[Assumption]** decisions for the owner's review. Of the eval lane, only task 31 runs. Other open work is in `FUTURE-PLANS.md`. (owner, 2026-12-07)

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
2. Plan: the product manager validates the tasks; the engineering manager writes the specs and AC. Then the product manager checks the specs, and the engineering manager revises them, for at most 2 rounds, until both agree. The engineering manager also checks each product manager triage.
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
- [ ] Accept the httpx dev dependency (task 15 tests use fastapi.testclient). Task 37 proves the lock file is consistent.
- [ ] 5b-2 · Owner checks the 20 labels. The team checked them as an **[Assumption]**: 20 agree, 0 differ (`referral-check/eval/label-review.md`). The run does not wait on it; task 14 does not wait on it. If it is open at task 14, the final report names it.
  - Files (owner): referral-check/eval/cases.yaml, the 5b-1 flag test, the S17 row in referral-check/spec/10-decide-before-build.md, and the case-17 bundle and generator under referral-check/data/synthetic/ only if you change them.
  - Remove the not-checked-by-owner flag from each label (a per-label flag from 5b-1, not a tags value). The tag counts do not change: `make test-fast ARGS="-k cases"` passes.
  - Change the 5b-1 test so that it asserts the owner check, in the same commit.
  - Record the case-17 decision in the S17 row (the row has no [Assumption] tag). If you change the bundle, change the generator and the bundle in one commit; QA records new SHA-256 values for referral-check/data/synthetic/.
  - Run `make label-check APP=referral-check`, then `make eval-freeze APP=referral-check`; `git diff referral-check/eval/thresholds.yaml` stays empty.
  - If a label or a bundle changes after task 10a closes, tell Claude. Tasks 10a and 10b then run again. RESULTS.md must show a later run date.

- [ ] R-M5/R-M11 · Review the thresholds result (task 39). The team decided row S22 as an **[Assumption]**: accept the result as it is. Choose: accept the FAIL as the honest result, or let task 31/10b fix one analysed failure. Do not loop until all thresholds pass. Only you edit referral-check/eval/thresholds.yaml.

## At the end of the run

- Review the 16 assumed decisions in `referral-check/spec/10-decide-before-build.md`, S7 and S17 first. Then review row S22 and ADR 0003 (the 10 s limit).
- Run `make export APP=referral-check`, record the backup demo, and send the email in `spec/00-brief/6-deliverables.md`.

## Team tasks

No open task. The lead closed the run on 2026-12-07 at 15:20. The team run stopped because an agent cut this file to 68 lines. The lead restored the file from the last commit and did the last steps by hand.

| Task | Result |
|---|---|
| 31 | Done. One fix in the validate step cleared case-06 and case-07. Two runs after the fix: 13:26Z passed all thresholds; 13:55Z failed `pass_k` (0.900). |
| 33 | Done, **[Assumption]**. The model time limit is 10 s (ADR 0003). |
| 39 | Done, **[Assumption]**. Row S22: accept the result as it is. |
| 5b-2 | Done, **[Assumption]**. 20 labels agree, 0 differ. The owner check is still open. |
| 34, 54-B, 54-C | Done by the lead: warm call, 4 demo runs and the measured times in ADR 0003. |
| 49 | Done by the lead: the slides and the evidence page show both runs after the fix. |
| 50 | Done by the lead: the close-out gate. |
| 38-A1, 38-A2, 29 | Cut (owner, 2026-12-07). They are in `FUTURE-PLANS.md`. |
