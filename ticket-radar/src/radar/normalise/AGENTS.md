# AGENTS.md: normalise

**Job:** make scrubbed text comparable before the signature step.

- **Requirements:** T-M3.
- **Steps:** lowercase, strip greeting lines and e-mail sign-offs. The lists are in S2 of `spec/10-decide-before-build.md`. The Unicode clean step is in `scrub`.
- **Rule:** plain code only. No model call here.
- **Rule:** keep mask tokens such as `[PNR-1]` intact and in their case.

Public names: none yet.

Planned: normalise.

Planned modules: `normalise/normalise.py` (T-M3) and `normalise/test_normalise.py`.
