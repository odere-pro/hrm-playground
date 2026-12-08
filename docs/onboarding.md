# Onboarding: referral-check

**Bottom line:** run three commands: `make setup`, `make check` and `make run`. After that, you can learn the code and make one change the house way. Every step is local and uses synthetic data only.

## 1. What the app does

A GP (family doctor) writes a referral to a cardiologist (heart doctor). referral-check lists what the referral does not have, with evidence. The GP decides. The tool never blocks the send and never gives medical advice.

- Code decides each finding. The model only reads the referral text.
- The model returns a status and an exact quote for each checklist element. Code then checks each quote.
- If the model is down or slower than 10 s, the result is rules-only, with `degraded: true`.

The words (EHR, FHIR, CDS Hooks, PII and more) are in [architecture.md](../referral-check/docs/architecture.md), section "Words used here". The same file shows one check, step by step.

## 2. Rules before you start

1. Use synthetic data only. Personal data lives only in `*/data/synthetic/` and `*/tests/fixtures/`.
2. Do not read `.env` or `~/Git/.env`. Keys reach the code only through environment variables.
3. Send each model call through `shared/src/caseshared/gateway/`. The gateway refuses text that still holds personal data.
4. Do not put content in logs. An audit line holds ids, codes, counts, hashes, versions and timings only.
5. Do not push and do not add a remote. The owner pushes.
6. Do not edit `referral-check/eval/thresholds.yaml`. Only the owner sets the thresholds.

The full list is in [AGENTS.md](../AGENTS.md), section "Hard rules".

## 3. Start: three commands

You need `uv`, `make`, `git` and `openssl`. The local model (Ollama with `gemma4:e4b-mlx`) is optional. Without it, the app gives a rules-only result.

1. Install and check the machine.

   ```bash
   make setup
   ```

   The command links `.env` to `~/Git/.env` when that file exists. The doctor prints names, never values. A `no` line for `ROUTER_API_KEY`, `.env` or `AUDIT_HMAC_KEY` does not stop you. The keys are in [runbook.md](runbook.md), section "Keys from `.env`".

2. Run the gate.

   ```bash
   make check
   ```

   It exits with 0 when lint, types, tests, the privacy scan, the secrets scan, the docs and the regulation checks pass.

3. Check one synthetic referral.

   ```bash
   make run BUNDLE=05
   ```

   The command warms the local model, sets a throwaway audit key when none is set, and prints one JSON result. Use `BUNDLE=01` to `BUNDLE=20` for the other cases.

### Read the result

| Field | Meaning |
|---|---|
| `findings` | One finding for each checklist element, with `status`, `source` and evidence |
| `complete` | `true` when no element is missing or unclear |
| `degraded` | `true` when the model did not answer in time. The result is then rules-only. This is the designed fallback, not an error |
| `versions` | The rules, prompt and model versions of this result |

### The audit key

The audit line links to a patient with a keyed hash, so the log names no patient. Without `AUDIT_HMAC_KEY`, the app checks nothing and exits with 3 (`audit_key_missing`). `make run` sets a throwaway key for you. If you call `python -m refcheck` directly, set the key first. The reason and the command are in [runbook.md](runbook.md), section "Set the audit key".

### More checks

- `make verify APP=referral-check` shows each requirement with its tests and its eval status.
- The web page (R-S1) is in [runbook.md](runbook.md), section 4, under "Start the page (R-S1)".

## 4. Learn the code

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

## 5. Make one change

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

## 6. Run the eval

The eval needs the local model. One run is 20 cases × 5 runs and takes about 10 minutes.

1. Run `make run` once. It warms the local model.
2. Run the eval command from [runbook.md](runbook.md), section 5.
3. Read `referral-check/eval/RESULTS.md`. It holds each metric, its target, the rules-only baseline and each miss.

Two runs of the same code can differ. On 2026-12-07, `pass_k` was 0.950 in one run and 0.900 in the next.

## 7. Where to find the decisions

| Question | File |
|---|---|
| What must the app do? | `referral-check/spec/2-requirements.md` |
| Which guesses did the team make? | `referral-check/spec/10-decide-before-build.md` (rows marked **[Assumption]**) |
| Why is the time limit 10 s? | `referral-check/docs/adr/0003-model-time-limit-10s.md` |
| Which regulations apply? | `referral-check/spec/regulations.yaml` |
| What is the evidence? | `referral-check/spec/8-evidence.md` |
| What is open? | [FUTURE-PLANS.md](../FUTURE-PLANS.md) |

## 8. New make targets

The table names 13 targets of the harness work: `make approve`, `make profile-check`, `make schema`, `make ux-pack`, `make test-workflows`, `make ai-inventory`, `make slice-check`, `make evidence`, `make test-intent`, `make mutate`, `make label-check`, `make time-mark` and `make worklog-add`. Run `make help` for the full list.

| Target | What it does | Example |
|---|---|---|
| `make approve` | A person approves the acceptance intent in a terminal. Agents cannot. | `make approve APP=referral-check` |
| `make profile-check` | Measures the synthetic bundles against 6 production-data limits and prints one coverage number | `make profile-check APP=referral-check` |
| `make schema` | Writes the published result schema | `make schema APP=referral-check` |
| `make ux-pack` | Writes one fake result file for each UI state, with no model | `make ux-pack APP=referral-check` |
| `make test-workflows` | Runs the offline Node tests of the team-run stop module | `make test-workflows` |
| `make ai-inventory` | Checks that each model role has an owner and that no model call bypasses the gateway | `make ai-inventory` |
| `make slice-check` | Compares the diff with the slice budget in `regkit.toml` | `make slice-check BASE=main` |
| `make evidence` | Writes the evidence page of one slice to `out/evidence.md` | `make evidence BASE=main APP=referral-check` |
| `make test-intent` | Writes the test intent report | `make test-intent APP=referral-check` |
| `make label-check` | Prints the labels, the tag mix and the test split size | `make label-check APP=referral-check` |
| `make time-mark` | Appends one time stamp line to `out/time-marks.txt` | `make time-mark NOTE="regcheck green"` |
| `make worklog-add` | Adds one row to the AI work log | `make worklog-add APP=referral-check REF=H-F1b TASK=... TOOL=... ASKED=... GOT=... DECISION=kept WHY=... MIN=5` |
| `make mutate` | Opt-in mutation test of the decision code. It is not in `make check`. | `make mutate APP=referral-check` |
