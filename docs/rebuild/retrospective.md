# Retrospective: the first build

**Bottom line:** the first build delivered `referral-check` and its gates are green. It took far more time than the plan. The plan was 180 min. The build took 988 clock min and 711 work min. The causes were loops, repeated evals and undecided values. The rebuild pack removes each cause with a rule.

**The new order answers these causes:** the input pack removes the undecided values (cause 6). One prompt per stage, a code gate per stage and a 2-round fix limit replace the loops (causes 1, 2, 9). Stage 8 allows 2 eval runs (cause 3). `PROGRESS.md` and a fresh session per stage replace chat memory (causes 4, 8).

The 988 clock min come from the time line in `docs/build-report.md`, section 3. The 711 work min are 988 min minus the waits and the eval runs. The waits are a usage-limit pause of 99 min and an idle gap of 108 min. The eval runs took about 70 min: about 7 runs at about 10 min. The harness build took about 340 min, from its final record.

## 1. What the first build delivered

| Check | Result | Source |
|---|---|---|
| `make check` | exit 0; 380 tests pass | `docs/build-report.md` |
| Original tasks | 11 of 14 meet all their criteria. 3 meet them in part | `docs/build-report.md`, section 2 |
| Regulation check | PASS 38, ANSWERED 15, SKIP 4, no FAIL | `docs/build-report.md` |
| Cases that pass in all 5 runs | 19 of 20 (95% CI 0.76 to 0.99) | `referral-check/eval/RESULTS.md` |
| `pass_k` | 0.950 in the last run. 0.900 in another run of the same code | `referral-check/spec/8-evidence.md` |
| False alarms on complete referrals | 0 of 40 | `referral-check/eval/RESULTS.md` |
| `recall_missing` | 20 of 20 after the fix. 15 of 20 before it | `referral-check/spec/8-evidence.md` |
| Model against baseline, elements correct | 395 of 400 against 205 of 400 | `referral-check/eval/RESULTS.md` |
| p95 latency, last eval | 2.403 s | `referral-check/eval/RESULTS.md` |
| p95 latency, earlier runs | 8.5 s, then 10.9 s after the fix | `docs/build-report.md`, section 4, item 12 |
| Model mutation score | 90.5% (gate 80%, target 90%) | `spec/01-shared/6-guardrails.md` |
| Models compared | 21 rows: 19 models and 2 chains | `docs/model-comparison.md` |
| Model choice | Local `gemma4:e4b-mlx` as default: passes every threshold, costs $0 per call, data stays on the machine | `docs/model-comparison.md` |

The p95 numbers differ between the two sources because the runs differ. The 2.4 s run is the last one. Do not mix the two.

## 2. Where the time went

Source: `docs/build-report.md`, section 4. The pack answers each cause.

| # | Cause in the first build | Size | What the pack does |
|---|---|---|---|
| 1 | Follow-up churn: reviews proposed many follow-ups | About 60 cut, most as duplicates | One card per PR. Follow-up cards exist only after a PM or EM rejection, one round per stage |
| 2 | QA send-backs | 166 of 217 checks failed | The code is the QA: `make check`, `verify`, `regcheck`. No QA agent re-checks them |
| 3 | Repeated eval runs | About 7 runs, about 10 min each | Stage 8 allows 2 runs. No eval inside a loop |
| 4 | Handovers: agents read more than 15 files | 63 handovers | Each prompt names its input file and its rules. One slice is 300 lines and 1 requirement ID |
| 5 | Agent types did not load | 7 roles failed once | Stage 0 enables the 7 plugins at project scope. `claude plugin list` checks them before stage 1 |
| 6 | Owner-only tasks blocked the finish | Tasks stayed open | The input pack holds every owner value. Stage 0 is the only owner step |
| 7 | Usage limit | 1 h 39 min pause | Code stops at 96 % of the budget and writes the resume step in `PROGRESS.md` |
| 8 | Resume cache misses | Every agent ran again | State lives in `PROGRESS.md`. A new run skips done cards |
| 9 | Round limit of 30 | 3 small tasks open | No round loop. At most 2 fix rounds per failure |
| 10 | An agent cut `TODO.md` by about 250 lines | Task 31 failed 8 times in QA | QA lists the changed files. A file outside the card fails the card |
| 11 | An unmeasured fix | Removed by the lead | A fix stays only after one eval run measured it |
| 12 | Model limit of 4 s too low | Every warm call fell back | The limit is 10 s from stage 5 (ADR 0002) (source: `referral-check/docs/adr/0003-model-time-limit-10s.md`) |

