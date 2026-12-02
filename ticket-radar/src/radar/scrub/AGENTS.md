# AGENTS.md: scrub

**Job:** mask PII in ticket text before any other step reads it.

- **Requirements:** T-M2.
- **Use:** `caseshared.privacy.mask.mask`. Do not write a second masker here.
- **Rule:** the scrubbed `Ticket` is a new object. Raw text stays only in the input file.
- **Rule:** the gateway refuses unmasked text. A refusal is a bug in this step.
- **Check:** 100% of planted identifiers masked (test and eval).

Public names: none yet.

Planned: scrub.

Planned modules: `scrub/scrub.py` (T-M2) and `scrub/test_scrub.py`.
