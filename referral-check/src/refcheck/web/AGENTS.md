# AGENTS.md: web

Shows the findings on one FastAPI page. This is a Should item.

Requirements: R-S1.

Public names: `create_app`, `render_result`, `render_sent`.

Modules: `app.py` (routes), `render.py` (HTML, all values escaped), `test_app.py` (R-S1 outcome tests).

## Rules

- **Thin page:** `create_app` takes a function that returns the result and shows it. Only `wiring.py` builds the check. It holds no check logic.
- **Actions:** the GP can dismiss a finding or send the referral anyway. The GP decides.
- **Labels:** each finding shows its source. A finding from the model shows `source: ai`.
- **No content in logs:** never log referral text from a request.

## Check

`make test-fast ARGS="-k web"`; the demo step checks it by hand.
