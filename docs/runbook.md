# Runbook: referral-check

**Bottom line:** run the steps in this order from the repo root. Each command is local. No step reads a secrets file, adds a remote or publishes code.

## 1. Brief step

`make brief BRIEF=<docx>` is the only brief step. It checks the file against the stored SHA-256 hash and looks for hidden-content markers. It does not extract the brief again.

```bash
make brief BRIEF=<path to the docx>
```

## 2. Set up the machine

```bash
make setup
```

- `make setup` installs the dependencies with uv, links `.env` to `~/Git/.env` when the link is missing, and then runs `make doctor`.
- `make doctor` prints tool names and the route status. It never prints a value.
- If the local model is off, the rules-only path still works.

### Keys from `.env`

The targets `doctor`, `run`, `eval` and `test-model` run `uv run --env-file .env` when `.env` exists. A key in `~/Git/.env` then reaches the code with no `source` step.

| Key | Needed for |
|---|---|
| `ROUTER_API_KEY` | Models on the `openrouter` route only, with `MODEL=openrouter/<id>` (see "Use an OpenRouter model") |
| `AUDIT_HMAC_KEY` | Optional. A fixed key gives the same `ref_hash` in each run |

- The test targets (`test`, `test-fast`, `check`) never load `.env`. Tests stay offline and need no key.
- Set `ENV_SOURCE=<path>` to link another file: `make setup ENV_SOURCE=<path>`.
- Do not read or print `.env`. The doctor shows only `ok` or `no` for each key.

### Set the audit key

`make run` sets a throwaway key for one check, so you need no step for it. Set `AUDIT_HMAC_KEY` yourself only when you call `python -m refcheck` directly or start the page. The eval sets its own key.

```bash
export AUDIT_HMAC_KEY="$(openssl rand -hex 32)"
make doctor
```

- The doctor line changes from `no  AUDIT_HMAC_KEY not set` to `ok  AUDIT_HMAC_KEY set`.
- **Why:** the audit line links to a patient with an HMAC-SHA256 hash (`ref_hash` in `shared/src/caseshared/audit/audit.py`). A plain hash of a personnummer is easy to reverse. A keyed hash is not.
- **Fail closed:** without the key, refcheck checks nothing. It exits with code 3 and `audit_key_missing`.
- An exported key lives in that shell only. The make targets in "Keys from `.env`" also read it from `.env`.
- Do not print the key, and do not put it in a file in the repo.
- A random key gives a new `ref_hash` in each shell. That is enough for synthetic data. A pilot with real data needs one managed key per environment.

## 3. Warm call

The first call to the local model loads it and is slow (the R-M9 cold start). Send one short call before the demo and before an eval run.

```bash
time curl -sf http://127.0.0.1:11434/api/generate -d '{"model":"gemma4:e4b-mlx","prompt":"ok","stream":false}' > /dev/null; echo "exit $?"
```

The line prints "exit 0" when the model answers. It prints a non-zero exit code when the model is down.

The model name is the id of `local/gemma4:e4b-mlx` in `models.yaml`. The call goes to the loopback address only.

## 4. Demo CLI command

The short form is `make run BUNDLE=01`. It warms the model, sets a throwaway audit key and hides the pydantic-ai banner. The direct command:

```bash
uv run python -m refcheck check referral-check/data/synthetic/bundle-01.json
```

The command prints one JSON result. Exit code 3 means a check error.

- The command needs `AUDIT_HMAC_KEY` in the environment. Without it the command exits with code 3 and the code `audit_key_missing`.
- Replace `bundle-01.json` with another file in `referral-check/data/synthetic/`. The demo uses files 01, 05, 16 and 19.

### Demo commands per case

Each command prints one JSON result and exits 0. The script [demo.md](../referral-check/docs/demo.md) uses these four commands.

```bash
uv run python -m refcheck check referral-check/data/synthetic/bundle-01.json; echo "exit $?"
uv run python -m refcheck check referral-check/data/synthetic/bundle-05.json; echo "exit $?"
uv run python -m refcheck check referral-check/data/synthetic/bundle-16.json; echo "exit $?"
uv run python -m refcheck check referral-check/data/synthetic/bundle-19.json; echo "exit $?"
```

