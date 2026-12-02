---
name: eval-run
description: "Run an app's eval set against a model, compare with the last result and the rules-only baseline, and write eval/RESULTS.md with counts and every miss. Use after a change to a prompt, a model in models.yaml, the masking, or the merge rules, or when asked how well an app works."
argument-hint: "<app> [role=model-ref]"
allowed-tools: Read, Glob, Grep, Bash(make eval*), Bash(make test-model*), Bash(uv run python*)
---

# eval-run

Evaluate the exact stack you ship: the gateway, settings and prompt version in use.

## Steps

1. Check that `<app>/eval/cases.yaml` and `<app>/eval/thresholds.yaml` exist. If not, stop: the owner labels cases.
2. Run `uv run python -m caseshared.evals.labels check --app <app>`. If it exits 1, stop and show each problem to the owner.
3. Do not run `labels freeze` yourself. The owner freezes the test split once, after labelling.
4. Run `make eval APP=<app>`, or the command below. It uses 5 runs per case by default.

   ```bash
   uv run python -m caseshared.evals.run --app <app> --runs 5 \
     --task <module:function> --baseline <module:function> [--scorer <module:function>] \
     --model <model-ref> --route <route> --prompt-version <prompt@vN>
   ```

5. If the runner stops with "held-out test cases changed", stop. Tell the owner. Do not refreeze.
6. Read `<app>/eval/RESULTS.md`. The runner writes the run facts, counts, Wilson intervals, pass^k, verdicts and every miss.
7. Compare with the last result and the baseline. A drop on any held-out case is a finding, even if the mean rises.
8. Pick one failure: output → cause → fix → rerun. Keep the before and after.
9. For a model comparison, change the role in `models.yaml` on a branch, never in place.

Exit codes of the run: 0 all thresholds pass, 1 a threshold fails or has no data, 2 the eval cannot start.

## Rules

- Never edit labels or thresholds to make a run pass.
- OpenRouter runs use synthetic data only and the route's `zdr` settings.
- Five runs of one case are not five cases: report per case.
