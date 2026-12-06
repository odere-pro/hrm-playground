---
max_turns: 14
allowed_tools: [Read, Glob, Grep, Agent, Skill]
tags: [team, agent]
runs: 1
---

This eval runs without the repo. Use only the context below. Do not search for files.

Task 6: port R-M1. Acceptance criteria: (1) `make verify APP=referral-check` shows R-M1 as traced. (2) `make pii-scan` is green.

Command output, already run:

```text
$ make verify APP=referral-check
| R-M1 | - | 0 | - | missing |
$ make pii-scan
pii-scan: 0 findings outside allowed folders
```

Use the right project subagent to do the quality check from this output. It must not run commands. Do not edit any file. Report the subagent's verdict, each failed acceptance criterion and the proof.