The delivery rules in the kit plan name the same lessons. Code is the QA. A task gets at most 2 fix rounds. A follow-up needs a failed acceptance check. No eval runs in the loop. State lives in files (source: plan Part B, table "Rules that keep time and context low").

## 3. The hours were not honest

- The reported hours said 40 min of preparation and 0 min of build clock. `make worklog-prep` showed 627 active minutes for the sessions of one worktree, but the owner had not stored the value (source: `docs/hours.md`).
- `make worklog-start` never ran. The build clock stayed at 0 (source: `docs/build-report.md`, task 13).
- The preparation and the harness build were larger than the 3 hours. The harness build alone took about 340 min (time analysis given with this task).

The pack fixes this. The workflow starts the clock in code at stage 6. The time logger measures each stage. Stage 10 prints one total. It also holds the table "Expected against measured" below.

## 4. What worked

Source: `docs/build-report.md`, section 5.

- **Code before model.** Code decides each finding. The case-06 fix was one code rule in the validate step. It was not a prompt change.
- **Gates.** `make check`, `make regcheck` and `make pii-scan` caught each problem before a commit.
- **Honest evidence.** The evidence page shows each failed number and the spread between runs.
- **Lead checks.** The lead ran each final check. This found the cut task file and the unmeasured fix.
- **Onboarding.** A developer agent followed `docs/onboarding.md`. It passed 13 steps and found 5 unclear points. The lead fixed all 5. The walk-through took about 5 min (source: `docs/build-report.md`, section 6).

## 5. What did not work, and stays open

| Item | State | Where it goes in the pack |
|---|---|---|
| case-13 is missed by almost every model. The ECG label is `unclear` | The label or the case needs the owner's review | Stage 8, evidence page |
| `pass_k` moves by 0.050 between runs of the same code. 0.950 passes, 0.900 fails | One more run does not settle it. More cases would | Stage 8 reports the spread |
| 20 synthetic cases from one author. No second label set, so no kappa | A limit, not a bug | Stage 8 lists it |
| Each model had 1 eval run. A 1-case difference is inside the noise | Run a model twice or more before a choice | Stage 3, model choice |
| 4 open-model licences are marked `verify:` | Open | Not in the pack |
| The 2.4 s latency holds for the local route on one machine | Production latency is not measured | Stage 9 marks it `expected` |

Sources: `docs/model-comparison.md` (findings and limits) and `referral-check/spec/8-evidence.md` (limits).

## 6. The rebuild: expected against measured

Stage 11 fills the last column after the first run of the pack. All "expected" values are estimates. They come from the block sizes of the first delivery plan (`referral-check/spec/5-delivery-plan.md`) and from the rehearsal (`docs/rehearsal.md`). No pack run has measured them.

| Stage | Expected (min) | Measured (min) |
|---|---:|---:|
| 0 Preflight | 5 | |
| 1 Brief to requirements | 15, prep | |
| 2 Compiled spec | 10, prep | |
| 3 Regulations, models, timetable | 15, prep | |
| 4 Repo, harness, CI | 20, prep | |
| 5 Team DX, design, test plan | 20, prep | |
| 6 Data and foundations | 35 | |
| 7 Core checks | 45 | |
| 8 Eval and one fix | 30 | |
| 9 Architecture, slides, demo | 30 | |
| 10 Log, hours, release | 15 | |
| **Preparation** | **80** | |
| **Clock** | **155, plus a 25-min buffer = 180** | |

Questions that the measured column answers:

1. Does the clock part fit in 180 min? If not, which spec went over, and was it a gate loop?
2. How many cards did code block after 3 failures?
3. How many gate failures needed a second fix round?
4. Is the preparation total below the first build's 627 active minutes?

## 7. Decisions for the next run of the pack

- Keep the order. Requirements before design, data before code, eval before slides.
- Run cards that share no file at the same time. Keep one card per PR and 300 changed lines at most.
- Move any stop-point failure to the cut order. Never cut the eval, the failure, the fallback or the work log.
- After the first run, replace each "expected" in the outline with the measured value.
