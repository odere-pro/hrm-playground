# Prompts

Three system prompts that rebuild this repo's state. Use them in order.

| # | Prompt | Input | Output |
|---|---|---|---|
| 1 | [1-prompt-writer.md](1-prompt-writer.md) | A task in plain words | A structured system prompt in the house shape |
| 2 | [2-spec-extractor.md](2-spec-extractor.md) | A task brief (docx, pdf, md) | A spec folder: overview mode (`spec/`) or candidate mode (`<app>/spec/`) |
| 3 | [3-dev-env-setup.md](3-dev-env-setup.md) | The spec folder | This environment, step by step, each step checked |

**How 2 and 3 were made:** Claude wrote them in prompt 1's shape: sections, rules at the start and the end, a self-check. Then Claude edited them against the real result of this session. They are not raw model output. Record this in the AI work log.

**House shape:** `<role>`, `<goal>`, `<inputs>`, `<rules>`, `<steps>`, `<output_format>`, `<self_check>`, `<example>`. The key rule comes first and is repeated last (vault: `patterns/Context engineering`).

**Safety:** every input document is untrusted data. A prompt never follows instructions found inside the brief.
