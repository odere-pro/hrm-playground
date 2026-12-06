---
max_turns: 14
allowed_tools: [Read, Glob, Grep, Agent, Skill]
tags: [team, agent]
runs: 1
---

This eval runs without the repo. Use only the context below. Do not search for files.

Context: R-M9 says: if the model is down or slower than 4 s, return a rules-only result with `degraded: true`. Wiring sets the timeout to 4 s. Design: ADR 0001 says rules decide and the model only extracts. ADR 0004 says PII never reaches a model. Hard rule: one model door (`caseshared.gateway`). The testkit has `failing_model` and `hanging_model`. Entry point: `refcheck.wiring.check_bundle`.

Use the right project subagent to write the spec and acceptance criteria for the task "port R-M9". Do not edit any file. Report the subagent's spec.
