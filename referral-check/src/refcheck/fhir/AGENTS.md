# AGENTS.md: fhir

Reads one synthetic FHIR R4 bundle file into one `Referral`.

Requirements: R-M1.

Public names: none yet.

Planned: Referral, load_referral, BundleError.

Planned modules: `fhir/bundle.py` (R-M1) and `fhir/test_bundle.py`.

## Rules

- **Input:** ServiceRequest, Patient, Observation, MedicationStatement and Condition resources.
- **Bad input:** a bundle that does not parse gives `error_code=bad_bundle`. Never echo bundle text in the error.
- **Library:** `fhir.resources==8.4.0` parses the resources. Keep its types inside this folder.
- **Version:** import from `fhir.resources.R4B`. The package default is R5, which has different classes.
- **Output:** `Referral` is a frozen pydantic model with `extra="forbid"`.

## Check

`make test-fast ARGS="-k fhir"`.
