# 3. Shared architecture

**[Brief]** fixes the EHR (FHIR R4 / HL7 v2) and the AI Gateway. The rest is **[Design]**.

```mermaid
flowchart LR
  U[User in EHR] --> A[Adapter: read as logged-in user]
  E[(EHR: FHIR R4, HL7 v2)] --> A
  A --> R[Rules in plain code]
  A --> M[Minimiser: remove identifiers]
  M --> G[Acme AI Gateway]
  G --> V[Validator: schema + sources]
  R --> X[Merge]
  V --> X
  X --> H[Human reviews and decides]
  G -. down or slow .-> F[Fallback: rules only, labelled]
  F --> H
  A -.-> L[(Audit log)]
  X -.-> L
  H -.-> L
```

## Seven design rules

1. Read data **as the logged-in user**. Never show more than the EHR would.
2. Run plain-code rules first. Use AI only for language.
3. Send the minimum text to AI, through the Gateway only.
4. Treat all free text as **untrusted** (it can hold a prompt injection). The model has **no tools**.
5. Check every output: JSON schema + source exists.
6. Label output as AI. A human decides.
7. Log who, what, when, versions and hashes. **No patient free text in app logs.**

Hashes of patient data are still personal data when they can be linked back. Use a keyed hash and protect the log. The Gateway also logs every call: ask what it stores and for how long.

## Differences per case

| Case | Source | AI route |
|---|---|---|
| 1, 2 | EHR | AI Gateway |
| 3 | Ticket system (tickets can hold patient data) | AI Gateway |
| 4 | Code repository | Approved coding assistant or Gateway |

## Assumptions to confirm with Anna or the EHR team

- **SMART on FHIR** (app login as the user) and **CDS Hooks** (EHR calls a service at a moment such as sign)
- FHIR types beyond the brief: MedicationStatement, MedicationAdministration, Condition, Encounter, DocumentReference, Composition, AuditEvent, Provenance
- If missing: use a launch button plus the four known data types, and notes instead of structured medication.

HL7 v2 (message type ORU^R01) brings lab results. Parse in production; optional in the prototype. Use FHIR Observation there.
