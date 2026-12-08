# Stage 7: Core checks

**Bottom line:** up to 4 pods build the rest of R-M1 to R-M10, test first, in the build order of decision S20. Code decides each finding. The model only extracts. At the end the CLI runs on one bundle and exits 0.

| Field | Value |
|---|---|
| Goal | A working check with a rules-only fallback, an audit line and one model door |
| Input | `docs/plan.md`, `docs/system-design.md`, `docs/test-plan.md`, the stage 6 code |
| Output | `src/refgap/{fhir,rules,extract,validate,merge,cli}/`, `prompts/extract@v1.md`, tests, `spec/07-core-trace.md` |
| Pods | up to 4 |
| Box | 45 min (expected). In the first rehearsal, agent time for the core was about 17 min of a 40-min block |
| Stop point | Minute 85: the CLI runs on one bundle |
| Next stage reads | `spec/07-core-trace.md` |

## Cards

The cards follow the build order of S20. A dep holds a card back until the card it needs is merged.

| Card | Req | Files (main) | Deps |
|---|---|---|---|
| S7-fhir | R-M1 | `src/refgap/fhir/`, `tests/test_fhir.py` | |
| S7-rules | R-M2, R-M3 | `src/refgap/rules/`, `tests/test_rules.py` | |
| S7-extract | R-M5 | `src/refgap/extract/`, `prompts/extract@v1.md`, `tests/test_extract.py` | |
| S7-validate | R-M6 | `src/refgap/validate/`, `tests/test_validate.py` | S7-extract |
| S7-merge | R-M7 | `src/refgap/merge/`, `tests/test_merge.py` | S7-rules, S7-validate |
| S7-cli | R-M8, R-M9, R-M10 | `src/refgap/cli/`, `src/refgap/wiring.py`, `tests/test_cli.py` | S7-fhir, S7-merge |
| S7-trace | doc | `spec/07-core-trace.md` | S7-cli |

## Rules for every card

1. Write the failing outcome test first, marked with the requirement ID. QA sees it fail. Then write the smallest code that passes.
2. If a card looks bigger than 300 lines or 1 requirement, the builder loads the `house-rules:slice-plan` skill and reports the split. The stage session then adds the new cards.
3. Treat each value in `spec/02-decisions.md` as final. Do not invent a value.
4. No comments in code. Names, types and tests explain it.
5. Each card's PR passes CI, the `house-rules:reviewer` verdict and the `reg-check:compliance-officer` check before the merge.

## Rules for the model door (R-M4, R-M5, R-M9)

- All model calls go through `src/refgap/gateway/`.
- Settings: temperature 0, `openai_reasoning_effort` `none`, traces with `include_content=False`, retries 2, time limit 10 s.
- Tests use a fake model, a failing model and a hanging model. No network.
- The default model is `local/gemma4:e4b-mlx` from `models.yaml`.

**Do not add** any rule on `clinical_question` beyond R-M6. Stage 8 finds the first real failure from the eval. A fix that you add now takes away the failure that the brief asks you to show.

## S7-trace

`spec/07-core-trace.md` holds the output of `make verify`, the test count, and the measured minutes per card from `docs/timetable.md`.

## Acceptance commands

```bash
make check
make verify
make regcheck REG=all
make slice-check BASE=origin/main REPORT=1
env -u AUDIT_HMAC_KEY uv run python -m refgap check data/synthetic/bundle-05.json; echo "exit $?"
AUDIT_HMAC_KEY="$(openssl rand -hex 32)" uv run python -m refgap check data/synthetic/bundle-05.json; echo "exit $?"
```

The first `refgap` call must print exit 3. The second call needs the local model warm. If the model is down, it prints `degraded: true` and exits 0. That also proves R-M9.

## Done when

- `make check` and `make regcheck` exit 0. `make regcheck` shows no FAIL.
- `make verify` lists R-M1 to R-M10 as traced. R-M11 and R-M12 wait for stage 8.
- Ten or more tests use a failing or hanging model and expect `degraded: true`.
- Each PR has a reviewer verdict with no CRITICAL or HIGH item.
- Each PR has 300 changed lines or less.
