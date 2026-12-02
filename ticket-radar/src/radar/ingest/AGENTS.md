# AGENTS.md: ingest

**Job:** read the ticket stream, the release log and the owner map into contracts.

- **Requirements:** T-M1.
- **In:** `tickets.jsonl` (one `Ticket` per line), `releases.jsonl` (one `Release` per line), `owners.yaml` (`component: team`).
- **Out:** a tuple of `Ticket`, a tuple of `Release`, an owner map, and a count of bad lines.
- **Rule:** a bad line is counted and skipped. Never print or log the line.
- **Fixtures:** `ticket-radar/tests/fixtures/`.

Public names: none yet.

Planned: load_tickets, load_releases, load_owners.

Planned modules: `ingest/loaders.py` (T-M1) and `ingest/test_loaders.py`.
