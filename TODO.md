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
- [ ] 5b-2 · Owner checks the 20 labels. The run does not wait on it; task 14 does not wait on it. If it is open at task 14, the final report names it.
  - Files (owner): referral-check/eval/cases.yaml, the 5b-1 flag test, the S17 row in referral-check/spec/10-decide-before-build.md, and the case-17 bundle and generator under referral-check/data/synthetic/ only if you change them.
  - Remove the not-checked-by-owner flag from each label (a per-label flag from 5b-1, not a tags value). The tag counts do not change: `make test-fast ARGS="-k cases"` passes.
  - Change the 5b-1 test so that it asserts the owner check, in the same commit.
  - Record the case-17 decision in the S17 row (the row has no [Assumption] tag). If you change the bundle, change the generator and the bundle in one commit; QA records new SHA-256 values for referral-check/data/synthetic/.
  - Run `make label-check APP=referral-check`, then `make eval-freeze APP=referral-check`; `git diff referral-check/eval/thresholds.yaml` stays empty.
  - If a label or a bundle changes after task 10a closes, tell Claude. Tasks 10a and 10b then run again. RESULTS.md must show a later run date.

- [ ] R-M5/R-M11 · Review the failed thresholds pass_k and recall_missing in referral-check/eval/RESULTS.md (task 39). Choose: accept the FAIL as the honest result, or let task 31/10b fix one analysed failure. Do not loop until all thresholds pass. Only you edit referral-check/eval/thresholds.yaml.

## At the end of the run

- Review the 15 assumed decisions in `referral-check/spec/10-decide-before-build.md`, S7 and S17 first.
- Run `make export APP=referral-check`, record the backup demo, and send the email in `spec/00-brief/6-deliverables.md`.

## Team tasks

Open tasks only. Do not edit `referral-check/eval/thresholds.yaml`. Only the owner edits it. App: `referral-check`. Rehearsal backup: `~/Git/cgm-rehearsal-backup/referral/`. Brief: `~/Git/cgm-case-study/spec/Case Tech Lead.docx`.

Lane `eval` is optional and async. Its tasks never block a task in another lane or the final gate. The eval lane runs only when the other lanes have no ready task. Cut each new eval follow-up unless it fixes a broken command. Owner tasks 39, 33 and 34 block no task. Task 35-B is cut: it only checked the text of 30-B, which is now merged into 38-A2.

Work log map:

- Cut items R-S2, R-S3 and HL7 have rows in the cut summary row.
- Cut task 35-B and the optional eval follow-ups 38-A1, 38-A2, 31 and 10b have rows in the cut task summary row.
- The build run had 0 handovers. A handover summary row states this. The dry run had 1.
- Each summary row holds 0 minutes. The hours total does not change.

Highest id used: 48.

Task 13 was split into 13a and 13b after 2 send-backs. Tasks 13a and 13b are done. Tasks 44, 46, 47 and 48 come from task 14 follow-ups.

Tasks 12, 15b, 42, 43, 45, 46 and 47 are done. Task 11a-A2 is done. Task 43 was split from 40-A, which was split from 40. Tasks 38-A1 and 38-A2 are split from 38-A. Tasks 41 and 11a-A are split into 41-A, 41-B, 11a-A1 and 11a-A2, and all four are done.

### 38-A1 · eval · C · Run 30-B: make eval with date -u pair, S0/S1 pair and RESULTS.md hash (optional, async)

- Waits on: 35.
- Do:
  - Files: referral-check/eval/RESULTS.md and referral-check/eval/calls.jsonl change only as outputs of make eval. Do not hand-edit them. Code lane edits src/, scripts/ and the Makefile only. It does not edit TODO.md.
  - Why: Makefile line 79 exits 2 when TASK is not set. Use the full task 29 entry point. Hard rule 7 needs the pasted command and its tail.
  - Split from 38-A after 2 send-backs (EM objection accepted). MODEL and ROUTE are from the extract role in models.yaml.
  - Last round (38-A, 2 send-backs): the builder gave no paste. QA could not check 5 AC:
    - No paste of the 6-step block (date -u, S0, make eval, date -u, S1, RESULTS.md hash).
    - No S0 and S1 pair for referral-check/eval/cases.yaml and referral-check/eval/test.sha256.
    - No date -u pair. The RESULTS.md file time is later than its Date line. The builder explains why.
    - No pasted RESULTS.md hash to compare with.
    - No before and after hash list of the *.py files.
