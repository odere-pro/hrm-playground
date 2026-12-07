# AGENTS.md: validate

Checks each model answer against the text that the model received.

Requirements: R-M6, R-M12.

Public names: check_quotes (`validate/quotes.py`).

Modules: `quotes.py` (R-M6, R-M12). Tests: `validate/test_quotes.py` (R-M6) and `validate/test_injection.py` (R-M12).

## Rules

- **Quote check:** a quote that is not in the sent text turns the status into `unclear`.
- **Instruction-like text (S15):** a quote that sits only inside an instruction-like sentence is not evidence. Injection text cannot mark a referral complete (R-M12).
- **Compare with the masked text:** the model saw tokens like `[NAME-1]`, so the check uses the same text.
- **Return new objects:** never change the model output in place.

## Check

`make test-fast ARGS="-k validate"`.
