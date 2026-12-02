# ADR 0002: Code before model

**Status:** Accepted, 2026-12-02.

## Context

- Model output changes between runs and models. Text in a referral or ticket can steer a model.
- Regulators and QA/RA need results that a person can repeat and trace.
- The `budget-buddy` and `ocr-reader` projects use the same rule: the model suggests, code decides.

## Decision

- If code can compute or check a result, code does it. This covers numbers, dates, counts, grouping, masking and decisions.
- A model only reads language. It returns a closed schema and has no tools.
- Code checks every model answer: schema, enum, quote found in the text, rules agree.
- A new model call needs one written line: why code cannot do it.

## Consequences

- Results repeat, and tests can pin them with a fake model.
- Some nuance stays hard for code, for example "the question is too vague". The model handles it, and an eval measures it.

**Held by:** `.claude/rules/working.md` §1, the `reviewer` agent, `MDR-02` and `AIA-01` in `make regcheck`.

**Update 2026-12-02:** The rule moved to the `house-rules` plugin (`rules/working.md`). The plugin adds it at session start.
