# AI inventory

**Bottom line:** the code has 6 model chain(s) in 5 role(s) and 1 gateway call site(s).

Source: the models file and a scan of app code.
Refresh with `python -m devkit_regcheck.ai_inventory --write`.

## Chains

| Role | Chain | Models | Routes | Weights | Data class | Owner |
|---|---|---|---|---|---|---|
| extract | 1 | openrouter/deepseek-v4-flash > openrouter/gemma-4-26b-a4b-parasail > local/gemma4:e4b-mlx | openrouter > openrouter > local | open > open > open | cloud zdr > cloud zdr > local | tech lead |
| extract | 2 | openrouter/gemma-4-26b-a4b-parasail > openrouter/mistral-small-3.2-24b > local/gemma4:e4b-mlx | openrouter > openrouter > local | open > open > open | cloud zdr > cloud zdr > local | tech lead |
| classify | - | local/gemma4:e4b-mlx | local | open | local | tech lead |
| reason | - | openrouter/gpt-oss-120b | openrouter | open | cloud zdr | tech lead |
| safety_screen | - | openrouter/gpt-oss-safeguard-20b | openrouter | open | cloud zdr | tech lead |
| second_labeller | - | openrouter/mistral-large-4 | openrouter | open | cloud zdr | tech lead |

Each owner is a role name, not a person.

## Gateway call sites

| File | Function | Role |
|---|---|---|
| `referral-check/src/refcheck/extract/call.py` | `extract` | extract |
