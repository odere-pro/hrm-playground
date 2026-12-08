# 3. Model choice

**Bottom line:** keep the local model `local/gemma4:e4b-mlx` as the default. It passes every threshold, has a p95 of 2.4 s, costs $0 per call and keeps the data on the machine.

Source: `docs/model-comparison.md`, `docs/model-benchmark.csv`. The full table is in [model-choice.md](model-choice.md).

p95 means 95% of calls are faster than this value. A chain is an ordered list of models: if step 1 fails or is slow, step 2 answers.

## Decision

| Use | Choice | Result | p95 | Cost per 1,000 referrals |
|---|---|---|---|---|
| Default, no flag | `local/gemma4:e4b-mlx` | Pass, 19 of 20 | 2.4 s | $0.00 |
| `CHAIN=1` | `deepseek-v4-flash`, `gemma-4-26b-a4b-parasail`, local Gemma | Pass, 19 of 20 | 2.5 s | $0.08 |
| `CHAIN=2` | `gemma-4-26b-a4b-parasail`, `mistral-small-3.2-24b`, local Gemma | Pass, 19 of 20 | 1.6 s | $0.12 |

## Models not chosen

- `medgemma2:e4b`: same result, but 20 of 100 calls took more than 10 s (p95 20.9 s), and the licence is stricter.
- `gpt-6.2-sol`, `gemini-4-neon`, `gemini-3.8-flash`: they pass, but their weights are closed. They serve as comparison only.
- 3 models did not run. Their rows say nothing about quality.

## Limit

Each model ran 1 eval on 20 synthetic cases, with 5 runs. A difference of 1 case is within the noise between runs. Earlier runs of the same Gemma gave `pass_k` 0.950 and 0.900.

## Why local first

Patient-shaped data stays on the machine. The chains send synthetic data only. All chain models have open weights.