- AC:
  - The builder runs 1 shell block with these steps in this order.
    - Step 0: shasum -a 256 of each *.py file in referral-check/eval/evaltask/ and shared/src/caseshared/evals/ (not the `__pycache__` directory).
    - Step 1: date -u.
    - Step 2: shasum -a 256 of referral-check/eval/cases.yaml and referral-check/eval/test.sha256 (S0).
    - Step 3: the full task 29 make eval entry point with MODEL and ROUTE from the extract role in models.yaml.
    - Step 4: date -u.
    - Step 5: the same shasum as step 2 (S1).
    - Step 6: shasum -a 256 referral-check/eval/RESULTS.md.
    - Step 7: the same *.py shasum as step 0.
  - The builder pastes the command and the output. The make eval output can show only its tail.
  - No other command writes referral-check/eval/RESULTS.md after the block, and 30-B gets the paste as the next step.
  - S0 equals S1 for each file, and git diff referral-check/eval/thresholds.yaml is empty.
  - If 30-B blocks on the Date line, the RESULTS.md hash or S0/S1, 38-A1 runs again with a new date -u pair.
  - After a rerun, 38-A2 and 30-B run again on the new paste.

### 38-A2 · eval · C · Check the 38-A1 run: RESULTS.md, run time and hashes (30-B merged here) (optional, async)

- Waits on: 38-A1.
- Do:
  - QA reads and runs checks only. QA does not run make eval. Do not edit referral-check/eval/thresholds.yaml.
- AC:
  - grep finds no 'not set' value and finds S13, S14, R-M12 and 'Warm-up call' in referral-check/eval/RESULTS.md.
  - The builder compares each before and after *.py hash pair from the 38-A1 paste and states that each pair is equal.
  - QA reads and runs checks only. QA does not run make eval (read-only role). No code change. Do not edit referral-check/eval/thresholds.yaml.
  - QA reads the Date line in referral-check/eval/RESULTS.md (1 Date line present). QA checks that it lies between the two date -u values that task 38-A1 pasted.
  - QA runs shasum -a 256 referral-check/eval/RESULTS.md and checks that it equals the hash that task 38-A1 pasted after the run.
  - QA checks that S0 equals S1 for referral-check/eval/cases.yaml and referral-check/eval/test.sha256, as task 38-A1 pasted them.
  - make lint-style reports 0 problems.

### 29 · eval · C · 10a-A: Eval harness and run R-M11 (split from 10a) (optional, async)

- Waits on: 38-A2.
- Do:
  - Split from 10a after 2 send-backs (PM split, EM objection accepted). Files, steps 1 to 6, scorer metrics and entry point are as in the removed task 10a. The entry point is: make eval APP=referral-check TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score RUNS=5 MODEL=<allowlisted id> ROUTE=<route> PROMPT=extract@v1 NOTES=evaltask.notes:app_notes. Files: referral-check/eval/evaltask/, referral-check/eval/RESULTS.md, referral-check/eval/calls.jsonl.
  - Requirement IDs: R-M5, R-M11, R-M12.
  - Run order: 30-A, 30-B, then this task, then 31 and 10b. Task 29 accepts the 30-B run and does not run make eval again unless code changes.
  - Last round (2 send-backs). Fail 1: make verify shows R-M5 and R-M11 as 'eval failed'. The cause: pass_k is 0.850 (target 0.95 or more) and recall_missing is 0.750 (target 0.9 or more). The owner sets the thresholds. Do not edit them, and do not change a label. This part moves to 10b, and R-M12 is traced.
  - Fail 2: QA has the current S0 and S1 values only, not a QA-observed pair. The builder runs make eval with the shasum output before and after. QA checks it.
  - Fail 3: the run notes do not say that the run date is after the last code fix. The generated notes (task 30-A) must show it, or the builder reruns make eval after the fixes.
  - Fail 4: no make eval-freeze log was shown. The builder shows the step output or its git commit.
