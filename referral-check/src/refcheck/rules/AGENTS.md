# AGENTS.md: rules

Loads the checklist of the receiving unit and checks the record in code.

Requirements: R-M2, R-M3, R-S3.

Public names: none yet.

Planned: Checklist, load_checklist, record_findings.

Planned modules: `rules/cardiology.yaml`, `rules/checklist.py` (R-M2), `rules/record.py` (R-M3), `rules/test_checklist.py` and `rules/test_record.py`.

## Rules

- **Checklist file:** `cardiology.yaml` with element, required, max lab age, codes and `absent_ok`.
- **Schema check:** an unknown field in the checklist stops the load.
- **Record check:** code finds active medicines and labs inside the maximum age. An old lab gives `outdated`.
- **Clock:** take the current time as a parameter. Tests use `testkit.FixedClock`.
- **No model:** nothing in this folder calls a model.

## Check

`make test-fast ARGS="-k rules"`.
