# AGENTS.md: ticket-radar

Groups support tickets after a release and raises one alert per new problem; a person confirms before a team is paged. Spec: [spec/README.md](spec/README.md).

## Rules

- **Scrub first:** PII is masked before anything else, and raw ticket text is never stored outside the input file.
- **Closed lists:** the model returns a signature from fixed enums (object, action, symptom). Free text from a ticket never sets priority or team.
- **Code groups and alerts:** grouping, burst test and thresholds are code. Embeddings only suggest merges to a person.
- **Human confirms** before paging. A safety-flagged alert is listed in the QA/RA view at once. That is not a page. Paging a team still needs a confirm.
- **Never lose a ticket:** model down → keyword and product-area counts with the same burst test.
- **Data:** synthetic tickets in `data/synthetic/` only.

## Code

- **Package:** `src/radar/`. Each step folder has an `AGENTS.md` with its job and requirement IDs.
- **Contracts:** `src/radar/contracts.py`. **Fakes and clock:** `src/radar/testkit.py`.
- **Entry:** `python -m radar replay <stream.jsonl>`. It reads `releases.jsonl` and `owners.yaml` next to the stream. A missing input gives `input_missing`.
- **Scaffold state:** until the pipeline exists, the entry exits 3 with `not_built`.
- **Open values:** decide them in [spec/10-decide-before-build.md](spec/10-decide-before-build.md) before the build.
