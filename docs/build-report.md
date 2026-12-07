# Build report: referral-check with the agent team

**Bottom line:** the team built referral-check, and the gates are green. Of the 14 original tasks, 11 meet all their acceptance criteria (AC). The other 3 meet them in part. The build took about 16.5 hours of clock time, not 3 hours. The main causes were follow-up churn, repeated eval runs and two workflow failures. The lead closed the last steps by hand.

## 1. Result in numbers

| Check | Result |
|---|---|
| `make check` | exit 0; 380 tests pass |
| `make verify APP=referral-check` | exit 0; R-M1 to R-M12 each have 1 or more tests; 10 show `traced`, R-M5 and R-M11 show `eval failed` |
| `make regcheck REG=all APP=all` | PASS 38, ANSWERED 15, SKIP 4, no FAIL. No violations found by these checks. |
| `make export APP=referral-check` | 647 files; no `.docx` file, no `.env` file |
| Compliance officer | `pass: true`; red lines CL-1 to CL-9 held |
| Demo, 4 bundles after a warm call | exit 0 each; `degraded: false` each; 6.8 s to 11.8 s each |
| Eval before the fix (07:11Z) | `pass_k` 0.850 FAIL; `recall_missing` 15 of 20 FAIL |
| Eval after the fix (13:26Z) | `pass_k` 0.950 PASS; `recall_missing` 20 of 20 PASS |
| Eval after the fix (13:55Z) | `pass_k` 0.900 FAIL; `recall_missing` 20 of 20 PASS |

The two runs after the fix used the same code. So `pass_k` moves by 0.050 between runs, and it is at the edge of its target.

## 2. Original tasks against their AC

"Met" means that the lead checked each AC with a command or a file. "Part" means that one or more AC are not met.

| # | Task | Status | Evidence, and each AC that is not met |
|---|---|---|---|
| 1 | `make brief` | Met | `make brief` exits 0: "hash: match", "markers: 0". The test in `scripts/test_scripts.py` plants a marker. The hash is in `spec/00-brief/7-source-check.md`. |
| 2 | Runbook | Part | `docs/runbook.md` has 6 steps: brief, setup, warm call, demo, eval, work log and export. Not met: the spec, decide, data, build and present steps have no section. The steps give no example work-log row. |
| 3 | Decide page | Met | 17 rows, each marked **[Assumption]**. The AC asked for 15 rows. The page had 16 rows before the close-out, and row S22 came from the close-out. |
| 4 | Port map | Met | `out/team/port-map.md` has a row for each file. The `out/` folder is not in git, so the commit does not hold it. |
| 5 | Synthetic data | Met | `referral-check/data/generate.py`, 20 bundles, `eval/cases.yaml`. Tests cover the seed, the tag counts, the 15/5 split and FHIR validity. `make pii-scan` and `make label-check` are green. |
| 6 | Port R-M1, R-M2, R-M10 | Met | `make verify` shows each as `traced`. |
| 7 | Port R-M3, R-M8 | Met | `make verify` shows each as `traced`. |
| 8 | Port R-M4, R-M5, R-M6 | Met | Planted personal data never reaches the fake model (privacy tests). R-M5 shows `eval failed` in the last run; see task 10. |
| 9 | Port R-M7, R-M9, R-M12 | Met | 10 tests use `failing_model` or `hanging_model` and expect `degraded: true`. `validate/test_injection.py` holds the injection tests. |
| 10 | Eval harness, R-M11 | Part | `RESULTS.md` holds each threshold name, the rules-only baseline and each miss. The analysed miss (case-06) is in `spec/8-evidence.md`. Not met: R-M11 shows `eval failed`, because `pass_k` failed in the last run. |
| 11 | Presentation | Met | `docs/slides.md` has 12 slides. The numbers match the eval runs and the gate output. |
| 12 | Future plans | Met | `docs/future.md` names R-S1 to R-S3, CDS Hooks, HL7, the DPIA, the async check and the ticket-radar build. |
| 13 | Work log | Part | The work log renders: 65 rows, 488 minutes in rows. Not met: the hours are not one honest total. `make worklog-start` never ran, so the build clock shows 0 minutes. |
| 14 | Final gate | Met | The lead ran each gate; see section 1. |

The close-out added more work. The team decided owner tasks 39, 33 and 5b-2 as **[Assumption]** rows. The lead cut tasks 38-A1, 38-A2 and 29 to `FUTURE-PLANS.md`.

