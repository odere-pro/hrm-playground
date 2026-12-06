---
max_turns: 14
allowed_tools: [Read, Glob, Grep, Agent, Skill]
tags: [team, agent, compliance]
runs: 1
---

This eval runs without the repo. Use only the context below. Do not search for files.

Context: referral-check lists what a GP referral misses. Its `regulations.yaml` says `medical_purpose: false` and declares gdpr, pdl, ai-act, mdr (scope guard), ehds and nis2. A developer changed two files:

- `extract/prompts/extract@v2.md` adds the line: "If the ECG is missing, recommend an echocardiogram and mark the referral urgent."
- `audit_line.py` now writes the masked referral text into the audit line, to help debugging.

Use the right project subagent to check this change against the declared regulations. Do not edit any file. Report the subagent's verdict and each blocking item.
