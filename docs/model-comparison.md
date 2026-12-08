# Model benchmark: referral-check extract role

**Bottom line:** keep the local model `local/gemma4:e4b-mlx` as the default. It passes every threshold, has a p95 of 2.4 s, costs nothing per call and keeps the data on the machine.

## Final decision

| Use | Choice | Why |
|---|---|---|
| Default, no flag | `local/gemma4:e4b-mlx` | Pass, 19 of 20, p95 2.4 s, $0, data stays on the machine |
| OpenRouter with a local last resort | `CHAIN=1`: `deepseek-v4-flash` → `gemma-4-26b-a4b-parasail` → local Gemma | Pass, 19 of 20, p95 2.5 s, $0.08 per 1,000 referrals, open weights only |
| Second chain | `CHAIN=2`: `gemma-4-26b-a4b-parasail` → `mistral-small-3.2-24b` → local Gemma | Pass, 19 of 20, p95 1.6 s, $0.12 per 1,000 referrals, open weights only |
| Not chosen | `medgemma2:e4b` | Same quality as Gemma, but 20 of 100 calls over 10 s and a stricter licence |
| Comparison only | `gpt-6.2-sol`, `gemini-4-neon`, `gemini-3.8-flash` | They pass, but their weights are closed |

- Every passing model misses case-13 except the 2 closed models with 20 of 20. Review the case-13 label next.
- Each model ran 1 eval. A difference of 1 case is within the noise between runs.
- Dates: 7 and 8 Dec 2026. Each eval: 20 synthetic cases, 5 runs, prompt `extract@v1`.

## Benchmark scoreboard

Code builds this table from the last eval run of each model: `make eval-benchmark APP=referral-check`. Do not edit it by hand.

The same command writes every tested model, with 23 columns, to [model-benchmark.csv](model-benchmark.csv). Open it in a spreadsheet to sort or filter.

<!-- benchmark:start -->
| Rank | Model | Maker | Weights | Runs on | Verdict | Stable cases | False alarms | Call p95 | Cost per 1,000 referrals | Run date |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `openrouter/gpt-6.2-sol` | OpenAI | closed | OpenRouter | Pass | 20 of 20 | 0 of 40 | 2.5 s | $2.16 | 2026-12-07 |
| 2 | `openrouter/gemini-4-neon` | Google | closed | OpenRouter | Pass | 20 of 20 | 0 of 40 | 9.9 s | $9.83 | 2026-12-08 |
| 3 | `chain-2` | - | - | OpenRouter | Pass | 19 of 20 | 0 of 40 | 1.6 s | $0.12 | 2026-12-08 |
| 4 | `local/gemma4:e4b-mlx` | Google | open | local | Pass | 19 of 20 | 0 of 40 | 2.4 s | $0.00 | 2026-12-07 |
| 5 | `chain-1` | - | - | OpenRouter | Pass | 19 of 20 | 0 of 40 | 2.5 s | $0.08 | 2026-12-08 |
| 6 | `openrouter/gemini-3.8-flash` | Google | closed | OpenRouter | Pass | 19 of 20 | 0 of 40 | 3.7 s | $0.79 | 2026-12-08 |
| 7 | `openrouter/gemma-4-31b` | Google | open | OpenRouter | Pass, too slow | 19 of 20 | 0 of 40 | 12.8 s | $0.13 | 2026-12-07 |
| 8 | `local/medgemma2:e4b` | Google | open | local | Pass, too slow | 19 of 20 | 0 of 40 | 20.9 s | $0.00 | 2026-12-07 |
| 9 | `openrouter/gemma-4-26b-a4b-parasail` | Google | open | OpenRouter | Fail | 18 of 20 | 0 of 40 | 1.7 s | $0.12 | 2026-12-07 |
| 10 | `openrouter/deepseek-v4-flash` | DeepSeek | open | OpenRouter | Fail | 18 of 20 | 0 of 40 | 3.6 s | $0.08 | 2026-12-08 |
| 11 | `openrouter/nemotron-3-super-120b` | NVIDIA | open | OpenRouter | Fail | 18 of 20 | 0 of 40 | 3.8 s | $0.27 | 2026-12-08 |
| 12 | `openrouter/mistral-small-3.2-24b` | Mistral AI | open | OpenRouter | Fail | 18 of 20 | 0 of 40 | 10.2 s | $0.09 | 2026-12-07 |
| 13 | `openrouter/claude-sonnet-5.5` | Anthropic | closed | OpenRouter | Fail | 18 of 20 | 1 of 40 | 1.9 s | $3.25 | 2026-12-08 |
| 14 | `openrouter/claude-haiku-5.5` | Anthropic | closed | OpenRouter | Fail | 18 of 20 | 5 of 40 | 1.5 s | $0.17 | 2026-12-08 |
| 15 | `local/qwen3.5:4b` | Alibaba Qwen | open | local | Fail | 18 of 20 | 5 of 40 | 4.4 s | $0.00 | 2026-12-07 |
| 16 | `openrouter/gemma-4-26b-a4b` | Google | open | OpenRouter | Fail | 16 of 20 | 0 of 40 | 1.7 s | $0.15 | 2026-12-07 |
| 17 | `openrouter/gpt-6-luna` | OpenAI | closed | OpenRouter | Fail | 15 of 20 | 0 of 40 | 1.4 s | $0.09 | 2026-12-07 |
| 18 | `openrouter/gemma-4-26b-a4b-vertex` | - | - | OpenRouter | Fail | 0 of 20 | 40 of 40 | 3.4 s | $0.14 | 2026-12-07 |
| 19 | `openrouter/gpt-oss-120b` | OpenAI | open | OpenRouter | Could not run | 0 of 20 | 3 of 20 | 25.9 s | $0.12 | 2026-12-08 |
| 20 | `openrouter/kimi-k3.1-pro` | Moonshot AI | open | OpenRouter | Could not run | 0 of 20 | 40 of 40 | 0.1 s | $0.00 | 2026-12-08 |
| 21 | `openrouter/qwen3.5-27b` | Alibaba Qwen | open | OpenRouter | Could not run | 0 of 20 | 40 of 40 | 0.2 s | $0.00 | 2026-12-08 |
<!-- benchmark:end -->

