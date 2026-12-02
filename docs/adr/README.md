# Architecture decisions

One file per decision. Each ADR names the check that holds it, so a person or `make check` can see when code drifts from it.

| ADR | Decision | Held by |
|---|---|---|
| [0001](0001-one-repo-shared-base-two-apps.md) | One repo: a shared base and two candidate apps | `make export` builds one app |
| [0002](0002-code-before-model.md) | Code before model; code checks every model answer | `reviewer` agent, `make regcheck` |
| [0003](0003-pydanticai-behind-one-gateway.md) | PydanticAI and pydantic-evals behind one gateway | gateway tests, `GDPR-06` |
| [0004](0004-pii-never-reaches-a-model.md) | Personal data never reaches a model | hooks, gateway, `make pii-scan` |
| [0005](0005-regulations-declared-and-checked.md) | Each app declares its regulations; code and skills check them | `make regcheck`, `make skills-lint` |
| [0006](0006-feature-folders-no-code-comments.md) | Feature folders with AGENTS.md; no comments in code | `make lint-code`, harness test |
| [0007](0007-simplified-technical-english.md) | Docs follow Simplified Technical English | `make lint-style` |
| [0008](0008-skills-and-agents-are-evaluated.md) | Skills and agents have evals | `make skills-lint`, `make eval-skills` |

App decisions: [referral-check](../../referral-check/docs/adr/0001-rules-decide-model-extracts.md) · [ticket-radar](../../ticket-radar/docs/adr/0001-signatures-decide-grouping.md).
