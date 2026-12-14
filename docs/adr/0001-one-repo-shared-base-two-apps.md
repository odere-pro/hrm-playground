# ADR 0001: One repo with a shared base and one app

**Status:** Accepted, 2026-12-02. Changed, 2026-12-14: one app, `ticket-radar/`.

## Context

- The brief asks for one idea. The app needs a base: model gateway, PII masking, audit, evals and regulation checks.

## Decision

- Keep one repo. `shared/` holds the base; `ticket-radar/` holds the app.
- `make export APP=<app>` builds the submission zip with one app, the base and the root config.

## Consequences

- The base is built and tested once.
- A PII scan runs on the copy before the zip is written.

**Held by:** `scripts/export.sh` and its PII scan; `docs/adr/0006` for the folder rules.
