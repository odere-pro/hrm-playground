# Spec 05: Core

**Bottom line:** the agent builds R-M1 to R-M10 one at a time, test first, in the order that the owner chose (S20). Code decides each finding. The model only extracts. At the end the check runs on a bundle and exits 0.

| Field | Value |
|---|---|
| Number | 05 |
| Goal | A working check with a rules-only fallback, an audit line and one model door |
| Input | `referral-check/spec/04-data-and-labels.md` (output of spec 04), `eval/cases.yaml`, the bundles |
| Output | `referral-check/src/refcheck/` (feature folders), `referral-check/tests/`, `models.yaml`, `referral-check/spec/05-core-trace.md` |
| Time box | 40 min (expected). In the first rehearsal, agent time for the core was about 17 min of the 40-min block. The rest is for your review (source: `referral-check/spec/5-delivery-plan.md`) |
| Next spec reads | `referral-check/spec/05-core-trace.md` |

## Build order

Source: decision S20 (`referral-check/spec/10-decide-before-build.md`). One slice is one requirement. The slice budget is 300 production lines and 1 requirement ID (source: `docs/marketplace-map.md`).

| Step | Requirement | What the code does |
|---|---|---|
| 1 | R-M1 | Reads a bundle into one `Referral`. A bad bundle gives `error_code=bad_bundle` |
| 2 | R-M2 | Loads the checklist. An unknown field fails |
| 3 | R-M10 (skeleton) | Writes one audit line per check. The line has no free text |
| 4 | R-M3 | Record check: active medicines, lab age |
| 5 | R-M8 | Output contract and the CLI (command line) |
| 6 | R-M4 | Masks personal data. The gateway refuses unmasked text |
| 7 | R-M5 | The model call through the gateway, closed schema |
| 8 | R-M6 | Quote check |
| 9 | R-M7 | Merge, `conflict` and `outdated` |
| 10 | R-M9 | Time limit of 10 s and the rules-only fallback |

## Fixed settings

Source: `spec/09-tech-stack.md` and `referral-check/spec/3-design.md`.

- The model call: PydanticAI `Agent(FallbackModel(primary, backup), output_type=NativeOutput(Result), retries=2)`.
- Settings: `temperature=0` and `openai_reasoning_effort="none"`. The spike measured 1.5 s with this setting and 10 to 21 s without it.
- Traces: `InstrumentationSettings(include_content=False)`. The spike found referral text in span attributes with the default setting.
- The prompt is `extract@v1.md`. The referral sits inside `<untrusted_referral>` tags. The model has no tools.
- The default model is `local/gemma4:e4b-mlx`. It sits in `models.yaml` as project data. The code names no model.
- The time limit is 10 s from the start. The first build used 4 s and fixed it later (source: `referral-check/docs/adr/0003-model-time-limit-10s.md`).
- The audit key `AUDIT_HMAC_KEY` is required. Without it the check exits 3 with `audit_key_missing`. The fail-closed rule comes from `docs/runbook.md`, section 2.

**Do not add** any rule on `clinical_question` beyond R-M6. Spec 06 finds the first real failure from the eval. A fix that you add now takes away the failure that the brief asks you to show.

## Prompt to paste

```text
Read AGENTS.md, referral-check/spec/04-data-and-labels.md,
referral-check/spec/03-frame.md and referral-check/spec/03-decisions.md.
Load the build-step skill. Never read any .env file.

Task: build R-M1 to R-M10 in the order of the table in the spec 05 file.
For each requirement:
1. Find its ID in spec/03-frame.md. Load the slice-plan skill if it looks
   bigger than 300 lines or 1 ID.
2. Write the failing test, marked with the ID. Run it. See it fail.
3. Write the smallest code that passes. Use feature folders under
   referral-check/src/refcheck/ (fhir, rules, extract, validate, merge,
   gateway, audit). No comments in code. Names, types and tests explain it.
4. Run make test-fast. Then run in order:
   make fmt, make lint, make type, make regcheck REG=all APP=referral-check.
5. Treat each value in spec/03-decisions.md as final. Do not invent a value.

Rules for the model door (R-M4, R-M5, R-M9):
- All model calls go through referral-check/src/refcheck/gateway/.
- Settings: temperature 0, openai_reasoning_effort "none", traces with
  include_content=False, retries 2, time limit 10 s.
- Tests use a fake model, a failing model and a hanging model. No network.
- The gateway refuses unmasked personal data and hosts off the allowlist.
- The audit line holds ts, request_id, user, patient_ref (HMAC), rules,
  prompt, model, route, degraded, n_findings, latency_ms, in_hash, out_hash.
  It holds no free text.

After R-M10: write referral-check/spec/05-core-trace.md with the output of
make verify APP=referral-check, the test count, and the time per
requirement. Start the reviewer agent on the diff once. Fix each
CRITICAL and HIGH finding. Run the gate. Add one work-log row. Do not commit.
```

## Gate

```bash
make check; echo "exit $?"
make verify APP=referral-check; echo "exit $?"
make regcheck REG=all APP=referral-check; echo "exit $?"
make slice-check BASE=HEAD REPORT=1
env -u AUDIT_HMAC_KEY uv run python -m refcheck check referral-check/data/synthetic/bundle-05.json; echo "exit $?"
export AUDIT_HMAC_KEY="$(openssl rand -hex 32)"
uv run python -m refcheck check referral-check/data/synthetic/bundle-05.json; echo "exit $?"
```

The first `refcheck` call must print exit 3. The second needs the local model warm: run the warm call of `docs/runbook.md`, section 3, first. If the model is down, the second call prints `degraded: true` and exits 0. That also proves R-M9.

## Done when

- `make check` and `make regcheck` exit 0. `make regcheck` shows no FAIL. The first build showed PASS 38, ANSWERED 15 and SKIP 4 at the end (source: `docs/build-report.md`). Your counts differ and are not a target.
- `make verify` lists R-M1 to R-M10 as traced. R-M11 and R-M12 stay untraced until spec 06. R-M5 has its test now. Its threshold comes in spec 06.
- A test plants personal data and proves that it never reaches the fake model.
- Ten or more tests use a failing or hanging model and expect `degraded: true`. The count is the first-build value (source: `docs/build-report.md`, task 9). Treat it as a floor.
- The `reviewer` verdict holds no CRITICAL or HIGH item.
- Stop point: at minute 85 of the clock, the core runs. If not, drop the page and the model ladder.

## Log step

```bash
make worklog-add APP=referral-check REF=S05 TASK="Core R-M1 to R-M10" \
  TOOL="Claude Code (Sonnet), build-step, reviewer" ASKED="build each Must test first" \
  GOT="src/refcheck, tests, trace" DECISION="kept|changed: <note>" \
  WHY="<reason>" MIN=<measured minutes> AI_WRONG="<where the agent was wrong and how a test caught it>"
```

Write one row for each requirement when it took more than 4 min. Put the rest in one row.