- Step 1 (complete case) runs the bundle-01 command.
- Step 2 (gap case) runs the bundle-05 command.
- Step 3 (conflict case, R-M7) runs the bundle-16 command.
- Step 4 (injection case) runs the bundle-19 command.
- Step 5 (degraded case) runs the bundle-01 command with the model stopped (next section).

### Stop and start the local model

The demo degraded step runs the same command with the model stopped. The check then prints `degraded: true` and exits 0.

```bash
osascript -e 'quit app "Ollama"'
open -a Ollama
```

The first command stops the local model. The second command starts it again. Warm the model again after the start (step 3).

### Start the page (R-S1)

The page shows the result of one bundle. The command checks the bundle once per page load and serves it on the loopback address only. It needs `AUDIT_HMAC_KEY` in the environment.

```bash
uv run python -c "import uvicorn; from pathlib import Path; from refcheck.web.app import create_app; from refcheck.wiring import check_bundle; uvicorn.run(create_app(lambda: check_bundle(Path('referral-check/data/synthetic/bundle-05.json'))), host='127.0.0.1', port=8000)"
```

- Open `http://127.0.0.1:8000/` in a browser. Stop the page with Ctrl+C.
- Replace `bundle-05.json` with another file in `referral-check/data/synthetic/`.

## 5. Eval

```bash
make eval APP=referral-check
make cost APP=referral-check
```

- For `APP=referral-check`, the Makefile sets these defaults: `TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score NOTES=evaltask.notes:app_notes`.
- `TASK` runs the full check. `BASELINE` runs rules only. `SCORER` scores each case.
- The run writes `referral-check/eval/RESULTS.md` and `referral-check/eval/calls.jsonl`.
- `make cost` reads `calls.jsonl` and prints tokens, cost and latency per call.
- The eval runs the model that `model_selection()` in `evaltask/task.py` selects. The report names that model and its route.

### Use an OpenRouter model

The local model is the default, because it is tested and keeps the data on the machine. `MODEL=` runs another model from `models.yaml` for one command. No tracked file changes.

1. Put the key after `ROUTER_API_KEY=` in `~/Git/.env`.
2. Run `make doctor`. Make sure that the `ROUTER_API_KEY` line shows `ok`.
3. Check one bundle:

   ```bash
   make run MODEL=openrouter/mistral-small-2603 BUNDLE=05
   ```

4. Make sure that `versions.model` in the result is `openrouter/mistral-small-2603`.
5. Run the eval:

   ```bash
   make eval APP=referral-check MODEL=openrouter/mistral-small-2603
   ```

6. Read `referral-check/eval/RESULTS.openrouter-mistral-small-2603.md`. The run does not change `RESULTS.md`.

If the key is not set, these rules apply:

| Command | Result |
|---|---|
| `make run` | Runs the local model. stderr shows `model: ROUTER_API_KEY not set; using local/gemma4:e4b-mlx` |
| `make eval` | Stops with exit 2. The eval measures only the model that you asked for |

- A model that is not in `models.yaml` stops both commands with exit 2 and `model: unknown model …`.
- If an OpenRouter call fails or takes more than 10 s, the result is rules-only with `degraded: true`. The check does not try the local model in the same call.
- `make cost` reads only `calls.jsonl`, the file of the default model.

### Use a chain: OpenRouter first, the local model last

`CHAIN=` runs open OpenRouter models in turn, with the local model as the last resort. The chains are in `models.yaml`, under `roles.extract.chains`.

| `CHAIN` | Step 1 | Step 2 | Last resort |
|---|---|---|---|
| `1` | `openrouter/deepseek-v4-flash` (4 s) | `openrouter/gemma-4-26b-a4b-parasail` (3 s) | `local/gemma4:e4b-mlx` |
| `2` | `openrouter/gemma-4-26b-a4b-parasail` (3 s) | `openrouter/mistral-small-3.2-24b` (3 s) | `local/gemma4:e4b-mlx` |

