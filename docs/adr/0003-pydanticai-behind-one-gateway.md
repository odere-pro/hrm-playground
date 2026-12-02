# ADR 0003: PydanticAI and pydantic-evals behind one gateway

**Status:** Accepted, 2026-12-02. Spike results: `spec/09-tech-stack.md`.

## Context

- We need a model switch, a model per task, fallback, structured output, traces and evals.
- A spike on this machine tested PydanticAI 2.77.0 with Ollama. Calls took 10–21 s until `openai_reasoning_effort` was `none`; then 1.5 s.
- Default traces held the prompt text.

## Decision

- Use PydanticAI for model calls and pydantic-evals for evals. Pin the versions.
- `shared/src/caseshared/gateway/` is the only door to a model. Only `factory.py` imports a provider.
- `models.yaml` names routes (local Ollama, OpenRouter) and a primary model per role. Each model has data-heritage fields.
- Traces use `include_content=False`.

## Consequences

- One config line changes a model. The AI Gateway is one more `openai_compatible` route.
- PydanticAI changes often, so an upgrade needs the gateway tests and an eval run.

**Held by:** gateway tests, `make test-model`, `GDPR-04` and `GDPR-06` in `make regcheck`.