## 3. Time line

| Time (CET) | Event |
|---|---|
| 6 Dec, 23:21 | The build clock starts. |
| 7 Dec, 00:00 | The lead adds the PM and EM sync loop, because the owner asked for it. |
| 01:22 to 03:01 | Pause: the 5-hour usage limit reached 90%. |
| 08:30 | Owner decision: evals are optional. The lead moves 6 eval tasks to an optional lane. |
| 11:17 | The run stops at its limit of 30 rounds. The lead closes tasks 48, 44 and 14 by hand. |
| 11:22 | Commit `f58c18a`; the owner pushes it to `main`. |
| 13:10 to 14:08 | Close-out run 1: the team decides tasks 33 and 5b-2. The lead stops the run to cut the eval proof tasks. |
| 14:12 to 15:19 | Close-out run 2: task 31 fixes case-06. An agent then cuts `TODO.md`. The lead stops the run. |
| 15:20 to 15:50 | The lead restores `TODO.md`, runs the demo and the gate, and commits `05122d5`. |

## 4. Bottlenecks and problems

1. **Follow-up churn.** The reviews and QA proposed many follow-ups. The PM cut about 60 of them, most as duplicates. Each proposal and each cut cost one or two agent runs. Many duplicates were copies of one owner task (34), sent again in each round.
2. **QA send-backs.** QA failed 166 of 217 task checks over the 3 runs. Many failures were AC that only the owner could prove, or AC that asked for proof of an older run.
3. **Repeated eval runs.** The eval ran about 7 times. Each run takes about 10 minutes on the local model, and the rounds wait for it. Several runs only proved an older run again.
4. **Handovers.** Agents handed over their work 63 times, because they read more than 15 files. Each handover starts a new copy of the role.
5. **Agent types did not load.** The session loads agent types from the main checkout, which did not have the 7 role files. Each role failed once and then ran as a general agent. A general agent can use every tool, so the read-only roles were read-only only by their prompt.
6. **Owner tasks blocked the finish.** Tasks that only the owner could do (label check, thresholds, demo) stayed open. The run could not reach `finished` until the owner decided how to close them.
7. **Usage limit.** The run paused for 1 hour 39 minutes at 90% of the 5-hour limit. A 3-minute usage guard parked and resumed the run.
8. **Resume cache misses.** A resume with changed args used no cached result. Every agent ran again, also the plan step.
9. **Round limit.** The first run stopped at its limit of 30 rounds, with 3 small tasks open.
10. **Task file cut.** In close-out run 2, an agent rewrote `TODO.md` and deleted about 250 lines. QA then failed task 31 8 times. The developer started task 31 3 times, and each attempt ran the eval. The lead restored the file from the last commit.
11. **Unmeasured fix.** The stopped run left a second fix for case-13. No eval measured it, so the lead took it out. It is the next item in `FUTURE-PLANS.md`.
12. **Model speed.** The local model is slow. Its p95 rose from 8.5 s to 9.8 s and 10.9 s after the fix. The 4 s limit was too low, and the 10 s limit has a small margin.

## 5. What worked

- **Code before model.** Code decides each finding. The case-06 fix was one code rule in the validate step, not a prompt change.
- **Gates.** `make check`, `make regcheck` and `make pii-scan` caught each problem before a commit. The privacy hooks blocked personal data in messages.
- **Honest evidence.** The slides and the evidence page show each failed number and the spread between runs.
- **Lead checks.** The lead ran each final check and did not trust the agent summaries. This found the cut task file and the unmeasured fix.

## 6. Onboarding test

A developer agent followed [onboarding.md](onboarding.md) on commit `05122d5`, from section 1 to section 9. The agent had no other guide.

- 13 steps passed. The agent did not run the warm call, because the permission system refused it. It skipped the Ollama install and the 10-minute eval, as its brief said.
- In section 7, its test failed first, then passed, and `make check` exited 0. The agent then deleted the test.
- It found 5 unclear points. Two were a runbook section name and the `verify` text. The others were the place of the warm call, the place of a new test and a test count that changes. The lead fixed all 5 points.
- The walk-through took about 5 minutes.

## 7. Next steps

The open work is in [FUTURE-PLANS.md](../FUTURE-PLANS.md). The workflow fixes are in section 5 of that file.
