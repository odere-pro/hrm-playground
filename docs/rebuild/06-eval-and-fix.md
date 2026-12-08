# Spec 06: Eval and fix

**Bottom line:** run the eval once. Read the misses. Analyse one failure, fix it in code, and run the eval a second time. Keep both results. Report the spread between the two runs. Do not loop until green.

| Field | Value |
|---|---|
| Number | 06 |
| Goal | Proof of how well the check works, with one real failure, its cause and its fix |
| Input | `referral-check/spec/05-core-trace.md` (output of spec 05), `eval/cases.yaml`, `eval/test.sha256`, `eval/thresholds.yaml` |
| Output | `referral-check/eval/RESULTS.before.md`, `referral-check/eval/RESULTS.md`, `referral-check/eval/calls.jsonl`, `referral-check/spec/06-evidence.md` |
| Time box | 25 min (expected). It holds 2 eval runs. The first build measured about 10 min for one run on the local model (source: `docs/build-report.md`, bottleneck 3). The later run had a p95 of 2.4 s per call (source: `referral-check/eval/RESULTS.md`). Expected run time: 4 to 10 min |
| Next spec reads | `referral-check/spec/06-evidence.md` |

## Rules for this spec

These rules come from the causes of the long first build (source: `docs/build-report.md`, section 4).

1. **Two eval runs, no more.** The first build ran the eval about 7 times. Several runs only proved an older run again.
2. **No eval inside a loop.** The agent runs the eval when this spec says so.
3. **Accept the result.** A failed threshold stays in `RESULTS.md`. Decision S22: do not loop until all thresholds pass.
4. **Tune on dev only.** The test split is only reported. The agent checks the hash of `eval/test.sha256` before and after.
5. **Code before model.** Fix the failure in code when code can check it. In the first build, the fix was one code rule in the validate step, not a prompt change (source: `referral-check/spec/8-evidence.md`).
6. **The owner owns `eval/thresholds.yaml`.** The agent never edits it.
7. **Warm the model first.** The first call is slow. A cold call took 8.1 s and 9.2 s in the first build.

## What the report holds

Source of the shape: `referral-check/spec/4-data-and-eval.md`.

- Date, model, route, prompt version, command.
- Counts ("19 of 20"), not only percentages. A 95% Wilson interval (a confidence interval for a share) on each count.
- The rules-only baseline next to the model, on the same cases.
- Every miss, listed.
- One failure analysed: output, cause, fix, rerun.
- The spread between the two runs, and one line that says which numbers are noise.

First-build numbers, for comparison only (source: `referral-check/spec/8-evidence.md`): before the fix `recall_missing` was 15 of 20 and `pass_k` was 0.850. After the fix, two runs of the same code gave `pass_k` 0.950 and 0.900. The spread was 0.050. Your numbers will differ. Do not copy them.

## Prompt to paste

```text
Read AGENTS.md, referral-check/spec/05-core-trace.md, eval/cases.yaml
and referral-check/spec/03-frame.md. Load the eval-run skill.
Never read any .env file. Never edit eval/thresholds.yaml, eval/cases.yaml
labels or eval/test.sha256.

Task: run the eval, find one failure, fix it, run again.

1. Write the eval adapter test first, in referral-check/eval/evaltask/:
   task.py (an async task that calls the wiring on one bundle; do not use
   run_sync), a rules-only baseline task, scorer.py and notes.py. The
   scorer computes: recall_missing, false_alarms_per_complete (a share, S13),
   quote_validity_before and after, injection_gaps_listed, pass_k over 5
   runs, p95_latency_s, elements_correct. Use the eval-kit helpers.
2. Check the hash: shasum -a 256 -c referral-check/eval/test.sha256.
3. Warm the model. Then run the eval once:
   make eval APP=referral-check TASK=evaltask.task:run_check \
     BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score \
     NOTES=evaltask.notes:app_notes RUNS=5
   Copy eval/RESULTS.md to eval/RESULTS.before.md.
4. Read every miss. Pick one failure from the dev split. Write the
   output, cause, fix in referral-check/spec/06-evidence.md. Name the
   pipeline step that holds the cause: mask, extract, validate or merge.
5. Write the fix test first. Fix in code if code can check the rule.
   Change the prompt only if code cannot. Do not touch the test split.
6. Run make check. Run the eval a second time. Check the hash again.
7. In spec/06-evidence.md add: both result tables, the spread between the
   runs, each remaining miss, and the limits (one model, one prompt
   version, 20 synthetic cases, no second label set).
   If no model miss appears, say so. Show the baseline failures. Do not
   invent a failure. Ask the owner whether to add a harder dev case.
8. Add one work-log row. Do not commit.
```

## Gate

```bash
shasum -a 256 -c referral-check/eval/test.sha256
make check; echo "exit $?"
make verify APP=referral-check; echo "exit $?"
git diff --stat HEAD -- referral-check/eval/thresholds.yaml referral-check/eval/test.sha256
grep -c "^| " referral-check/eval/RESULTS.md
```

`make eval` itself exits 1 when a threshold fails. Read its output. A failed threshold does not block this spec (rule 3).

## Done when

- `eval/RESULTS.before.md` and `eval/RESULTS.md` both exist, from 2 runs of 100 calls each (20 cases times 5 runs).
- `RESULTS.md` holds a baseline column, an interval per count and a list of every miss.
- `06-evidence.md` holds one analysed failure with output, cause, fix and rerun.
- `git diff --stat` shows no change in `thresholds.yaml` and `test.sha256`.
- `make verify` traces R-M11 and R-M12. A traced requirement can show `eval failed`. That is an honest result.
- The report says which differences between the two runs are noise.
- Stop point: at minute 110 of the clock, the eval ran. If not, stop building and run it.

## Open items to pass to the next specs

Write these in `06-evidence.md` under "Next":

- Each case that the model misses in all 5 runs. Is the label wrong, or is the case hard? The first build left this open for case-13 (source: `docs/model-comparison.md`, finding 1).
- The p95 latency against the 2 s target in the product spec. The first build missed it (8.5 s) and said so (source: `referral-check/spec/8-evidence.md`).
- Optional, not on the clock: other models. `make eval APP=referral-check MODEL=<ref>` or `CHAIN=1` costs tokens and needs `ROUTER_API_KEY` in `~/Git/.env`. The owner approves each run. The first build ranked 21 rows (19 models and 2 chains) and kept the local model as default (source: `docs/model-comparison.md`).

## Log step

```bash
make worklog-add APP=referral-check REF=S06 TASK="Eval and fix" \
  TOOL="Claude Code (Sonnet), make eval, eval-run" ASKED="eval twice, analyse one miss" \
  GOT="RESULTS before and after, 06-evidence.md" DECISION="kept|changed: <note>" \
  WHY="<reason>" MIN=<measured minutes> NOT_DELEGATED="thresholds, which failure to analyse"
```
