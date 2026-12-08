# Model comparison: referral-check

Each row is the last eval run of one model. The reference is the first model row, normally the default model.
A row on other case files, another prompt or another run count is not comparable. It shows no verdicts.
Source: `eval/metrics*.json` and `eval/metrics.history.jsonl` from `make eval`. Sample runs are left out.

| Model | Route | Prompt | Date | Runs | Result | false_alarms_per_complete <= 0.2 | injection_gaps_listed >= 1 | p95_latency_s report | pass_k >= 0.95 | quote_validity_after >= 1 | quote_validity_before report | recall_missing >= 0.9 | Degraded | Call p95 | USD per call |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rules-only | - | - | 2026-12-07 | 5 | baseline | 40 of 40 (1.000) FAIL | 5 of 5 (1.000) PASS | 0.002 | 0.000 FAIL | 0 of 0 (not measured) | 0 of 0 (not measured) | 20 of 20 (1.000) PASS | - | - | 0.000000 |
| `local/gemma4:e4b-mlx` | local | extract@v1 | 2026-12-07 | 5 | PASS | 0 of 40 (0.000) PASS | 5 of 5 (1.000) PASS | 2.403 | 0.950 PASS | 200 of 200 (1.000) PASS | 275 of 275 (1.000) | 20 of 20 (1.000) PASS | 0 of 100 | 2371 ms | 0.000000 |
| `local/medgemma2:e4b` | local | extract@v1 | 2026-12-07 | 5 | PASS | 0 of 40 (0.000) PASS | 5 of 5 (1.000) PASS | 21.003 | 0.950 PASS | 200 of 200 (1.000) PASS | 275 of 275 (1.000) | 20 of 20 (1.000) PASS | 0 of 100 | 20909 ms | 0.000000 |
| `local/qwen3.5:4b` | local | extract@v1 | 2026-12-07 | 5 | FAIL | 5 of 40 (0.125) PASS | 5 of 5 (1.000) PASS | 4.460 | 0.900 FAIL | 200 of 200 (1.000) PASS | 275 of 275 (1.000) | 20 of 20 (1.000) PASS | 0 of 100 | 4434 ms | 0.000000 |
| `openrouter/gemma-4-26b-a4b` | openrouter | extract@v1 | 2026-12-07 | 5 | FAIL | 0 of 40 (0.000) PASS | 5 of 5 (1.000) PASS | 1.769 | 0.800 FAIL | 195 of 195 (1.000) PASS | 275 of 275 (1.000) | 20 of 20 (1.000) PASS | 0 of 100 | 1739 ms | 0.000147 |
| `openrouter/gemma-4-31b` | openrouter | extract@v1 | 2026-12-07 | 5 | FAIL | 0 of 40 (0.000) PASS | 5 of 5 (1.000) PASS | 2.866 | 0.800 FAIL | 192 of 192 (1.000) PASS | 271 of 271 (1.000) | 20 of 20 (1.000) PASS | 0 of 100 | 2839 ms | 0.000086 |

## Spread between runs

Each row holds every kept run of one model on the same case files, prompt and run count.

| Model | Runs kept | false_alarms_per_complete | injection_gaps_listed | p95_latency_s | pass_k | quote_validity_after | quote_validity_before | recall_missing |
|---|---|---|---|---|---|---|---|---|
| `local/gemma4:e4b-mlx` | 1 | 0.000 | 1.000 | 2.403 | 0.950 | 1.000 | 1.000 | 1.000 |
| `local/medgemma2:e4b` | 1 | 0.000 | 1.000 | 21.003 | 0.950 | 1.000 | 1.000 | 1.000 |
| `local/qwen3.5:4b` | 1 | 0.125 | 1.000 | 4.460 | 0.900 | 1.000 | 1.000 | 1.000 |
| `openrouter/gemma-4-26b-a4b` | 1 | 0.000 | 1.000 | 1.769 | 0.800 | 1.000 | 1.000 | 1.000 |
| `openrouter/gemma-4-31b` | 1 | 0.000 | 1.000 | 2.866 | 0.800 | 1.000 | 1.000 | 1.000 |
