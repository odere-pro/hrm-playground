---
paths:
  - "*/eval/**"
---

# Evals

- The owner writes labels and thresholds. An agent never edits `cases.yaml` labels or `thresholds.yaml`.
- `eval/test.sha256` freezes the test split. Tune on `dev` only.
- Report counts and every miss in `RESULTS.md`, with date, model, route and prompt version.
