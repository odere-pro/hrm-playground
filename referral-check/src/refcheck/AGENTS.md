# refcheck (package root)

The entry points, the output contracts and the test kit for the referral check.

- `cli.py`: `python -m refcheck check <bundle.json>`. Prints the JSON result. Exit 3 means "not built".
- `wiring.py`: the only place that joins the features (fhir, rules, extract, validate, merge).
- `contracts.py`: the output shape from `spec/3-design.md`. Unknown fields are refused.
- `testkit.py`: fake models, a fixed clock and the fixture loader for outcome tests.

Requirements: R-M8 (output contract), R-M9 (degraded path through `wiring`).

Public names: `main`, `check_bundle`, `Finding`, `Versions`, `CheckResult`, `CheckError`, `fake_model`, `raw_model`, `failing_model`, `hanging_model`, `gateway`, `FixedClock`, `load_bundle`
