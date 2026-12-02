# AGENTS.md: referral-check

Lists what a draft GP referral misses, with evidence, before it is sent. The GP decides. Spec: [spec/README.md](spec/README.md).

## Rules

- **Intended purpose is fixed:** check against the receiving unit's documented checklist; never suggest tests, diagnoses, urgency or treatment (`spec/regulations.yaml`, `reg-check:mdr`).
- **Rules decide:** the model only returns a status and an exact quote per element. Code merges and decides.
- **Quote check:** a quote not found in the text sent to the model turns the finding into `unclear`.
- **Never block:** model down or slow → rules-only result, `degraded: true`.
- **Every check writes one audit line:** user, patient ref hash, rules, model and prompt versions, latency. No free text.
- **Data:** synthetic FHIR bundles in `data/synthetic/` only.
- **Code (step 2):** `src/refcheck/<feature>/` with tests beside the code; `wiring.py` is the only composition root.
