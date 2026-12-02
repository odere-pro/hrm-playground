# Rehearsals before the clock

**Bottom line:** an agent built all 24 Musts of both apps in throwaway copies. Referral-check took 891 agent seconds, ticket-radar 1,088. Time is not the risk. The risks are owner values the spec does not give, and tool noise. Both are now fixed or listed in `<app>/spec/10-decide-before-build.md`. The choice rule still gives **referral-check**.

## Rehearsal 1: two Musts per app (2026-12-02)

| Req | Kind | Read | Test | Code | Gates | Trace | Fix | Total (s) | Red gate runs |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| R-M1 | plain code | 15 | 35 | 35 | 29 | 0 | 7 | **121** | 1 |
| R-M5 | model | 28 | 14 | 31 | 21 | 0 | 15 | **109** | 2 |
| T-M1 | plain code | 16 | 13 | 13 | 29 | 4 | 0 | **75** | 2 |
| T-M4 | model | 0 | 27 | 17 | 21 | 0 | 0 | **65** | 0 |

It led to `make gates`, the masking fix for fixture names, and the R-M1 spec line.

## Rehearsal 2: full dress rehearsal (2026-12-02)

**Method:**

- One agent per app, in a clone of commit `5695760`, with `stage: build`.
- Each Must test first: read, test, code, `make gates`, `make verify`.
- `make time-mark` before each part.
- Real eval on the 3 sample cases with the local model `gemma4:e4b-mlx`, 5 runs.
- No `reviewer` agent: a subagent cannot start one.
- No human review time is in the numbers.

### Referral-check: seconds per Must

| Req | R-M1 | R-M2 | R-M3 | R-M4 | R-M5 | R-M6 | R-M7 | R-M8 | R-M9 | R-M10 | R-M11 | R-M12 | Sum |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Seconds | 86 | 83 | 45 | 78 | 69 | 54 | 33 | 36 | 43 | 71 | 221 | 72 | **891** |
| Red gate runs | 1 | 2 | 1 | 1 | 2 | 1 | 1 | 1 | 1 | 0 | 3 | 0 | 14 of 17 |

- Mean 74 s per Must; 60 s without R-M11.
- 9 of the 14 red runs came only from regcheck at `stage: build`: it needs the audit (R-M10) from the first Must.
- R-M11 was slowest: no contract for the eval task, then a crash in `wilson()` after all model calls.

### Ticket-radar: seconds per Must

| Req | T-M1 | T-M2 | T-M3 | T-M4 | T-M5 | T-M6 | T-M7 | T-M8 | T-M9 | T-M10 | T-M11 | T-M12 | Sum |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Seconds | 198 | 67 | 52 | 99 | 57 | 69 | 104 | 46 | 137 | 97 | 49 | 113 | **1,088** |
| Red gate runs | 2 | 1 | 2 | 2 | 2 | 2 | 2 | 1 | 2 | 2 | 0 | 1 | 18 of 23 |

- Mean 91 s per Must, median 83 s. The sum includes 27 s of real eval and 22 s of final check.
- 10 of the 18 red runs came only from regcheck at `stage: build`.
- T-M9 was slow: the alert contract and the design JSON disagreed.

### Eval on the sample cases (local model, 5 runs)

| App | Cases passing all 5 runs | Baseline | Calls | Latency p50 / p95 | Input tokens p50 | Output tokens p50 |
|---|---|---|---:|---|---:|---:|
| referral-check | 3 of 3 | rules-only 0 of 3 | 44 | 1.69 s / 2.01 s | 415 | 133 |
| ticket-radar | 3 of 3 | keywords 1 of 3 | 25 | 0.47 s / 0.64 s | 419 | 40 |

- Three cases are not a result. They prove that the pipeline runs end to end.
- The first cold referral call took 4,004 ms and hit the 4 s timeout. Warm the model before a demo.
- Ticket-radar thresholds for PII, injection and the stream were NO DATA: those cases do not exist yet.

## What the rehearsals found, and what changed

| Finding | Effect | Action |
|---|---|---|
| Regcheck matched skip folders such as `tmp` against the absolute path | Under `/private/tmp` it read no app code, so content checks passed without reading anything | Fixed in `reg-check` with a test |
| The masker missed Stockholm phone numbers (08 + 3+3+2 digits) | T-M2 "100% masked" failed | Fixed in `pii-guard` with a test |
| Regcheck red from the first Must at `stage: build` | 19 of 40 gate runs were noise | Build the audit early; see the delivery plans and the decide pages |
| `make verify` showed `traced` for an eval with NO DATA | Looked done when it was not | Trace reads the status per threshold |
| R-M7, R-M11, T-M12 could never show as traced | Verify could not reach 12 of 12 | Spec verify lines fixed |
| `wilson()` crashed on a bad count, far from the cause | One real-model run lost | `Count` checks its range when it is made |
| Planned names in backticks failed the harness test | 4 red runs | Planned names now sit on a `Planned:` line; the test ignores them |
| The test kits lacked deps, answer and fixture helpers | Copied code in 4 test files | Helpers and fixtures added; see the two `testkit.py` files |
| About 30 spec lines were owner values | Each cost a pause and a guess | Listed with the rehearsal guess in `<app>/spec/10-decide-before-build.md` |

## The choice rule

Both apps fit their core block with time left: about 15 agent minutes of 40 for referral-check, about 18 of 45 for ticket-radar. By the rule in [`spec/03-recommendation.md`](../spec/03-recommendation.md), when both fit, the choice is **referral-check**.

## Your drill

Agent seconds are a lower bound. The drill in [`docs/drill.md`](drill.md) times one requirement with you at the keyboard. Write your minutes here after the drill.

| Req | Your minutes | Date |
|---|---:|---|
| – | – | – |
