# 3. Design

## Flow

```mermaid
flowchart LR
  B[FHIR bundle file] --> A[fhir: Referral]
  C[rules/cardiology.yaml] --> R[rules: record check]
  A --> R
  A --> M[privacy: mask]
  M --> G[gateway: PydanticAI]
  G --> V[validate: schema + quote]
  R --> X[merge]
  V --> X
  X --> O[Findings + audit line]
  G -. down / slow .-> F[rules only, degraded]
  F --> O
```

## Folders (step 2)

```text
referral-check/src/refcheck/
  fhir/      bundle -> Referral (fhir.resources R4B)
  rules/     checklist model, record check
  extract/   prompt extract@v1.md, Result schema, call via gateway
  validate/  quote check
  merge/     findings, conflicts
  web/       FastAPI page (Should)
  cli.py  wiring.py
```

## Contracts

```json
{"referral_id": "sr-007", "specialty": "cardiology", "complete": false, "degraded": false,
 "findings": [{"element": "current_medication", "status": "missing", "source": "ai",
               "evidence": null, "ehr_hint": "3 active MedicationStatement"},
              {"element": "clinical_question", "status": "unclear", "source": "ai",
               "evidence": "Please assess."}],
 "versions": {"rules": "cardiology-v1", "prompt": "extract@v1", "model": "local/gemma4:e4b-mlx"}}
```

`versions.model` is `null` when no model call runs (for example after a PII refusal). The test `versions.model is null when no model call runs` holds this line.

Audit line (no free text): `ts, request_id, user, patient_ref (HMAC), rules, prompt, model, route, degraded, n_findings, latency_ms, in_hash, out_hash`.

## Model call

- `shared/caseshared/gateway`: PydanticAI `Agent(FallbackModel(primary, backup), output_type=NativeOutput(Result), retries=2)`.
- Settings: `temperature=0`, `openai_reasoning_effort="none"`; traces `include_content=False`.
- Prompt: system rules + element list; referral fenced as `<untrusted_referral>`.

## Stack

Python 3.12, uv, pydantic, PydanticAI 2.77.0, pydantic-evals, fhir.resources 8.4.0, FastAPI. Details: [../../spec/09-tech-stack.md](../../spec/09-tech-stack.md).
