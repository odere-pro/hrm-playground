# AGENTS.md: alert

**Job:** build the `Alert`, show it in the CLI, and let a person confirm or dismiss it.

- **Requirements:** T-M8, T-M9, T-M10.
- **Contract:** `radar.contracts.Alert`, with `alert_id` (`a-NNN`) and `source` (`ai` or `rules`). Code fills every number and time.
- **Rule:** no page without a human confirm.
- **Rule:** a safety-flagged alert is listed in the QA/RA view at once. That is not a page. Paging a team still needs a confirm.
- **Audit:** one `caseshared.audit` line per alert with ids, counts and versions. No word of 4 or more letters from ticket text. Enum values and ids are allowed.

Public names: none yet.

Planned: build_alert, render, confirm.

Planned modules: `alert/build.py` (T-M9, T-M10), `alert/view.py` (T-M9), `alert/confirm.py` (T-M8), `alert/test_build.py`, `alert/test_view.py` and `alert/test_confirm.py`.
