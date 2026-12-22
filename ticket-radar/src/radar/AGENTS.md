# radar (package root)

The entry points, the contracts and the test kit for the ticket radar.

- `cli.py`: `python -m radar replay <stream.jsonl>`. Reads `releases.jsonl` and `owners.yaml` next to the stream and prints the alerts as JSON. A missing input gives `input_missing`. In the scaffold state, exit 3 means `not_built`. The exit codes are in `spec/2-requirements.md`, "Failure paths".
- `wiring.py`: the only place that joins the features (ingest, scrub, normalise, signature, group, detect, alert).
- `contracts.py`: tickets, releases, signatures and alerts. Unknown fields and values outside the lists are refused.
- `testkit.py`: fake models, a fixed clock and a stream builder for outcome tests.

Requirements: T-M9 (alert contract), T-M11 (degraded path through `wiring`).

Public names: `main`, `replay`, `Ticket`, `Release`, `Signature`, `Versions`, `Alert`, `fake_model`, `failing_model`, `FixedClock`, `build_stream`
