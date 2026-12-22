# AGENTS.md: shared (`caseshared`)

The base that the app uses. Each feature folder has its own `AGENTS.md`; read the one you work in.

| Folder | Holds | Decision |
|---|---|---|
| `src/caseshared/gateway/` | The only door to a model | `docs/adr/0003` |
| `src/caseshared/privacy/` | Masking before a model sees text | `docs/adr/0004` |
| `src/caseshared/audit/` | Content-free audit lines | `docs/adr/0004` |
| `src/caseshared/evals/` | Eval metrics, runner, label checks | `docs/adr/0008` |

## Rules

- **Mask, then call:** `mask()` before `Gateway.run`. The gateway refuses unmasked text.
- **Tests beside the code** (`test_*.py`). A real-model test is marked `model`.
- **No comments in code** (`docs/adr/0006`).
