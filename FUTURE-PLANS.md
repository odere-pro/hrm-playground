# Future plans

**Bottom line:** this file lists the open work after the referral-check build of 2026-12-07. The build is on `main`, and the gates are green. The items below are not part of that build. The product roadmap of the app is in [referral-check/docs/future.md](referral-check/docs/future.md).

## 1. Eval quality

- The first run (07:11Z) failed 2 thresholds: `pass_k` 0.850 and `recall_missing` 15 of 20. The misses were case-06, case-07 and case-13.
- Task 31 fixed case-06 and case-07 with one rule in the validate step. Two runs of the same code followed:
  - 13:26Z: `pass_k` 0.950 (PASS), `recall_missing` 20 of 20.
  - 13:55Z: `pass_k` 0.900 (FAIL), `recall_missing` 20 of 20. case-15 failed in 1 of 5 runs.
- So `pass_k` is at the edge of its target, and it moves by 0.050 between runs. case-13 (`ecg`) still misses in 5 of 5 runs.
- The rules-only baseline has a recall of 20 of 20, but it gives a false alarm on 40 of 40 complete referrals. The model gives 0 of 40.
- Next steps:
  1. Analyse case-13 next, then the case-15 flake. Analyse one miss at a time. A draft rule for case-13 (a `present` ECG whose quote only says "as usual" becomes `unclear`) was written in the stopped run. No eval measured it, so the lead took it out. Fix the cause in the prompt, the rules or the labels. Run `make eval` again with 5 runs.
  2. Do not tune until all thresholds pass. Each change needs a cause and a rerun.
  3. Add cases, so that one flaky run moves `pass_k` less. Get a second label set, so that the eval can compute the label agreement (kappa).
  4. Run the eval proof tasks that the close-out cut: 38-A1, 38-A2 and 29. They need one more `make eval` with a `date -u` pair. They also need the hashes of `cases.yaml`, `test.sha256` and `RESULTS.md`. The 07:11Z run is in `RESULTS.md` at commit `f58c18a`; the 13:55Z run is in the current `RESULTS.md`.
- Label review (task 5b-2, **[Assumption]**): 20 labels agree and 0 differ with the bundles and the rules (`referral-check/eval/label-review.md`). No case needs a label change. The owner check is still open. The owner has 4 steps:
  1. Remove the `unchecked` tag from each label in `referral-check/eval/cases.yaml`. The `unchecked` count changes to 0.
  2. Change the 5b-1 test in `referral-check/eval/test_cases.py` in the same commit.
  3. Record the case-17 decision in the S17 row of `referral-check/spec/10-decide-before-build.md`.
  4. Run `make eval-freeze APP=referral-check`.

## 2. Model time limit (R-M9)

- On the local route, the eval p95 was 8.5 s to 8.6 s before the fix. After the fix, it was 9.8 s to 10.9 s. The old limit was 4 s.
- The team set a new limit of 10 s as an **[Assumption]** (task 33, ADR 0003). The owner must confirm it, or choose a faster route.
- After a warm call, the 4 demo runs took 6.8 s to 11.8 s each, with `degraded: false` (ADR 0003). The margin is small.
- A cold warm call took 20.1 s. Run one warm call and one demo bundle before the live demo.
- Show the live fallback with the model stopped. The R-M9 tests prove it, but no person ran it live.

## 3. The 3-hour box

- The build took about 12 hours of clock time, not 180 minutes. The run paused for about 1.5 hours at the 5-hour usage limit.
- Causes:
  - The reviews added many follow-ups. The PM cut about 60 of them as duplicates, but each cut cost an agent run.
  - The eval ran 5 times. Each run took about 10 minutes on the local model.
  - QA sent tasks back 19 times in the last segment alone.
- Next steps:
  1. Start the clock with `make worklog-start` before the build.
  2. Let the PM cut at each stop point (45, 85 and 110 minutes) by the cut order in `referral-check/spec/5-delivery-plan.md`.
  3. Accept a new follow-up only when it fixes a failed acceptance criterion or a broken command.

## 4. Hours

- `make worklog-start` never ran, so the work log shows 0 build minutes. The total in `docs/hours.md` holds only the 40 preparation minutes.
- The rows hold 427 minutes of task effort. Rows are effort per task, not clock time.
- Next step: store one honest total for preparation plus build. Run `make worklog-prep`, check the minutes, then store them with `RECORD=1`.

## 5. Team workflow (`.claude/workflows/team-build.js`)

- The session loads agent types from the main checkout, not from the worktree. Each role agent failed once, and the script then ran it as a general agent. Install the role agents on `main`.
- A general agent can use every tool. The read-only roles (PM, EM, QA, compliance) do not edit files only because the prompt says so. Restrict their tools.
- A resume with changed args used no cached results. All agents ran again. Do not change the args on a resume.
- The run stopped at its limit of 30 rounds. The lead closed the last 3 tasks by hand.
- In the second close-out run, an agent rewrote `TODO.md` and deleted about 250 lines. QA then failed task 31 8 times, and the developer ran `make eval` 3 times. The lead stopped the run and restored the file from the last commit. Let the orchestrator edit only the 'Team tasks' section, and let the script check the line count of the file after each round.

## 6. Owner review

Review each item that the team decided for you:

- The **[Assumption]** rows in `referral-check/spec/10-decide-before-build.md`, S7 and S17 first.
- The decisions on tasks 39 (failed thresholds), 33 (time limit) and 5b-2 (labels) in `TODO.md`.
- The 9 ANSWERED rows in `referral-check/docs/reg-review.md`.
- The open items under "Decide yourself" in `TODO.md`.

## 7. Not built

- R-S2 and R-S3 (Shoulds) have no build. `make verify APP=referral-check` shows them as `not built`.
- ticket-radar gets the same team and steps in a later run.
