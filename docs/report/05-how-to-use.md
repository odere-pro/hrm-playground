# 5. How to use it

**Bottom line:** run three commands: `make setup`, `make check` and `make run BUNDLE=05`. Every step is local and uses synthetic data only.

Source: `docs/onboarding.md`, `docs/runbook.md`.

## Start

| Step | Command | Result |
|---|---|---|
| 1 | `make setup` | Installs with uv and runs `make doctor`. The doctor prints names, never key values. |
| 2 | `make check` | Exit 0 when lint, types, tests, privacy scan, secrets scan, docs and regulation checks pass. |
| 3 | `make run BUNDLE=05` | Checks one synthetic referral and prints the findings. |

The local model (Ollama with `gemma4:e4b-mlx`) is optional. Without it, the app gives a rules-only result.

## Other commands

- `make eval APP=referral-check`: 20 cases, 5 runs each. Takes about 10 min on the local model.
- `make verify APP=referral-check`: maps each requirement to a test or an eval threshold.
- `make regcheck REG=all APP=referral-check`: all regulation checks.
- `make worklog-status APP=referral-check`: progress and hours.
- `make export APP=referral-check`: zip for submission. It holds no `.docx` and no `.env`.

## The chains

- `make run BUNDLE=05 CHAIN=1` or `CHAIN=2` uses an OpenRouter model first and the local model last.
- An OpenRouter model needs `ROUTER_API_KEY` in the environment. Never copy a key into the repo.
- Use synthetic data only on OpenRouter.

## The kit

The plugins in `agentic-dev-kit` hold the checks and rules: `pii-guard`, `reg-check`, `house-rules`, `eval-kit`, `team-build`. A new project installs them with `claude plugin install <name>@agentic-dev-kit --scope project` and sets `devkit.toml` (`agentic-dev-kit/README.md`).

## Rules for each user

- Do not read `.env`. Do not push. Do not edit `eval/thresholds.yaml`; only the owner sets thresholds (`docs/onboarding.md`, section 2).