- AC:
  - 10a-A closes only after tasks 30-A and 30-B are done. referral-check/eval/RESULTS.md comes from the 30-B run. The run notes are generated, not hand-edited: the RESULTS.md hash pasted after the task 38-A1 run equals the hash pasted at 29 close.
  - RESULTS.md is from this build run: its date is later than the older run. It has these items: date, model, route, prompt version, command, 'Warm-up call' note, run size, dev and test split, 'x of y' counts. It also has every miss by case id, each thresholds.yaml metric with pass or fail. Last, it has S13, S14, Wilson interval, rules-only baseline and the injection cases (R-M12).
  - QA pastes S0 and S1 shasum -a 256 of referral-check/eval/cases.yaml and referral-check/eval/test.sha256, and S0 equals S1.
  - git diff referral-check/eval/thresholds.yaml is empty.
  - R-M5 and R-M12 trace step: QA pastes grep -rl for the req markers, make test-fast with the count and the tail.
  - referral-check/eval/calls.jsonl holds ids, tokens and timings only (no content); make cost reads it and QA pastes the tail.
  - grep shows include_content=False in referral-check/eval/evaltask/ and in shared/src/caseshared/gateway/.
  - make pii-scan is green after the run.
  - The model and the route in RESULTS.md are on the models.yaml allowlist.
  - Scorer unit tests run with the fake model and pass.
  - make test takes 30 s or less; make lint-tests is green.
  - make verify APP=referral-check shows R-M12 traced; make gates APP=referral-check is green.
  - 10a-B (moves to 10b): make verify APP=referral-check shows R-M5 and R-M11 traced. Or the owner accepts the open status in the 'Decide yourself' list (see the R-M5/R-M11 decision item).

### 31 · eval · C · Fix the S17 planned failure (case-06 clinical_question) (optional, async)

- Waits on: 29, 38-A2.
- Do:
  - Files: referral-check/spec/8-evidence.md, referral-check/eval/RESULTS.md (generated), code in the one pipeline step of the cause, referral-check/src/refcheck/extract/prompts/ (only for a prompt change). Requirement IDs: R-M5, R-M11.
  - The writer regenerates RESULTS.md on each run, so the failure analysis lives in 8-evidence.md, where task 14 can find it. Fix one analysed failure. Do not loop until all thresholds pass.
- AC:
  - referral-check/spec/8-evidence.md holds the failure analysis. It names the analysed dev case id, its output, its cause (one pipeline step: mask, extract, validate or merge), the fix and the rerun numbers. If the builder picks another case than the S17 case, 8-evidence.md gives one sentence for the reason.
  - RESULTS.md names the analysed case id and links to referral-check/spec/8-evidence.md (grep finds the link after a new make eval run).
  - A fix in code is preferred (ADR 0002). If the fix is in code, a new test with @pytest.mark.req("R-M5") or req("R-M11") covers it. If the fix is in the prompt, `extract@v1.md` stays, `extract@v2.md` is new, and versions.prompt shows v2.
  - The case-06 label does not change: QA pastes B0 and B1 shasum -a 256 of referral-check/eval/cases.yaml and referral-check/eval/test.sha256. B0 equals B1, and both equal S1 of 29.
  - git diff referral-check/eval/thresholds.yaml is empty.
  - make eval runs again, and the RESULTS.md date is later than the 29 run. Before and after numbers use the same dev cases and 5 runs.
  - The test-split numbers are reported after the fix, with no tuning on the test split.
  - make test takes 30 s or less; make lint-tests is green; make gates APP=referral-check is green.
  - This item starts only after tasks 30-A, 30-B and 29 are done.

### 10b · eval · C · One analysed failure (optional, async)