- The next model starts when a model fails or passes its switch time, shown in brackets. The local model gets the rest of the 10 s.
- Only the last model retries a failed call. The others give way at once.
- With no `CHAIN` and no `MODEL`, the local model runs alone, and no data leaves the machine.

1. Set the router key (steps 1 and 2 of "Use an OpenRouter model").
2. Check one bundle: `make run BUNDLE=05 CHAIN=1`. `versions.model` names the model that answered.
3. Run the eval: `make eval APP=referral-check CHAIN=1`. The run writes `RESULTS.chain-1.md` and `metrics.chain-1.json`.

- Set `MODEL` or `CHAIN`, not both. Both, or an unknown chain, stop the command with exit 2.
- Without the key, `make run` runs the local model alone and says so on stderr. `make eval` stops with exit 2.
- A chain sends the masked text to OpenRouter. Use it only with synthetic data.

### Compare models

Each eval run writes a summary for its model: `metrics.json` for the default model, `metrics.<slug>.json` for another model. One table then shows all models with the same metrics.

1. Run the eval once for each model. Use the eval command above, with no `MODEL` for the default model.
2. Add `MODEL=local/qwen3.5:4b` for another local model. Pull it in Ollama first.
3. Add `MODEL=openrouter/<id>` for an OpenRouter model. Set the key first (steps 1 and 2 above).
4. Write the table:

   ```bash
   make eval-compare APP=referral-check
   ```

5. Read `referral-check/eval/COMPARE.md`. Each row is the last run of one model. The first row is the default model.

- The first row is the rules-only baseline. Each model row shows each threshold metric with its counts, target and verdict. Then it shows the degraded calls, the call p95 latency and the cost per call.
- A row on other case files, another prompt version or another run count shows `not comparable` and no verdicts.
- Each run also adds one line to `metrics.history.jsonl`. The section "Spread between runs" shows the lowest and the highest value of each metric over the kept runs of each model.
- Two runs of the same code gave `pass_k` 0.950 and 0.900 ([evidence](../referral-check/spec/8-evidence.md)). Run each model 2 times or more before you choose one.
- The eval uses a 60 s model limit, and production uses 10 s. Compare the call p95 with the 10 s limit of R-M9.
- A summary exists only for runs after this change. Run `make eval` again for the default model to add its row.

- `make eval-benchmark APP=referral-check` ranks every model in [docs/model-comparison.md](model-comparison.md) and writes [docs/model-benchmark.csv](model-benchmark.csv). Code decides each verdict.

## 6. Work log and export

```bash
make worklog-status APP=referral-check
make worklog APP=referral-check
make export APP=referral-check
```

- `make worklog-status` shows progress, active time and work-log gaps.
- `make worklog` writes the work log to `referral-check/docs/ai-work-log.md`.
- `make export` zips the app, `shared/` and the root config for submission.

### Export: pin the regkit rev

`make export APP=referral-check` copies the working tree of `REGKIT_DIR` into `vendor/`. `pyproject.toml` pins regkit to one git rev. The script does not check that rev, so QA does 2 checks before each export.

- `REGKIT_DIR` is the regkit checkout. Its default is the sibling directory `regkit-claude-marketplace` next to the checkout.
- A worktree has a different parent directory, so the default does not match. Set `REGKIT_DIR` with a path relative to the checkout root. In this worktree layout, run this command from the checkout root:

```bash
REGKIT_DIR=../../../../regkit-claude-marketplace make export APP=referral-check
```

Do these 2 checks before `make export`:

```bash
git -C "$REGKIT_DIR" rev-parse HEAD
grep -n 'regkit = ' pyproject.toml
git -C "$REGKIT_DIR" status --porcelain | wc -l
```

- The `rev-parse HEAD` value must equal the `rev` in the `pyproject.toml` line.
- The `status --porcelain` line count must be 0. The copy takes uncommitted changes, so a dirty tree can put an untested regkit in the zip.
- Paste the 2 rev values, the line count and the exit code of `make export`.
- After the export, `unzip -l out/referral-check-submission.zip` must show 0 `.docx` and 0 `.env` entries.

## Rules

- Use no remote.
- Read no secrets file. Keys reach code only through environment variables.
- Commit only when the owner asks, after `make check` is green.
