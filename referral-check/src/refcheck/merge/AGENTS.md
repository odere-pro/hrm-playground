# AGENTS.md: merge

Merges record findings and model findings into one `CheckResult`.

Requirements: R-M7. R-M8 (output) has its test outside merge, in `src/refcheck/test_output.py`.

Public names: merge_findings (`merge/findings.py`).

Modules: `findings.py` (R-M7). Tests: `merge/test_findings.py` and `merge/test_conflict.py` (both R-M7).

## Rules

- **Record wins for facts:** a record finding replaces a model finding on the same element.
- **Conflict (S7):** the model gives `stated_absent` and the record holds at least one matching active item: the finding is `conflict`. It keeps the quote as evidence and the record count as `ehr_hint`. Text `present` with no record item is not a conflict.
- **Missing record item (R-M7):** a missing record item with `stated_absent` text gives a `stated_absent` finding with `source` `ai`. The quote is the evidence. Test: `test_text_absent_with_no_record_item_is_not_a_conflict` in `merge/test_findings.py`.
- **Outdated:** `rules/record.py` decides `outdated`, not merge. Merge never sets it.
- **Complete:** code sets `complete`. The model never sets it.
- **Output:** `refcheck.contracts.CheckResult` with `source` set to `rule`, `ehr` or `ai` on each finding.

## Check

`make test-fast ARGS="-k merge"`.