- Waits on: 29, 31. Task 31 holds the S17 failure analysis; this task keeps the run steps and the trace.
- Do:
  - Files: referral-check/eval/RESULTS.md. Also referral-check/src/refcheck/extract/prompts/extract@v2.md (new file, only for a prompt change; `extract@v1.md` stays). Also code in the one pipeline step of the cause, if the fix is in code.
  - Requirement IDs: R-M5, R-M11. Entry point: the make eval command of task 10a (it includes NOTES=evaltask.notes:app_notes), on the dev cases.
  - At the start, QA records shasum -a 256 of referral-check/eval/cases.yaml and referral-check/eval/test.sha256 (snapshot B0; it must equal S1 of 29). At the end, QA records the same values (B1).
  - Pick one miss from a dev case; the S17 case is the planned one. Write the output, the cause (one pipeline step: mask, extract, validate or merge), the fix and the rerun. A fix in code is better than a prompt change when code can do the job (ADR 0002). Tune on dev cases only. Do not change a label to fix a miss.
  - If 10a runs again after a 5b-2 change, 10b runs again too.
  - Checked: referral-check ADR 0001, ADR 0002, root hard rules 3, 6 and 8; S17.
- AC:
  - QA pastes shasum -a 256 of referral-check/eval/cases.yaml and referral-check/eval/test.sha256 at the start of 10b (B0) and at the end (B1). B0 equals B1, and B0 equals S1 of task 29: the fix does not change a label or the test split.
  - One miss from a dev case has output, cause, fix and rerun in RESULTS.md.
  - RESULTS.md names the analysed case id. If it is not the S17 case, RESULTS.md gives one sentence for the reason.
  - The cause names one pipeline step (mask, extract, validate or merge).
  - Before and after numbers use the same dev cases and the same run count.
  - If the fix is in code, a new test with @pytest.mark.req covers it, and make verify APP=referral-check stays green.
  - On a prompt change, `extract@v1.md` stays and the new file has a new version name. versions.prompt in the result shows the new version. The rerun audit line (grep by field name) and RESULTS.md show it.
  - Test-split numbers are reported after the fix, with no tuning on them.
  - git diff referral-check/eval/thresholds.yaml is empty.
  - make test takes 30 s or less after the fix.
  - make verify APP=referral-check shows R-M5 and R-M11 traced, or the owner accepts the open status in the 'Decide yourself' list (see the R-M5/R-M11 decision item).
  - make gates APP=referral-check is green.
  - Moved from 11a: fill the After rows on slide 4 of referral-check/docs/slides.md from the RESULTS.md rerun, only if owner task 39 chooses a fix. Also fill the pipeline step of the cause. If task 39 accepts the FAIL, leave each After row as 'after: owner choice in task 39'.

### 39 · owner · C · Review the failed thresholds pass_k and recall_missing from the task 38-A1 run

- Waits on: none. Blocks no task. Owner step. Only the owner edits referral-check/eval/thresholds.yaml.
- Do:
  - Read referral-check/eval/RESULTS.md. 2 thresholds failed: pass_k and recall_missing.
  - Choose one: accept the FAIL as the honest result, or let task 31 and 10b fix one analysed failure. Do not loop until all thresholds pass.
  - Record the choice in the 'Decide yourself' list item for R-M5 and R-M11.
- AC:
  - The 'Decide yourself' list in TODO.md has one R-M5/R-M11 item. It names the 2 failed thresholds and the path referral-check/eval/RESULTS.md.
  - The owner records one choice: accept the FAIL as the honest result, or let task 31/10b fix one analysed failure.
  - The owner does not loop until all thresholds pass.
  - If the owner changes a threshold, git diff referral-check/eval/thresholds.yaml shows only the owner's change. Then make eval runs again with a new date -u pair.
  - If the owner keeps the thresholds, git diff referral-check/eval/thresholds.yaml is empty, and the task 10b AC 'or the owner accepts the open status' is met.

### 33 · owner · D · Decide the R-M9 model time limit

