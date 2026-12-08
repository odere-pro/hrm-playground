# Model choice: the final decision

**Bottom line:** the default is the local model `local/gemma4:e4b-mlx`. It has 19 of 20 stable cases, a p95 of 2.4 s and a cost of $0.00 per 1,000 referrals. `CHAIN=1` and `CHAIN=2` are the OpenRouter options. Both end in the local model and use open weights only.

Source of each number: `docs/model-benchmark.csv` (columns `stable_cases`, `p95_ms`, `usd_per_1000_referrals`, `weights`) and `docs/model-comparison.md`. Each run used 20 synthetic cases, 5 runs, prompt `extract@v1`, on 7 and 8 Dec 2026.

Words: p95 means 95% of calls are faster than this value. Open weights means anyone can download and run the model. A chain tries models in order and ends with the local model.

## Decision

| Use | Choice |
|---|---|
| Default, no flag | `local/gemma4:e4b-mlx` |
| OpenRouter first | `CHAIN=1`: `deepseek-v4-flash`, then `gemma-4-26b-a4b-parasail`, then local Gemma |
| Second chain | `CHAIN=2`: `gemma-4-26b-a4b-parasail`, then `mistral-small-3.2-24b`, then local Gemma |
| Production | Open weights only. Closed models serve as comparison. |

## Table: each model

Stable cases means cases correct in all 5 runs, out of 20. The bar is 19 of 20. False alarms must stay at 8 of 40 or fewer; every row that ran has 5 or fewer.

| Model | Result (stable cases) | p95 | Cost per 1,000 referrals | Weights | Reason |
|---|---|---|---|---|---|
| `local/gemma4:e4b-mlx` | Pass, 19 of 20 | 2.4 s | $0.00 | open | Chosen default. Data stays on the machine. |
| `chain-1` | Pass, 19 of 20 | 2.5 s | $0.08 | open | Chosen. Step 1 answered 100 of 100 calls. |
| `chain-2` | Pass, 19 of 20 | 1.6 s | $0.12 | open | Chosen. Step 1 answered 100 of 100 calls. |
| `openrouter/gpt-6.2-sol` | Pass, 20 of 20 | 2.5 s | $2.16 | closed | Best score. Closed weights: comparison only. |
| `openrouter/gemini-4-neon` | Pass, 20 of 20 | 9.9 s | $9.83 | closed | Closed weights; p95 near the 10 s limit; highest cost. |
| `openrouter/gemini-3.8-flash` | Pass, 19 of 20 | 3.7 s | $0.79 | closed | Closed weights: comparison only. |
| `openrouter/gemma-4-31b` | Pass, too slow, 19 of 20 | 12.8 s | $0.13 | open | p95 above the 10 s production limit. |
| `local/medgemma2:e4b` | Pass, too slow, 19 of 20 | 20.9 s | $0.00 | open | Same counts as default Gemma; 20 of 100 calls over 10 s; stricter licence. |
| `openrouter/gemma-4-26b-a4b-parasail` | Fail, 18 of 20 | 1.7 s | $0.12 | open | One case below the bar; used as a chain step. |
| `openrouter/deepseek-v4-flash` | Fail, 18 of 20 | 3.6 s | $0.08 | open | One case below the bar; used as a chain step. |
| `openrouter/nemotron-3-super-120b` | Fail, 18 of 20 | 3.8 s | $0.27 | open | One case below the bar; costs more than the chain steps. |
| `openrouter/mistral-small-3.2-24b` | Fail, 18 of 20 | 10.2 s | $0.09 | open | One case below the bar; p95 above 10 s; chain 2 step 2. |
| `openrouter/claude-sonnet-5.5` | Fail, 18 of 20 | 1.9 s | $3.25 | closed | Fails case-17 in 5 of 5 runs; closed weights. |
| `openrouter/claude-haiku-5.5` | Fail, 18 of 20 | 1.5 s | $0.17 | closed | 5 of 40 false alarms; closed weights. |
| `local/qwen3.5:4b` | Fail, 18 of 20 | 4.4 s | $0.00 | open | 5 of 40 false alarms. |
| `openrouter/gemma-4-26b-a4b` | Fail, 16 of 20 | 1.7 s | $0.15 | open | Mixed-provider control run. |
| `openrouter/gpt-6-luna` | Fail, 15 of 20 | 1.4 s | $0.09 | closed | Lowest score of the models that ran well. |
| `openrouter/gemma-4-26b-a4b-vertex` | Fail, 0 of 20 | 3.4 s | $0.14 | not listed | Answers had no quotes. Replaced by the Parasail pin. |
| `openrouter/gpt-oss-120b` | Could not run | 25.9 s | $0.12 | open | 50 of 100 calls hit the 60 s eval limit. No quality statement. |
| `openrouter/kimi-k3.1-pro` | Could not run | 0.1 s | $0.00 | open | Every call refused. No quality statement. |
| `openrouter/qwen3.5-27b` | Could not run | 0.2 s | $0.00 | open | No endpoint keeps our data policy. No quality statement. |

## Findings behind the choice

1. case-13 fails for almost every model. Only `gpt-6.2-sol`, `claude-sonnet-5.5` and most `claude-haiku-5.5` runs get it right. Review the label.
2. The medical model adds nothing on this set (`docs/model-comparison.md`, finding 3).
3. A larger or reasoning model is not better here. `gpt-oss-120b` is the least stable.

## Limits

- Each model ran 1 eval. A 1-case difference is within the noise between runs. Earlier Gemma runs gave `pass_k` 0.950 and 0.900.
- The 95% confidence interval of 18 of 20 is about 0.70 to 0.97.
- The eval allows 60 s per call. Production allows 10 s.
- The prompt `extract@v1` was tuned on the default model.
- Run each model 2 times or more before the owner locks the choice.
