---
name: compliance-review
description: "Check a change of referral-check or ticket-radar against its declared regulations: run make regcheck, load the reg-check skill for each touched regulation, and test the case-study red lines in `spec/red-lines.yaml` (masking, audit content, human decision, AI labels, no medical advice, fallback, synthetic data). Use when asked if a change, prompt, model, output or data set breaks GDPR, PDL, the AI Act, MDR, EHDS or NIS2."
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

The red lines live in `<app>/spec/red-lines.yaml`: id, regulation, rule, where to look and a proof command. Run each proof command of the app. A red line that has no proof command needs a read of the files under `where`.

## Rules

- A REVIEW result is an owner item, not a FAIL.
- Never change `regulations.yaml`, a prompt or a model to make a check pass. Report it.
- Never put a fixture or data value in a message. Use counts and paths.
