# 7. Regulations

**Bottom line:** 6 regulations apply. `make regcheck` finds no violation. This is not a compliance statement. A person answered the questions that code cannot check.

Source: `referral-check/spec/regulations.yaml`, `referral-check/spec/8-evidence.md`. Command: `make regcheck REG=<id> APP=referral-check`.

PASS means the code check found no violation. ANSWERED means a person answered the question in `referral-check/docs/reg-review.md`.

| Regulation | Meaning | Level | What the tool does | Result |
|---|---|---|---|---|
| GDPR | EU data protection law | direct | Masks text, minimises data, leaves the decision to the GP | PASS 8, ANSWERED 2 |
| PDL | Swedish Patient Data Act | direct | Reads as the GP; one audit line per check | PASS 3, ANSWERED 1 |
| AI Act | EU law on AI | direct | Labels AI findings; logs AI use | PASS 5, ANSWERED 1 |
| MDR | EU Medical Device Regulation | scope guard | Administrative purpose only; no diagnosis or test advice | PASS 3, ANSWERED 2 |
| EHDS | European Health Data Space | indirect | Uses FHIR; keeps EHR logging intact (duties from 2029) | PASS 1, ANSWERED 2 |
| NIS2 | EU cybersecurity directive | indirect | Fallback when the model fails; supplier allowlist | PASS 3, ANSWERED 1 |

## Intended purpose

The tool checks a draft referral against the receiving unit's documented requirements and lists missing elements. It does not suggest diagnoses, tests, urgency or treatment. This purpose keeps it outside MDR Rule 11. A change that suggests tests would make it a medical device (`regulations.yaml`).

## Red lines

- Synthetic data only. PII-shaped text lives in `*/data/synthetic/` and `*/tests/fixtures/`.
- No content in logs or traces.
- One model door, with a host allowlist.
- A person decides.

The compliance officer agent returned `pass: true` and held red lines CL-1 to CL-9 (`docs/build-report.md`, section 1).

## Limits

- A regulator, not a script, decides compliance. The DPIA (data protection impact assessment) is future work (`referral-check/docs/future.md`).
