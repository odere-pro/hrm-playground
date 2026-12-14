# ADR 0001: One repo with a shared base and two candidate apps

**Status:** Accepted, 2026-12-02. Changed, 2026-12-14: the referral check moved to its own repo, `acme-reference-check`. This repo now holds one app, `ticket-radar/`.

## Context

- The brief asks for one idea. On 2026-12-02 two candidates were open: referral check and ticket radar.
- Both need the same base: model gateway, PII masking, audit, evals and regulation checks.

## Decision

- Keep one repo. `shared/` holds the base; `ticket-radar/` holds the app. The referral check moved to its own repo.
- `make export APP=<app>` builds the submission zip with one app, the base and the root config.

## Consequences

- The base is built and tested once.
- The export must leave out the other app. A PII scan runs on the copy before the zip is written.

**Held by:** `scripts/export.sh` and its PII scan; `docs/adr/0006` for the folder rules.
