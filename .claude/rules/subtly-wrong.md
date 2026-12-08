---
paths:
  - "*/src/**/fhir/**"
  - "shared/src/caseshared/gateway/**"
---

# Subtly wrong code

[Assumption] The owner has not yet edited this list. The checks come from faults in the repo history and from known FHIR traps. The owner adds, removes or re-orders them.

The reviewer cites a fault as `subtly-wrong #N`. Each check names a fault that tests and types often miss.

1. **Prompt label:** a prompt version label that differs from the version in the code (for example `extract@v1`). Check that one constant gives the label for the run, the audit line and `RESULTS.md`.
2. **Model label:** a model name in a doc, an audit line or a trace that differs from the role in `models.yaml`. Check that code reads the label from the config, not from a copy.
3. **Key fallback:** a default key or secret that code uses when the environment variable is empty (see `audit_key()` in `audit.py`). A dev key is a blocking item outside synthetic runs. Check that a missing key stops the run or is shown as a flagged state.
4. **Date and time zone:** a date made from a timestamp without its offset. A naive `now()` or `today()`. A date compared with a datetime. Check that code converts to one zone before it takes the date.
5. **Date precision:** a FHIR date with only a year or a month read as the first day. Check that code keeps the precision or rejects the value.
6. **Units:** a number compared with a limit, with no unit check (for example mg and g, or mmol/L and mg/dL). Check that code reads the unit and converts, or refuses the value.
7. **Empty lists:** `any([])`, `all([])`, `max([])`, an index `[0]`, or a division by a count on a list that can be empty. Check the result for an empty bundle and for a missing element.
8. **Code systems:** a code compared without its system (ATC, ICD-10, LOINC, SNOMED CT, a local code). Check that the system and the code are compared together.
9. **Missing or unknown values:** a missing field turned into a default (`""`, `0`, `False`) that looks like a real value. Check that code keeps "unknown" as its own state.
10. **Status filter:** a resource used without its status (a stopped medication, an entered-in-error observation, a refuted condition). Check that code filters on status before it counts the resource.
