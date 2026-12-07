# AGENTS.md: evals

Eval metrics, the eval runner and the label checks. Each app plugs in its own task and scorer.

| Public names |
|---|
| `pass_at_k_all`, `cohen_kappa`, `wilson`, `percentile`, `recall`, `Case`, `CaseFile`, `ThresholdFile`, `EvalError`, `load_cases`, `load_thresholds`, `held_out_digest`, `check_frozen`, `CaseScore`, `Count`, `f1`, `EvalPlan`, `RunInfo`, `run_eval`, `run_task`, `exact_match`, `label_agreement`, `traced`, `Traced`, `CallStat` |

## Rules

- **Report counts with every rate,** for example "17 of 19", and the Wilson interval.
- **Five runs of one case are not five cases.** Use `pass_at_k_all` for consistency.
- **The owner writes labels and thresholds.** An agent never edits them to make a run pass.
- **The test split is frozen.** `labels freeze` writes `eval/test.sha256`. The runner refuses a changed or missing digest.
- **Deterministic order:** cases run in id order, one call at a time. Tests inject the clock and the timer.
- **A task error is a miss,** not a crash. The miss names the error type only, never content.
- **Samples are not results.** A run whose cases are all `sample: true` writes `RESULTS.sample.md` and `calls.sample.jsonl`, never `RESULTS.md`; `make verify` reads only `RESULTS.md`.
- **Kappa needs a second label set.** A case may carry `second:` (element -> label from the second labeller). The report prints Cohen's kappa over elements both label, with n. No `second:`, no kappa. Never invent labels.
- **Run notes are generic here.** `RESULTS.md` has a `Run notes` list: run size, warm-up time (`--warm-up`), shasum S0 and S1 of `test.sha256`, `cases.yaml` and `thresholds.yaml`, failed thresholds. An app adds its own lines with `--notes module:function` of `(report, cases) -> lines`. No app rule ID lives in `shared/`.
- **Calls hold numbers only.** `calls.jsonl` keeps task, case id, run, model label, tokens, latency_ms and degraded per call. Never text.

## Contracts

- Task: `async def task(case: Case) -> object`. It gets `case.input` and `case.bundle`. To record usage, return `traced(output, *gateway_results)`; the scorer still gets `output`.
- Scorer: `def score(case: Case, output: object) -> CaseScore`. `CaseScore.counts` maps a metric name to `Count(hits, total)`.
- `Count` refuses `hits < 0`, `hits > total` and non-int values when it is made, so a scorer bug fails in the scorer, not in `wilson()`. Pass `metric="name"` to name it in the error.
- F1 as a Count: `f1(tp, fp, fn)` gives `Count(2·TP, 2·TP + FP + FN)`. Its rate is F1, but it is not a proportion of cases, so read its Wilson interval as a rough guide only. The same holds for any rate whose total is not a number of trials.
- The runner adds `pass_rate`, `pass_k` (k = runs) and `p95_latency_s`. Each scorer count becomes a metric of the same name.
- A threshold has `min` or `max`, or `report: true`, and `req: <ID>` or a list of IDs.
- A threshold without a metric value is `NO DATA` and fails the run.

## Commands

- `python -m caseshared.evals.labels check --app <app>`: exit 1 with one line per problem.
- `python -m caseshared.evals.labels freeze --app <app>`: write `eval/test.sha256`.
- `python -m caseshared.evals.run --app <app> --runs 5 --task <module:function> [--baseline <module:function>] [--scorer <module:function>] [--notes <module:function>] [--warm-up] [--model ...] [--route ...] [--prompt-version ...]`.
- Run exit codes: 0 all thresholds pass, 1 a threshold fails, 2 the eval cannot start.
- `python -m caseshared.evals.cost --app <app> [--sample]`: per model, n, tokens per call, cost per call and per 1,000 calls, p50/p95 latency. Prices come from `models.<label>.price: {input_usd_per_mtok, output_usd_per_mtok}`; no price prints `no price`. Exit 2 when there are no calls.

## Files

- `metrics.py` + `test_metrics.py`: plain metrics.
- `cases.py`: case and threshold schemas (`extra="forbid"`), loading, the held-out digest (an absent `second` is left out, so old freezes hold).
- `labels.py` + `test_labels.py`: label checks, `label_agreement` (kappa), and the `check` and `freeze` CLI.
- `calls.py`: `traced`, `CallStat`, and the `calls.jsonl` reader and writer.
- `cost.py` + `test_cost.py`: the cost and latency CLI.
- `runner.py` + `test_runner.py`: runs, metrics, threshold verdicts.
- `notes.py` + `test_notes.py`: generic run notes, file hashes, warm-up call, `RunFacts`.
- `report.py`: renders `eval/RESULTS.md` or `eval/RESULTS.sample.md`.
- `run.py`: the eval CLI.

## Check

`make test-fast ARGS="-k 'metrics or runner or labels or cost'"`.
