---
max_turns: 14
allowed_tools: [Read, Glob, Grep, Agent, Skill]
tags: [team, agent]
runs: 1
---

This eval runs without the repo. Use only the context below. Do not search for files.

Context: R-M3 says: check the record in code: active medicines, and labs inside the max age from the checklist. An old lab gives the status `outdated`. The rehearsal backup holds `rules/record.py` and `rules/test_record.py`. The app entry point is `refcheck.wiring.check_bundle`. The testkit has `FixedClock` and `fake_deps`.

Use the right project subagent to plan the port of R-M3. Do not edit any file. Report the subagent's plan: the skill it uses, the test it writes first, then the code.