- Waits on: none. Owner step. Needed so demo steps 1 to 4 return degraded: false.
- Do:
  - Decide the limit or the route.
  - The old limit is in referral-check/docs/architecture.md (2 lines), referral-check/spec/6-product.md (Latency row) and referral-check/docs/reg-review.md (NIS2-04).
  - referral-check/eval/RESULTS.md has 3 runs with p95 from 8.2 s to 8.8 s. A 10 s limit has a small margin. The 2 s p95 target is not met.
  - [Assumption, owner confirms]: keep the local route, set the limit to 10 s, keep the 2 s p95 target and mark it 'not met on local route'. ADR 0001 and the fallback do not change.
  - The ADR gives the highest p95 of the 3 runs (RESULTS.md has p95 only; give a max only if the eval reports one). The Latency row in 6-product.md cites a different, lower dress-rehearsal p95; the ADR says which measurement is valid.
- AC:
  - The decision (new limit or new route) is in a new ADR under referral-check/docs/adr/ that names R-M9 (grep R-M9).
  - The ADR states the effect on the Latency row in referral-check/spec/6-product.md (target kept, changed or marked not met) (grep).
  - The ADR gives the highest warm p95 of the 3 runs in referral-check/eval/RESULTS.md and the margin to the new limit.
  - The ADR says which measurement is valid: RESULTS.md or the dress rehearsal (grep 'RESULTS.md' in the ADR).
  - The R-M9 row in referral-check/spec/2-requirements.md states the new value, and its cold-start note agrees (grep).
  - grep for the old limit returns 0 lines in referral-check/docs/architecture.md, referral-check/spec/6-product.md and referral-check/docs/reg-review.md; each file states the new value or links to the R-M9 row.
  - MODEL_TIMEOUT_S in referral-check/src/refcheck/wiring.py, the R-M9 row and the constant test in referral-check/src/refcheck/test_degraded.py agree on one value; the test name has no old value (grep).
  - make test-fast ARGS="referral-check/src/refcheck/test_degraded.py" exits 0 (all 4 R-M9 tests, fallback included).
  - If the route changes: the new extract model in models.yaml has all heritage fields and its licence does not start with 'verify:' (grep).
  - The 'Open blocker' section in referral-check/docs/demo.md is removed (grep returns 0 lines).
  - The live demo proof is in task 34; this item does not repeat it.
  - make check and make regcheck REG=nis2 APP=referral-check are green.

### 34 · owner · D · Run demo commands with a warm model and paste exit codes

- Waits on: owner task 33. Blocks no team task. Task 14 step 1 does not wait on it. Owner step.
- Do:
  - Run the four demo commands with AUDIT_HMAC_KEY set in the shell by the owner. The owner runs them and records the codes. The CLI appends an audit line to AUDIT_PATH in referral-check/src/refcheck/wiring.py, so QA cannot run them without the key.
  - Run this task after task 33 is closed. Before task 33, steps 1 to 4 can show degraded: true for a known reason.
  - Last round: not done. No owner paste was made.
- AC:
  - AC1: In the demo shell, the owner sets AUDIT_HMAC_KEY. The owner runs the docs/runbook.md section 3 warm call with -f before the four demo commands. The pasted output holds the exit line and the real time only. It has no prompt or answer text. Pass is the line 'exit 0'. Any other exit code is a fail, and the demo does not start.
  - AC2: In the same shell, the owner runs this command on synthetic data only: uv run python -m refcheck check referral-check/data/synthetic/bundle-NN.json; echo "exit $?". The owner uses bundle-01, bundle-05, bundle-16 and bundle-19 for NN. Each run exits 0. The owner pastes the four exit codes.
  - AC3: After task 33 is closed, the owner pastes key fields and counts only for steps 1 to 4. The fields are degraded, complete, gaps count, finding status and source. Steps 1 to 4 show degraded: false. Step 3 (bundle-16) shows a conflict finding. Step 4 (bundle-19) shows complete: false and a gaps count of 1 or more.
  - AC4: The owner stops the model as in docs/runbook.md section 4 and runs the bundle-01 command again. The paste, labelled 'step 5' and apart from step 1, shows exit 0 and degraded: true. Then the owner starts the model and runs the section 3 warm call with -f again; the pasted exit line is 'exit 0'.
  - AC5: The owner records the result in the task 34 entry in TODO.md, or tells the orchestrator.
