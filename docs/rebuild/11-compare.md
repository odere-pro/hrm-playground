# Stage 11: Compare the two builds

**Bottom line:** after the run, compare `referral-gap-check` (the clean-room build) with `referral-check` in this repo. The goal is a match in function and quality, not identical code. A script measures 5 views. The result is one page, `docs/compare.md`, with a verdict per view.

| Field | Value |
|---|---|
| Goal | A measured answer: does the clean-room build do the same job as well, in less time? |
| Input | This repo (`referral-check/`), `~/Git/referral-gap-check` at tag `v1.0.0`, the 20 synthetic bundles |
| Output | `scripts/compare_builds.py` with its test, `docs/compare.md`, `out/compare/*.json` |
| Who | The owner starts a Claude Code session in this repo. The clean-room deny rules do not apply here |
| Box | 30 min (expected), after the run, not on the clock |

This stage runs in `cgm-case-study`, not in the new repo. The clean room must not read this repo. Thus the comparison happens only after the run ends.

## The 5 views

| # | View | What the script measures | Match when |
|---|---|---|---|
| 1 | Function | Each CLI on the 20 bundles in 2 modes: rules-only (model off) and fake model. Per bundle and element: status, source, `degraded`, exit code | Rules-only: equal status for 80 of 80 elements. Each difference has a reason |
| 2 | Failure paths | Missing audit key, bad bundle, unmasked personal data, model time-out, injection case | Same exit code and the same result class in each build |
| 3 | Eval quality | `recall_missing`, `false_alarms_per_complete`, `quote_validity_after`, `pass_k`, `injection_gaps_listed`, `p95_latency_s` from both `RESULTS.md` files | Each threshold has the same pass or fail. Differences inside the run spread count as noise |
| 4 | Engineering | Test count, `make verify` traced Musts, mutation score, `make regcheck` counts, module size, PR count and size | Each Must traced in both. No FAIL in `regcheck`. Mutation 80 % or more |
| 5 | Time | Preparation, build and total minutes from both `hours.md` files; the timetable against the box of 180 min | The new build line is 180 min or less. If not, name the stage that went over |

The first build gives the reference numbers. It took 711 work min. `pass_k` was 0.950 and 0.900 in 2 runs. It had 0 of 40 false alarms, 19 of 20 stable cases and a p95 of 2.4 s on the last run. Sources: [retrospective.md](retrospective.md) and `referral-check/eval/RESULTS.md`.

## Clean-room check

The rebuild must not copy code. The script counts the non-blank lines of `src/` that occur in both builds, after it strips whitespace. It leaves out imports and lines of 20 characters or less. It reports the share and the 10 longest common lines. A share above 10 % is a flag for the owner to read. It is not a fail by itself: common library calls can match.

## Cards

| Card | Kind | Files |
|---|---|---|
| S11-script | code | `scripts/compare_builds.py`, `scripts/test_compare_builds.py`, `Makefile` (target `compare`) |
| S11-run | doc | `out/compare/*.json`, `docs/compare.md` (deps: S11-script) |

## What the cards do

1. **S11-script, test first.** `make compare NEW=~/Git/referral-gap-check` runs views 1, 2 and 4 and the clean-room check. It reads views 3 and 5 from the result files.
   - It writes one JSON file per view under `out/compare/`.
   - It calls each CLI as a subprocess with the fake model. It never imports code from the new build.
   - Tests use 2 small fake builds under `tests/fixtures/`. No network.
2. **S11-run.** Run the script. Write `docs/compare.md`:
   - One table per view: the old value, the new value, match yes or no, and the source file.
   - Each difference with its cause, or `unknown`.
   - The verdict per view: match, partial or no match. No overall "pass" word.
   - The lessons for the next run of the pack, and the measured column of the retrospective table.

## Acceptance commands

```bash
make compare NEW=~/Git/referral-gap-check
make check
ls out/compare/
```

## Done when

- Each command exits 0. `out/compare/` holds 5 view files and 1 clean-room file.
- `docs/compare.md` has a verdict for each of the 5 views, each number with its source.
- The clean-room share is stated. Each flagged line has a cause.
- The retrospective table "Expected against measured" holds the measured minutes.
