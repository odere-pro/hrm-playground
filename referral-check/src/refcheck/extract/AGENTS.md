# AGENTS.md: extract

Asks the model for a status and an exact quote per checklist element, through the gateway.

Requirements: R-M4, R-M5, R-M9, R-M12.

Public names: ElementStatus, ExtractResult (`schema.py`), Extraction, extract (`call.py`), model_findings (`findings.py`).

Modules: `schema.py` (R-M5), `call.py` (R-M4), `findings.py` (R-M5, S5), tests beside them. The prompt is `prompts/extract@v1.md`. `Extraction.model` is None when no model call ran (PII refusal).

## Rules

- **Mask, then call:** `caseshared.privacy.mask` runs before `Gateway.run`.
- **Fence:** the referral text goes in `<untrusted_referral>` tags with `caseshared.privacy.fence.fenced`.
- **Prompt:** `prompts/extract@v1.md`. Never edit a released version; add `@v2`.
- **Closed schema:** statuses are `present`, `stated_absent`, `missing` and `unclear`.
- **Degraded:** a model error or a timeout over 10 s (ADR 0003) gives no output. Wiring then returns a rules-only result.
- **No clinical advice:** the prompt never asks for a diagnosis, test, treatment or urgency.

## Check

`make test-fast ARGS="-k extract"`; `make regcheck REG=mdr APP=referral-check`.
