# AGENTS.md: ticket-radar

Groups support tickets after a release and raises one alert per new problem; a person confirms before a team is paged. Spec: [spec/README.md](spec/README.md).

## Rules

- **Scrub first:** clean the Unicode forms and mask PII before anything else, and raw ticket text is never stored outside the input file.
- **Closed lists:** the model returns a signature from fixed enums (object, action, symptom). Free text from a ticket never sets priority or team.
- **Code groups and alerts:** grouping, burst test and thresholds are code. Embeddings only suggest merges to a person.
- **Human confirms** before paging. A safety-flagged alert is listed in the QA/RA view at once. That is not a page. Paging a team still needs a confirm.
- **Never lose a ticket:** model down, slow, off or partly down → keyword and product-area counts with the same burst test.
- **Audit before output:** no audit line, no alert (exit 4).
- **Data:** synthetic tickets in `data/synthetic/` only.

## Code

- **Package:** `src/radar/`. Each step folder has an `AGENTS.md` with its job and requirement IDs.
- **Contracts:** `src/radar/contracts.py`. **Fakes and clock:** `src/radar/testkit.py`.
- **Entry:** `python -m radar replay <stream.jsonl>`. It reads `releases.jsonl` and `owners.yaml` next to the stream. A missing input gives `input_missing`.
- **Scaffold state:** until slice C2, the entry exits 3 with `not_built`.
- **Build:** work the slices of [spec/5-delivery-plan.md](spec/5-delivery-plan.md) in order. Port from the rehearsal backup and fix the faults in the slice row.
- **Decisions:** use the values in [spec/10-decide-before-build.md](spec/10-decide-before-build.md). Each one is an [Assumption] until the owner confirms it.
