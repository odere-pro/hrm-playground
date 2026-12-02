# AGENTS.md: web

Shows the findings on one FastAPI page. This is a Should item.

Requirements: R-S1.

Public names: none yet.

Planned: app.

Planned modules: `web/app.py` (R-S1). The demo checks it, so it has no test module.

## Rules

- **Thin page:** the page calls `refcheck.wiring` and shows the result. It holds no check logic.
- **Actions:** the GP can dismiss a finding or send the referral anyway. The GP decides.
- **Labels:** each finding shows its source. A finding from the model shows `source: ai`.
- **No content in logs:** never log referral text from a request.

## Check

Demo only (R-S1).
