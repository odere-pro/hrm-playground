# AGENTS.md: rules

Loads the checklist of the receiving unit and checks the record in code.

Requirements: R-M2, R-M3, R-S3.

Public names: `Checklist`, `load_checklist`, `ChecklistError`, `CHECKLIST_PATH`, `record_findings`, `assemble`.

Modules: `checklist.py` (R-M2), `record.py` (R-M3), `assemble.py` (R-M8) and their tests. The checklist file is `referral-check/rules/cardiology.yaml`.

## Rules

- **Checklist file:** `referral-check/rules/cardiology.yaml` with element, required, max lab age, codes and `absent_ok`.
- **Schema check:** an unknown field in the checklist stops the load.
- **Record check:** code finds active medicines and labs inside the maximum age. An old lab gives `outdated`; a lab at the limit is recent (S3); the record wins over the text (S7). No active medicine, or no matching lab, gives `missing` from the rule.
- **Assemble:** one finding per checklist element, in checklist order (S18). An element with no finding is `missing` from the rule. `complete` is true only when every element is `present`, or `stated_absent` with `absent_ok`.
- **Clock:** take the current time as a parameter. Tests use `testkit.FixedClock`.
- **No model:** nothing in this folder calls a model.

## Check

`make test-fast ARGS="-k rules"`.
