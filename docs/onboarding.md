# Onboarding: referral-check

**Bottom line:** follow the steps in this order. After about 30 minutes, you can run the app, run the gates and make one change the house way. Every step is local and uses synthetic data only.

## 1. What the app does

A GP writes a referral to a cardiologist. referral-check lists what the referral does not have, with evidence. The GP decides. The tool never blocks the send and never gives medical advice.

- Code decides each finding. The model only reads the referral text.
- The model returns a status and an exact quote for each checklist element. Code then checks each quote.
- If the model is down or slower than 10 s, the result is rules-only, with `degraded: true`.

## 2. Rules before you start

1. Use synthetic data only. Personal data lives only in `*/data/synthetic/` and `*/tests/fixtures/`.
2. Do not read `.env` or `~/Git/.env`. Keys reach the code only through environment variables.
3. Send each model call through `shared/src/caseshared/gateway/`. The gateway refuses text that still holds personal data.
4. Do not put content in logs. An audit line holds ids, codes, counts, hashes, versions and timings only.
5. Do not push and do not add a remote. The owner pushes.
6. Do not edit `referral-check/eval/thresholds.yaml`. Only the owner sets the thresholds.

The full list is in [AGENTS.md](../AGENTS.md), section "Hard rules".

## 3. Set up the machine

You need `uv`, `make` and `git`. The local model is optional.

1. Go to the repo root.
2. Run the setup. It installs the dependencies with uv and runs the doctor.

   ```bash
   make setup
   ```

3. Read the doctor output. It prints tool names and the route status, never a value. If the local model is off, the rules-only path still works.
4. Optional: install Ollama and pull the model `gemma4:e4b-mlx`. The model id comes from `models.yaml`.

## 4. Run the first checks

1. Run the fast tests.

   ```bash
   make test-fast
   ```

   The tail shows the count of tests that passed, and no failed test.

2. Run the gate. This is the gate before every commit.

   ```bash
   make check
   ```

   The gate runs lint, types, tests, the privacy scan, the secrets scan, the docs checks and the regulation checks. It exits with 0 when all of them pass.

3. Show the requirement trace.

   ```bash
   make verify APP=referral-check
   ```

   Each Must from R-M1 to R-M12 has tests or an eval, or both. Most rows show `traced`. A row shows `eval failed` when its eval threshold failed in the last eval run. The R-S rows are Shoulds; two of them show `not built`.

## 5. Run the app

1. Set a throwaway audit key in your shell. Do not print it and do not store it.

   ```bash
   export AUDIT_HMAC_KEY="$(openssl rand -hex 16)"
   ```

2. If the local model is on, send one warm call first. The command is in [runbook.md](runbook.md), section 3. A cold model can take 20 s, and a cold call gives `degraded: true`.
3. Check one synthetic bundle.

   ```bash
   uv run python -m refcheck check referral-check/data/synthetic/bundle-05.json; echo "exit $?"
   ```

4. Read the JSON result. The important fields are these:

   | Field | Meaning |
   |---|---|
   | `findings` | One finding for each checklist element, with `status`, `source` and evidence |
   | `complete` | `true` when no element is missing or unclear |
   | `degraded` | `true` when the model did not answer in time; the result is then rules-only |
   | `versions` | The rules, prompt and model versions of this result |

5. If the command exits with 3 and prints `audit_key_missing`, step 1 did not run in this shell.
6. If `degraded` is `true`, the model was off, cold or slow. The result is then rules-only. This is the designed fallback, not an error.
7. Optional: start the web page (R-S1). The command is in [runbook.md](runbook.md), section 4, under "Start the page (R-S1)".

## 6. Learn the code

The check runs in this order. The composition root is `referral-check/src/refcheck/wiring.py`.

| Step | Folder | What it does |
|---|---|---|
| 1. Read | `fhir/` | Reads the FHIR bundle into a referral |
| 2. Rules | `rules/` | Loads the checklist and finds what the record holds |
| 3. Extract | `extract/` | Masks the text, then asks the model for a status and a quote per element |
| 4. Validate | `validate/` | Checks each quote against the text, and checks that a question is a question |
| 5. Merge | `merge/` | Joins the record findings and the model answers; code decides each status |
| 6. Output | `contracts.py`, `cli.py`, `audit_line.py` | Builds the result, prints it and writes one audit line |

Each folder has an `AGENTS.md` file with its rules. Read [tour.md](tour.md) for a 30-minute code tour.

## 7. Make one change

1. Find the requirement id in `referral-check/spec/2-requirements.md`, for example R-M7.
2. Write a test first, beside the code that it tests. A test file name starts with `test_`, for example `referral-check/src/refcheck/test_output.py`. Mark the test with `@pytest.mark.req("R-M7")`. Test the outcome through the entry point, with the fake model from `testkit.py`. Copy the shape of a test in `test_output.py`.
3. Run the test and see it fail. It must fail because the new behaviour is not built yet. If it passes at once, it does not test the change.

   ```bash
   make test-fast ARGS="-k <word>"
   ```

4. Make the code change. Keep each module at 300 lines or less.
5. Run the gate and the trace again.

   ```bash
   make check
   ```

6. Do not commit. The owner asks for a commit after `make check` is green.

## 8. Run the eval

The eval needs the local model. One run is 20 cases × 5 runs and takes about 10 minutes.

1. Send one warm call ([runbook.md](runbook.md), section 3).
2. Run the eval command from [runbook.md](runbook.md), section 5.
3. Read `referral-check/eval/RESULTS.md`. It holds each metric, its target, the rules-only baseline and each miss.

Two runs of the same code can differ. On 2026-12-07, `pass_k` was 0.950 in one run and 0.900 in the next.

## 9. Where to find the decisions

| Question | File |
|---|---|
| What must the app do? | `referral-check/spec/2-requirements.md` |
| Which guesses did the team make? | `referral-check/spec/10-decide-before-build.md` (rows marked **[Assumption]**) |
| Why is the time limit 10 s? | `referral-check/docs/adr/0003-model-time-limit-10s.md` |
| Which regulations apply? | `referral-check/spec/regulations.yaml` |
| What is the evidence? | `referral-check/spec/8-evidence.md` |
| What is open? | [FUTURE-PLANS.md](../FUTURE-PLANS.md) |
