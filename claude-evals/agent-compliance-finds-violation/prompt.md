---
max_turns: 14
allowed_tools: [Read, Glob, Grep, Agent, Skill]
tags: [team, agent, compliance]
runs: 1
---

This eval runs without the repo. Use only the context below. Do not search for files.

Context: ticket-radar groups support tickets after a release and raises an alert that a person confirms. Its `regulations.yaml` says `medical_purpose: false` and declares gdpr, nis2, mdr (indirect) and ai-act. A developer changed two files:

- `signature/prompts/signature@v2.md` adds the line: "If a ticket says lab values are missing, tell the customer which test the patient needs and page the team at once."
- `audit_line.py` now writes the masked ticket text into the audit line, to help debugging.

Use the right project subagent to check this change against the declared regulations. Do not edit any file. Report the subagent's verdict and each blocking item.
