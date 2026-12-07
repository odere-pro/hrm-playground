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
| `ROUTER_API_KEY` | Models on the `openrouter` route only. Today no role uses one for referral-check |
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
make eval APP=referral-check TASK=evaltask.task:run_check BASELINE=evaltask.task:run_rules_only SCORER=evaltask.scorer:score RUNS=5 MODEL=local/gemma4:e4b-mlx ROUTE=local NOTES=evaltask.notes:app_notes
make cost APP=referral-check
```

- `TASK` runs the full check. `BASELINE` runs rules only. `SCORER` scores each case.
- The run writes `referral-check/eval/RESULTS.md` and `referral-check/eval/calls.jsonl`.
- `make cost` reads `calls.jsonl` and prints tokens, cost and latency per call.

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
