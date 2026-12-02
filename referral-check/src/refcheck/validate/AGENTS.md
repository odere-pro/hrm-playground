# AGENTS.md: validate

Checks each model answer against the text that the model received.

Requirements: R-M6.

Public names: none yet.

Planned: check_quotes.

Planned modules: `validate/quotes.py` (R-M6) and `validate/test_quotes.py`.

## Rules

- **Quote check:** a quote that is not in the sent text turns the status into `unclear`.
- **Compare with the masked text:** the model saw tokens like `[NAME-1]`, so the check uses the same text.
- **Return new objects:** never change the model output in place.

## Check

`make test-fast ARGS="-k validate"`.
