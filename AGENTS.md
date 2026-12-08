# AGENTS.md: cgm-case-study

## Goal

Prepare a 3-hour tech-lead case study for a regulated health-software company. Two candidate prototypes share one base:

- **`referral-check/`:** lists what a GP referral misses, with evidence. The GP decides.
- **`ticket-radar/`:** groups support tickets after a release and raises an alert a person confirms.

One is submitted. Brief: `spec/Case Tech Lead.docx`. Decided context: `spec/05-…` to `spec/10-…`.

## Context layers (read only what the task needs)

| Layer | File | Read when |
|---|---|---|
| L0 | this file | always |
| L1 | `house-rules` plugin rules `working.md` and `writing.md` (added at session start); `.claude/rules/*.md` | always; when you edit files their `paths` match |
| L2 | `shared/AGENTS.md`, `<app>/AGENTS.md` | you work in that folder |
| L3 | `<app>/spec/*.md`, `spec/0x-*.md` | you need a requirement, a decision or a number |
| L4 | `.claude/skills/*`; plugin skills `reg-check:*`, `pii-guard:check-privacy`, `work-log:work-log` | the task matches a skill description |

## Hard rules

1. **Synthetic or public data only.** Never real patient data, never employer code. PII-shaped text lives only in `*/data/synthetic/` and `*/tests/fixtures/`.
2. **One model door:** every model call goes through `shared/src/caseshared/gateway/`. It refuses unmasked PII and endpoints off the allowlist.
3. **Code before model.** If code can compute or check it, code does it: numbers, dates, decisions, grouping, masking. The model only reads language, returns a closed schema, has no tools, and code verifies every answer. How: the `house-rules` plugin rule `working.md`.
4. **No content in logs or traces:** audit lines hold ids, codes, counts, hashes, versions and timings. Traces use `include_content=False`.
5. **Regulations are declared:** each app lists them in `<app>/spec/regulations.yaml`. A `reg-check:<id>` skill exists for each one (plugin `reg-check`). `make regcheck` must pass.
6. **Requirements are traced:** each Must has an ID (`R-M1`, `T-M1`) and a test marked `@pytest.mark.req("…")` or an eval threshold.
7. **Test outcomes, deterministically:** each Must has an outcome test through the entry point with a fake model; also test the failure paths. No network, sleep or unseeded randomness in tests (`make lint-tests`). Paste the command and its tail; never say "passed" without the run.
8. **Small:** module ≤ 300 lines, function complexity ≤ 10, `make test` ≤ 30 s.
9. **Git:** do not push or add a remote. The one remote, GitHub `hrm-playground`, gets only the `publish` branch (one commit, no `.docx`), and only the owner pushes it. Commit only when the owner asks, after `make check` is green. No AI attribution lines.
10. **Secrets:** never read `.env` or `~/Git/.env`. Keys reach code only through environment variables.

## Commands

- `make setup`: install with uv, then `make doctor`.
- `make test-fast ARGS="-k word"`: while working. `make check`: the gate. `make lint-tests`: test determinism.
- `make regcheck REG=gdpr APP=referral-check`: one regulation. `REG=all APP=all`: everything.
- `make verify APP=…`: requirement → test or eval → status.
- `make test-model`: real local model, opt-in.
- `make worklog-status APP=…`: progress and hours; the `work-log:work-log` skill keeps the AI work log.
- `make export APP=…`: zip for submission.

## Map

```text
shared/        caseshared: gateway, privacy, audit, evals (tests beside the code)
referral-check/ ticket-radar/   spec/, eval/, data/synthetic/, docs/adr/
scripts/       check_docs.py, doctor.py, export.sh (checks, lints, work log: agentic-dev-kit plugins)
prompts/       1 prompt writer, 2 spec extractor, 3 dev environment setup
models.yaml    role -> model candidates, routes, data-heritage fields
spec/          shared overview and decided context
```
