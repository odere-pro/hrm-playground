# AGENTS.md: normalise

**Job:** make scrubbed text comparable before the signature step.

- **Requirements:** T-M3.
- **Steps:** NFKC, lowercase, strip greeting lines and e-mail sign-offs. The lists are open in `spec/10-decide-before-build.md`.
- **Rule:** plain code only. No model call here.
- **Rule:** keep mask tokens such as `[PNR-1]` intact and in their case.

Public names: none yet.

Planned: normalise.

Planned modules: `normalise/normalise.py` (T-M3) and `normalise/test_normalise.py`.
