---
paths:
  - "*/spec/regulations.yaml"
  - "**/prompts/**"
  - "models.yaml"
  - "*/spec/README.md"
---

# Regulations

- Each app declares its regulations in `spec/regulations.yaml`; each id needs a `reg-check:<id>` skill in the `reg-check` plugin.
- Changing the intended purpose, a prompt or a model triggers the matching `reg-check:<id>` skill and `make regcheck`.
- Prompts are files named `<name>@v<N>.md`. Never edit a released version; add `@v<N+1>`.
- Never write "compliant". Write "no violations found by these checks".
