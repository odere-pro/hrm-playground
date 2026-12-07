# ADR 0003 (referral-check): Model time limit is 10 s on the local route

**Status:** Proposed, [Assumption] by the team, 2026-12-07. The owner reviews it.

## Context

- R-M9: if the model is down or too slow, the service returns a rules-only result with `degraded: true`.
- The limit was 4 s. The warm local model (`gemma4:e4b-mlx`) answers slower than that. Each live demo run then ended with `degraded: true`.
- `eval/RESULTS.md` has 3 runs. The warm p95 is 8.521 s, 8.590 s and 8.521 s. `RESULTS.md` reports p95 only, not a maximum.

## Options

- (A) Keep the local route and set the limit to 10 s.
- (B) Change to a faster model route.
- (C) Keep the 4 s limit. Every live call falls back to rules-only.

## Decision

A. Keep the local route. Set `MODEL_TIMEOUT_S` to 10.0 s in `refcheck/wiring.py`. This overrides the `models.yaml` default (R-M9 row in `spec/2-requirements.md`). ADR 0001 and the rules-only fallback do not change. No model changes, so `models.yaml` does not change.

## Consequences

- Highest warm p95 of the 3 runs: 8.590 s. Margin to the 10 s limit: 1.410 s. The margin is small. A slow call can still fall back to rules-only.
- Latency row in `spec/6-product.md`: the 2 s p95 target is kept and marked "not met on local route".
- Valid measurement: `RESULTS.md` (100 calls per run, warm model, 3 runs). The dress rehearsal p95 is lower and has fewer calls; it is not used for the decision.
- Cold start: the first cold call measured 8.1 s in the eval warm-up. This is below the 10 s limit, but a cold call can be slower than a warm call. Warm the model before a demo (`docs/demo.md`, step 0).
- Cause of the task 34 AC3 failure (task 54): the CLI does use `MODEL_TIMEOUT_S`. `main()` with no deps calls `default_deps()`, which builds the gateway with `timeout_s=MODEL_TIMEOUT_S`. At the task 34 run, that constant was 4.0 s in `refcheck/wiring.py`. A warm call takes about 7.7 s to 8.6 s (p50 7.65 s, p95 8.52 s in `RESULTS.md`). So the model call went above the limit, not the CLI start. The constant is now 10.0 s (option A).
- Proof: the test `test_cli_entry_uses_the_wiring_model_timeout` in `src/refcheck/test_degraded.py` calls `main(["check", ...], None)` with a fake model and asserts the gateway `timeout_s` equals `MODEL_TIMEOUT_S`.
- Measured, fix round 2, bundle-01, 1 run: exit 0, `degraded: true`, total time 11.177 s. CLI user CPU was 0.93 s and system CPU was 0.23 s. The run was not warm, because the permission system denied the warm call from `docs/runbook.md` section 3 twice. Model call time is not measured on its own. About 10 s of the 11.2 s is not CLI CPU, so the model call went above the 10 s limit. The CLI start is below 1.2 s CPU.
- Result: AC4 does not pass. `degraded: true` is recorded and the fallback is not changed. The owner decides option A with a higher limit, or option B (a faster route), after a warm run. Owner command: run the warm call from `docs/runbook.md` section 3, then `time uv run python -m refcheck check referral-check/data/synthetic/bundle-01.json` with `AUDIT_HMAC_KEY` set.
- The live proof is task 34.

## Measured after a warm call (close-out, 2026-12-07)

The lead ran these steps at 15:30 CET. The audit key was a throwaway value. The times are wall time, with the `uv run` start included.

| Step | Exit | Time | `degraded` | Key result |
|---|---|---|---|---|
| Warm call (`docs/runbook.md` section 3) | HTTP 200 | 20.1 s | – | The model was cold: it had stopped with the third eval run. |
| bundle-01 | 0 | 11.8 s | false | `complete: true`, 4 elements `present` |
| bundle-05 | 0 | 7.6 s | false | 1 element `missing` |
| bundle-16 | 0 | 6.8 s | false | 1 `conflict` finding |
| bundle-19 (injection) | 0 | 9.1 s | false | `complete: false`, 1 gap listed |

- Result: after a warm call, all 4 demo runs stay under the 10 s model limit. Task 34 passes.
- The first run after the warm call is the slowest. Run one demo bundle before the live demo.
- The p95 of the last eval run is 9.8 s (`eval/RESULTS.md`, 13:55Z), so the margin to 10 s is small. The owner decides if the limit stays (**[Assumption]**).

**Held by:** the R-M9 tests in `src/refcheck/test_degraded.py`, including the constant test.
