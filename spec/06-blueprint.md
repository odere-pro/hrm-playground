# Blueprint: build it the way `ocr-reader` and `budget-buddy` are built

**[Design]** Read 2026-12-02. Both are your best-kept projects. This file copies their **conventions**, scaled down to a small prototype. Code reuse is in [05-reuse-map](05-reuse-map.md).

## The two projects in one view

| | `ocr-reader` | `budget-buddy` |
|---|---|---|
| Size | ~19k lines, 33 commits, ~1,390 tests | ~55k lines, 196 commits, ~3,770 tests |
| Shape | Layers: `domain/` ← `application/` ← `adapters/`; one composition root `wiring.py` | Feature folders under `src/`, ports and adapters; one facade `service/` |
| Model rule | "Deterministic first"; model only for 2 bounded tasks; JSON schema, masked, fenced, **verified by code** | "Model suggests, code decides" (its ADR 0025); one model client folder `ollama/` |
| Agent context | Root `AGENTS.md` + one per layer and `tests/` | Root `AGENTS.md` + one per feature folder (≤ 60 lines, a checked `Public names:` line) |
| Quality as tests | `docs/limits.md`: every limit names its test; module ≤ 350 lines, complexity ≤ 10 | `test_layering.py`, `test_feature_folders.py`, `test_unit_size.py` |
| Tests | `tests/` with fakes and replay; markers `model`, `slow`, `timing` | Tests **beside the code**; guards in `tests/` |
| Gates | `make test-fast`, `make check`, `make qa`; two coverage gates (90% / 92%); 60 s suite budget | `make test-fast`, `make check` (80% coverage, mypy strict); git hook refuses `main` without green check |
| Claude layer | Python hooks with their own tests; 10 skills with scripts; `architecture-reviewer` agent; deny `.env` and raw output | 9 skills incl. `check-privacy` (counts only); long deny list for every private file |
| Evals | Fixture QA against a baseline; real model opt-in (`make test-model`) | Case YAML with schema version; split by sha256 of a family id; **frozen test split digest**; `RESULTS.md` with date, model, command |

## What we take (scaled to a prototype)

| # | Convention | From | In our repo |
|---|---|---|---|
| 1 | Deterministic first; model output is checked by code | both | Rules decide; model extracts or labels; validator + merge in code |
| 2 | One model client folder; loopback only; `think: false`; refuse cloud model names; never log output | bb `ollama/AGENTS.md`, ocr `models/http.py` | `shared/gateway/` |
| 3 | Feature folders, tests beside the code | bb | `src/radar/<feature>/test_*.py` |
| 4 | One composition root | ocr `wiring.py` | `<app>/wiring.py` builds the service with real or fake gateway |
| 5 | Root `AGENTS.md` + folder `AGENTS.md` ≤ 60 lines with rules, not history | both | Root, `shared/`, each app, `tests/` |
| 6 | `CLAUDE.md` = `@AGENTS.md` | bb warning: Claude skips `AGENTS.md` under `~/Git/CLAUDE.md` | Avoids that trap without a settings change |
| 7 | Limits as tests (module ≤ 300 lines, complexity ≤ 10, suite ≤ 30 s) | ocr ADR 0007 | `tests/test_limits.py` + `docs/limits.md` |
| 8 | Import rules as a test | ocr `test_architecture.py`, bb `test_layering.py` | Only `shared/gateway` imports httpx; apps never import each other |
| 9 | Fakes and replay, no mocks of private methods | ocr `tests/AGENTS.md` | `FakeGateway`, `ReplayGateway` (saved answers) |
| 10 | Markers: `model` opt-in, `slow`, `timing` | ocr | Default run needs no Ollama |
| 11 | Case file with schema version, family split, frozen test digest | bb `evals/README.md` | `eval/cases.yaml`, `eval/test.sha256` |
| 12 | `RESULTS.md`: date, model, command, counts; one run = weak sample | bb `evals/RESULTS.md` | `<app>/eval/RESULTS.md` |
| 13 | Counts-only privacy check | bb `check-privacy` skill | `pii-guard:check-privacy` skill + `make pii-scan` |
| 14 | Deny rules for every private path | both settings | `.env*`, `~/Git/.env`, `*/out/**` |
| 15 | Hooks in Python, each with a test | ocr `.claude/hooks/*_test.py` | ruff on edit, stop check |
| 16 | Skill = short `SKILL.md` + script + test + "Sample" output | ocr `ocr-develop`, `ocr-verify` | `/build-step`, `/verify`, `/eval-run` |
| 17 | ADR per decision, short | both | `docs/adr/0001-…` per app |

## What we leave out

Docker, Svelte, MCP server, SQLite store, Vale and LikeC4 diagrams. The git land hook and the `qa` stability target. Two coverage gates (one gate at 80% is enough). Large guard test files (ours stay small).

## Best-matching lab

| Rank | Lab | Why |
|---|---|---|
| **1** | `lab-structured-output` | Our core call: JSON from a model → pydantic → send the validation error back → retry ≤ 2 → fail closed. 92 tests |
| 2 | `lab-judge-kappa` | Our eval check: `unknown` when runs disagree; kappa between two labellers |
| 3 | `lab-injection-set` | 20 attacks to rewrite as referral and ticket text |
| 4 | `lab-smallest-model` | Model ladder; "first rung that clears the bar" |

All four record results from **scripted fakes**. Take the code and the method. The model numbers come from our own runs (`*/spec/8-evidence.md`).
