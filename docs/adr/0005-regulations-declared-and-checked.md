# ADR 0005: Each app declares its regulations, and code and skills check them

**Status:** Accepted, 2026-12-02. Map: `spec/08-regulation-map.md`.

## Context

- GDPR, Swedish patient data law, MDR, the AI Act, EHDS and NIS2 apply in different ways to each app.
- A rule that lives only in a document drifts from the code.

## Decision

- Each app lists its regulations in `spec/regulations.yaml`: level, reason and the requirements that meet it.
- One skill per regulation (`reg-<id>`) loads by itself when work touches that area.
- `scripts/regcheck/` holds the rules. Code checks give PASS or FAIL. Review questions give REVIEW.
- Output never says "compliant". It says "no violations found by these checks".

## Consequences

- A violation that code can see fails `make check`.
- Legal judgement stays with QA/RA and the DPO. The tool lists questions; it does not answer them.

**Held by:** `make regcheck`, planted-violation tests, `make skills-lint` (rule tables match the registry).

**Update 2026-12-02:** The rules and skills moved to the `reg-check` plugin. The skills are `reg-check:<id>`. `make regcheck` runs `regkit_regcheck`.
