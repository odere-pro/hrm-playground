---
paths:
  - "**/*.py"
---

# Python

- Python 3.12, full type hints, `from __future__ import annotations`. mypy strict, ruff, line length 120.
- Tests beside the code (`test_*.py`), marked `@pytest.mark.req("<ID>")`.
- Return new objects; never mutate inputs. Pydantic models with `extra="forbid"` at boundaries.
- Only `shared/src/caseshared/gateway/factory.py` imports a model provider.