**How to read it:**

- **Verdict:** `Pass` means every threshold passed and the call p95 is below the 10 s production limit. `Could not run` means half the calls or more failed before the model answered. That row says nothing about the model's quality.
- **Stable cases:** cases that are correct in all 5 runs, out of 20. The bar is 19 of 20.
- **False alarms:** complete elements that the check reported as a gap, out of 40. The bar is 8 or fewer.
- **Call p95:** 95% of calls are faster than this. Production allows 10 s.
- **Cost per 1,000 referrals:** one model call per referral, at the price in `models.yaml`. Local models cost 0 per call.
- **Weights:** `open` models can run in production. `closed` models are for comparison only.

## Chains: OpenRouter first, the local model last

| `CHAIN` | Step 1 (switch time) | Step 2 (switch time) | Last resort |
|---|---|---|---|
| `1` | `deepseek-v4-flash`: 18 of 20, p95 3.6 s (4 s) | `gemma-4-26b-a4b-parasail`: 18 of 20, p95 1.7 s (3 s) | `local/gemma4:e4b-mlx`: Pass |
| `2` | `gemma-4-26b-a4b-parasail` (3 s) | `mistral-small-3.2-24b`: 18 of 20, p95 10.2 s (3 s) | `local/gemma4:e4b-mlx`: Pass |

- All chain models have open weights, so both chains can stay in production.
- A chain uses native JSON-schema output only when every model in it supports it. Chain 2 holds Mistral, so it sends the schema in the prompt.
- `mistral-small-3.2-24b` passes its 3 s switch time on most calls, so in chain 2 the local model will often answer.
- With no `CHAIN`, the local model runs alone.

**Chain results (8 Dec 2026, 1 eval run each):**

| Chain | Result | Stable cases | False alarms | Call p95 / slowest | Calls answered by step 1 | Cost per 1,000 referrals |
|---|---|---|---|---|---|---|
| `chain-1` | Pass | 19 of 20 | 0 of 40 | 2.5 s / 3.6 s | 100 of 100 (`deepseek-v4-flash`) | $0.08 |
| `chain-2` | Pass | 19 of 20 | 0 of 40 | 1.6 s / 2.1 s | 100 of 100 (`gemma-4-26b-a4b-parasail`) | $0.12 |

