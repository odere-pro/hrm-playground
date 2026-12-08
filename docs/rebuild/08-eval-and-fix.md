# Stage 8: Eval and one fix

**Bottom line:** one eval pod runs the eval once and reads the misses. It analyses one failure, fixes it in code and runs the eval a second time. A doc pod writes the evidence page from both results. Report the spread between the runs. Do not loop until green.

| Field | Value |
|---|---|
| Goal | Proof of how well the check works, with one real failure, its cause and its fix |
| Input | `spec/07-core-trace.md`, `eval/cases.yaml`, `eval/test.sha256`, `eval/thresholds.yaml` |
| Output | `eval/evaltask/`, `eval/RESULTS.before.md`, `eval/RESULTS.md`, `eval/calls.jsonl`, `spec/08-evidence.md` |
| Pods | 1 eval pod, then 1 doc pod |
| Box | 30 min (expected). One eval run on the local model took about 10 min in the first build. The later run had a p95 of 2.4 s per call |
| Stop point | Minute 120: the eval ran |
| Next stage reads | `spec/08-evidence.md` |

## Cards

| Card | Kind | Req | Files | Deps |
|---|---|---|---|---|
| S8-adapter | code | R-M11 | `eval/evaltask/`, `tests/test_evaltask.py` | |
| S8-run1 | code | R-M11 | `eval/RESULTS.before.md`, `eval/calls.jsonl` | S8-adapter |
| S8-fix | code | R-M12 or the failing ID | the module of the cause step, its test | S8-run1 |
| S8-run2 | code | R-M11 | `eval/RESULTS.md`, `eval/calls.jsonl` | S8-fix |
| S8-evidence | doc | R-M11 | `spec/08-evidence.md` | S8-run2 |

The eval cards run one after the other. The deps force it. The CI of an eval PR uses the fake model. The real eval runs on the laptop, and its result files go into the PR.

## Rules for this stage

These rules come from the causes of the long first build.

1. **Two eval runs, no more.** The first build ran the eval about 7 times. Several runs only proved an older run again.
2. **No eval inside a fix loop.** The eval runs only in S8-run1 and S8-run2.
3. **Accept the result.** A failed threshold stays in `RESULTS.md` (decision S22).
4. **Tune on dev only.** The test split is only reported. QA checks `eval/test.sha256` before and after.
5. **Code before model.** Fix the failure in code when code can check it. In the first build, the fix was one code rule in the validate step, not a prompt change.
6. **Never edit** `eval/thresholds.yaml`, the labels in `eval/cases.yaml` or `eval/test.sha256`.
7. **Warm the model first.** A cold call took 8.1 s and 9.2 s in the first build.

## The eval command

```bash
make eval TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only \
  SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes RUNS=5
```

The adapter has an async task (not `run_sync`), a rules-only baseline task, a scorer and notes. The scorer computes `recall_missing`, `false_alarms_per_complete` (a share), `quote_validity_before` and `quote_validity_after`, `injection_gaps_listed`, `pass_k` over 5 runs, `p95_latency_s` and `elements_correct`. It uses the `eval-kit` helpers.

## What the evidence page holds

- Date, model, route, prompt version, command.
- Counts ("19 of 20"), not only shares. A 95 % Wilson interval on each count.
- The rules-only baseline next to the model, on the same cases.
- Every miss, listed.
- One failure analysed: output, cause, the pipeline step (mask, extract, validate or merge), fix, rerun.
- The spread between the two runs, and one line that says which differences are noise.
- The limits: one model, one prompt version, 20 synthetic cases, no second label set.

If no model miss appears, say so. Show the baseline failures. Do not invent a failure.

First-build numbers, for comparison in stage 11 only: before the fix `recall_missing` was 15 of 20 and `pass_k` was 0.850. After the fix, two runs of the same code gave `pass_k` 0.950 and 0.900.

## Acceptance commands

```bash
shasum -a 256 -c eval/test.sha256
make check
make verify
git diff --stat origin/main -- eval/thresholds.yaml eval/test.sha256
```

## Done when

- `RESULTS.before.md` and `RESULTS.md` both exist, from 2 runs of 100 calls each.
- `RESULTS.md` holds a baseline column, an interval per count and a list of every miss.
- `spec/08-evidence.md` holds one analysed failure with output, cause, fix and rerun.
- `git diff --stat` shows no change in `thresholds.yaml` and `test.sha256`.
- `make verify` traces R-M11 and R-M12. A traced requirement can show `eval failed`. That is an honest result.
