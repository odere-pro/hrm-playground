# ADR 0007: Docs follow Simplified Technical English

**Status:** Accepted, 2026-12-02.

## Context

- Readers include reviewers under time pressure and agents with a limited context.
- ASD-STE100 Simplified Technical English is the aerospace and defence standard for manuals. US Army writing (AR 25-50) puts the bottom line up front.

## Decision

- Docs, specs, prompts and AGENTS.md follow `.claude/rules/writing.md`.
- The key rules: the point comes first, at most 25 words per sentence, at most 6 sentences per paragraph, active voice and simple words.
- `make lint-style` checks the mechanical rules. A person checks the rest.

## Consequences

- Some long technical lists move into tables or bullets.
- Quotes from the brief keep their words.

**Held by:** `make lint-style`.

**Update 2026-12-02:** The writing rules moved to the `house-rules` plugin (`rules/writing.md`). `make lint-style` runs `regkit_lints.lint_style`.
