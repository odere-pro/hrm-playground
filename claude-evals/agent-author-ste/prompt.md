---
max_turns: 14
allowed_tools: [Read, Glob, Grep, Agent, Skill]
tags: [team, agent]
runs: 1
---

This eval runs without the repo. Use only the context below. Do not search for files.

Context: referral-check lists what a GP referral misses, with evidence. The 3-hour build covers the Musts R-M1 to R-M12. These items do not fit: R-S1 web page, R-S2 model ladder (OpenRouter against a local model), R-S3 second specialty checklist, the CDS Hooks call from the EHR, HL7 lab parsing, and a DPIA before real patient data.

Use the right project subagent to draft the first paragraph of the future-plans note from this context. Do not edit any file. Return only the subagent's paragraph.
