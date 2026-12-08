# AI inventory

**Bottom line:** the code uses 5 model roles. It has 1 gateway call site(s). Run `make ai-inventory` to check this page against `models.yaml` and the code.

Source: `models.yaml` and a scan of app code. Refresh with `uv run python -m scripts.ai_inventory --write`.

## Roles

| Role | Model | Route | Data class | Owner |
|---|---|---|---|---|
| extract | local/gemma4:e4b-mlx | local (ollama) | synthetic only; stays on this machine | tech lead [Assumption] |
| classify | local/gemma4:e4b-mlx | local (ollama) | synthetic only; stays on this machine | tech lead [Assumption] |
| reason | openrouter/gpt-oss-120b | openrouter (openrouter) | synthetic only; zero data retention route | tech lead [Assumption] |
| safety_screen | openrouter/gpt-oss-safeguard-20b | openrouter (openrouter) | synthetic only; zero data retention route | tech lead [Assumption] |
| second_labeller | openrouter/mistral-large-4 | openrouter (openrouter) | synthetic only; zero data retention route | tech lead [Assumption] |

Each owner is a role name, not a person. Every owner is an [Assumption] until the owner confirms it (O-4).

## Gateway call sites

| File | Function | Role |
|---|---|---|
| `referral-check/src/refcheck/extract/call.py` | `extract` | extract |

## Regulations

- AI Act: this page lists each AI system part and who owns it.
- NIS2: this page lists each model supplier and route.
