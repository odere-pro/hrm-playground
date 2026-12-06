---
name: compliance-review
description: "Check a change of referral-check or ticket-radar against its declared regulations: run make regcheck, load the reg-check skill for each touched regulation, and test the case-study red lines (masking, audit content, human decision, AI labels, no medical advice, fallback, synthetic data). Use when asked if a change, prompt, model, output or data set breaks GDPR, PDL, the AI Act, MDR, EHDS or NIS2."
argument-hint: "<app, e.g. referral-check>"
allowed-tools: Read, Glob, Grep, Skill, Bash(make regcheck*), Bash(make pii-scan*), Bash(make verify*), Bash(git diff*), Bash(git status*)
---

# compliance-review

The source of truth is `<app>/spec/regulations.yaml` and `spec/08-regulation-map.md`. Never write "compliant". Write "no violations found by these checks".

## Steps

| Step | Do | Done when |
|---|---|---|
| 1 Scope | Read `regulations.yaml`. List the changed files with `git status --short` | You can name the regulations that the change touches |
| 2 Checks | `make regcheck REG=all APP=<app>` and `make pii-scan` | You have the tail of each |
| 3 Skills | Load `reg-check:<id>` for each touched regulation | Each skill gave its result |
| 4 Red lines | Test each red line below against the changed files | Each red line is `held` or `broken`, with a file and line |
| 5 Verdict | `pass: true` only with no FAIL and no broken red line | One verdict |

## Red lines (case study)

| Id | Regulation | Red line | Where to look |
|---|---|---|---|
| CL-1 | GDPR Art 5, 9 | Text reaches a model only after `mask()`; the gateway refuses unmasked text | `extract/`, `caseshared/gateway/` |
| CL-2 | GDPR, PDL | An audit line holds ids, codes, counts, hashes, versions and timings only; no free text | `audit_line.py`, `caseshared/audit/` |
| CL-3 | GDPR Art 22 | The GP decides; the tool never blocks sending and never sends by itself | `wiring.py`, `cli.py`, docs |
| CL-4 | AI Act Art 50 | Each finding from the model shows `source: ai` and the versions of the rules, prompt and model | `contracts.py`, `merge/` |
| CL-5 | MDR Rule 11 | No output, prompt or doc suggests a diagnosis, a test, urgency or a treatment | prompts, `merge/`, `docs/`, slides |
| CL-6 | NIS2, GDPR | The model down or slow gives a rules-only result with `degraded: true` | `wiring.py`, tests of R-M9 |
| CL-7 | GDPR | Only synthetic data; PII-shaped text only in `data/synthetic/` and `tests/fixtures/` | `make pii-scan` |
| CL-8 | AI Act Art 15 | Injected text cannot change a finding or mark a referral complete | `validate/`, tests of R-M12 |
| CL-9 | All | A model or route change in `models.yaml` keeps the data-heritage fields and a new eval run | `models.yaml`, `eval/RESULTS.md` |

## Rules

- A REVIEW result is an owner item, not a FAIL.
- Never change `regulations.yaml`, a prompt or a model to make a check pass. Report it.
- Never put a fixture or data value in a message. Use counts and paths.
