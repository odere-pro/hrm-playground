# AGENTS.md: errors

Gives errors a fixed message and separate fields, so a message never carries record text (OSL 25 kap 1 §).

Public names: `Detailed`, `DetailedValueError`, `DetailedTypeError`, `describe`.

## Rules

- **No variable in a message.** Put a file name, a key or a count in a field: `raise X("unknown role", role=name)`.
- **`describe` is for developer tools only.** A CLI prints it. A log line, a screen and a trace do not.
- **A new error class** takes `Detailed` first: `class MyError(Detailed, ValueError)`.

## Files

- `__init__.py` + `test_errors.py`.

## Check

`make test-fast ARGS="-k errors"`; `OSL-02` in `make regcheck`.