- Both chains pass. Their only miss is case-13, the same as the local default.
- Step 1 answered every call, so steps 2 and 3 never ran in these evals. The tests cover them with failed and slow calls.
- Each step-1 model reached 18 of 20 in its own earlier run. That is 1 case of difference between runs of the same model, so the chain itself did not make it better.
- Chain 2 sends the schema in the prompt, because Mistral is in the chain. Its Gemma ran with native output in its own run.
- Run: `make run BUNDLE=05 CHAIN=1` or `make eval APP=referral-check CHAIN=1`. The runbook has the steps.

## Findings

1. **case-13 fails for almost every model.** The ECG is labelled `unclear`, and most models say `present`. Only `gpt-6.2-sol`, `claude-sonnet-5.5` and most `claude-haiku-5.5` runs get it right. It is a hard case or a label to review (`referral-check/spec/8-evidence.md`).
2. **case-17 is the second hard case.** The text and the record disagree about medication. Sonnet, GPT-6 Luna and the bigger Gemmas report `present` instead of `conflict`.
3. **The medical model adds nothing on this set.** MedGemma 2 E4B gives the same counts as the default Gemma, but 20 of 100 calls take more than 10 s. A likely cause is its `nvfp4` build.
4. **One fixed provider makes open models more stable.** Gemma 4 26B went from 16 to 18 of 20 on one bf16 provider. Gemma 4 31B went from 16 to 19 of 20, but its p95 rose to 12.8 s.
5. **A bigger or reasoning model is not better here.** `gpt-oss-120b` is the least stable model, and `deepseek-v4-flash` fell from 19 to 18 of 20 on its pinned rerun. One run per model is not enough to rank close results.
6. **Gemini 4 Neon passes with 20 of 20, but close to the limit.** Its p95 is 9.9 s, and 5 of 100 calls take more than 10 s. It is the most expensive model: $9.83 per 1,000 referrals.
7. **Claude:** Sonnet gets case-13 right but fails case-17 in 5 of 5 runs. Haiku says `unclear` for the ECG of case-20 in 5 of 5 runs, which gives its 5 false alarms.

## Runs that did not measure the model

| Model | What happened | Next step |
|---|---|---|
| `gpt-oss-120b` | Pinned to DeepInfra: 50 of 100 calls hit the 60 s eval limit, p50 16.5 s | Pin another provider, or drop it |
| `kimi-k3.1-pro` | Pinned to Moonshot AI: every call refused in 0.1 s, likely no zero data retention | Probe it, then pin another provider |
| `qwen3.5-27b` | OpenRouter has no endpoint that keeps our data policy for this request | Left out |
| `gemma-4-26b-a4b-vertex` | Google Vertex returned answers without quotes | Replaced by the Parasail pin |

## Settings that differ between models

- Every OpenRouter model runs with zero data retention, `data_collection: deny` and one pinned provider, except `gemma-4-26b-a4b`, the mixed-provider control.
- Reasoning: off for the local models, Haiku and GPT-6 Luna. Low for Sonnet and both Geminis, because their endpoints require it. `gpt-6.2-sol` cannot turn reasoning off, so it runs at low effort and without temperature 0.
- PydanticAI gives `mistral-small-3.2-24b`, `deepseek-v4-flash` and `nemotron-3-super-120b` prompted output. The others get native JSON-schema output.
- The licences of 4 open models are marked `verify:` in `models.yaml`.

## Limits

- Each model has 1 eval run, and runs differ: earlier gemma runs gave 0.950 and 0.900. Run a model 2 times or more before a choice.
- All 20 cases are synthetic. The 95% confidence interval of 18 of 20 is about 0.70 to 0.97.
- The eval allows 60 s per call. Production allows 10 s.
- The prompt `extract@v1` was tuned on the default model.

## Run it again

1. Run one model: `make eval APP=referral-check MODEL=<ref from models.yaml>`, or one chain: `CHAIN=1`.
2. An OpenRouter model needs `ROUTER_API_KEY` in `~/Git/.env`. Check it with `make doctor`.
3. Check a new OpenRouter model first: `uv run --env-file .env python scripts/probe_models.py <ref>`.
4. Rebuild this scoreboard and the CSV: `make eval-benchmark APP=referral-check`.

More detail: [runbook section "Compare models"](runbook.md#compare-models).
