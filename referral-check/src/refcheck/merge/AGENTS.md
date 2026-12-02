# AGENTS.md: merge

Merges record findings and model findings into one `CheckResult`.

Requirements: R-M7, R-M8.

Public names: none yet.

Planned: merge_findings.

Planned modules: `merge/findings.py` (R-M7, R-M8) and `merge/test_findings.py`.

## Rules

- **Record wins for facts:** a record finding replaces a model finding on the same element.
- **Conflict:** text that disagrees with the record gives `conflict`.
- **Complete:** code sets `complete`. The model never sets it.
- **Output:** `refcheck.contracts.CheckResult` with `source` set to `rule`, `ehr` or `ai` on each finding.

## Check

`make test-fast ARGS="-k merge"`.
