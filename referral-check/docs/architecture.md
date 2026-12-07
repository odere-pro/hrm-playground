# Target architecture: referral-check

**Bottom line:** the EHR calls the service when the GP signs a referral. The service reads FHIR R4 data as that GP, and code decides each finding. The model only extracts a status and a quote per element, through the AI Gateway in the Swedish data centre. The service never blocks sending. **[Design]**, built on the [ADR](adr/0001-rules-decide-model-extracts.md) and the [shared architecture](../../spec/01-shared/3-architecture.md).

## Diagram

```mermaid
flowchart LR
  GP[GP in the EHR] -->|sign: CDS Hooks call, user token| API[referral-check API]
  subgraph EHR[EHR - Acme]
    FHIR[(FHIR R4 API)]
    LOG[(EHR audit log)]
  end
  LAB[Lab system] -->|HL7 v2 ORU^R01| IF[HL7 v2 interface]
  IF -->|parsed to FHIR Observation| FHIR
  API -->|read as the GP| FHIR
  subgraph SVC[referral-check service]
    API --> RD[FHIR reader: Referral]
    CL[(Checklist per receiving unit, versioned)] --> RU[Rules: record check, lab age]
    RD --> RU
    RD --> MK[Masker]
    VA[Validator: schema + quote]
    MG[Merge: code decides]
    RU --> MG
    VA --> MG
    MG --> CARD[Card with findings]
    AU[Audit writer]
    TE[Telemetry: no content]
  end
  subgraph SDC[Swedish data centre]
    GW[AI Gateway]
  end
  MK -->|masked text + element list| GW
  GW -->|status + quote per element| VA
  GW -. down or > 10 s .-> RU
  CARD -->|findings, evidence, source| GP
  MG --> AU
  AU -->|AuditEvent + Provenance| LOG
  MG --> TE
  TE -->|latency, degraded rate, accept/dismiss counts| OPS[(Monitoring)]
```

## Data flow

1. The GP signs the referral. The EHR sends a CDS Hooks call with the GP's token **[Assumption]**.
2. The FHIR reader reads ServiceRequest, Observation, MedicationStatement and Condition **as the GP**. It uses no service account.
3. The rules load the checklist for the receiving unit. The clinic owns each checklist version.
4. The rules check structured data: active medicines, and lab age against the checklist maximum.
5. The masker removes name, personnummer, phone and address. The gateway refuses text that is not masked.
6. The AI Gateway returns a status and an exact quote per element. The validator downgrades a quote that is not in the sent text to `unclear`.
7. The merge step decides each finding. The record wins for facts. Text against the record gives `conflict`.
8. The card goes back to the GP within 2 s (p95 target). After 10 s, the service returns a rules-only result with `degraded: true`.
9. The audit writer sends AuditEvent and Provenance to the EHR audit log. Audit lines hold ids, versions, hashes and timings, not free text.
10. Telemetry holds counts and timings only: latency, degraded rate, accept and dismiss per element.

## How the service uses HL7 v2

- The lab system sends results as HL7 v2 ORU^R01 messages. The brief names HL7 v2 as an EHR interface **[Brief]**.
- The EHR interface parses each OBX segment into a FHIR Observation. The service reads only the Observation, not the raw message.
- The rules take the lab date from `Observation.effectiveDateTime` (OBX-14, else OBR-7). They compare it with `max_lab_age` in the checklist.
- An old lab result gives the finding `outdated` (R-M3). A lab that is not in FHIR yet gives `missing`, with the hint "check the lab feed".
- A rise in "check the lab feed" findings can show a fault in the EHR, which can be a device. Telemetry sends that count to the EHR product team and QA/RA. QA/RA decides vigilance.
- The prototype reads FHIR bundle files only. HL7 parsing is "Not now" in [requirements](../spec/2-requirements.md). The `hl7==0.5.0` spike parsed ORU^R01 ([tech stack](../../spec/09-tech-stack.md)).

## Integration points

| Point | Standard | Owner | Status |
|---|---|---|---|
| Call at sign | CDS Hooks, SMART on FHIR token | EHR team | **[Assumption]**, open question 16 in [open questions](../../spec/04-open-questions.md) |
| Record read | FHIR R4 REST, user context | EHR team | **[Brief]** FHIR R4 API exists |
| Lab results | HL7 v2 ORU^R01 → FHIR Observation | EHR integration team | **[Brief]** HL7 v2 exists; mapping **[Assumption]** |
| Model call | OpenAI-compatible API, Swedish data centre | Gateway owner | **[Brief]** Gateway exists; latency and price open |
| Audit | FHIR AuditEvent + Provenance into the EHR log | EHR team | **[Design]**; PDL log follow-up |

## Changed-assumption answers

These answers moved here from [presentation](../spec/7-presentation.md).

| Change | Answer |
|---|---|
| Suggest tests too | The tool becomes a medical device (likely class IIa). AI Act high-risk duties apply from 2 Aug 2028. Build it as a separate module with a clinical evaluation. |
| Gateway p95 is 10 s | Run the check at draft save, async. Show the card before the GP signs. |
| Real data in a pilot | DPIA, processor contract and log follow-up with the region come first. |
| On-premises model only | Change the route in `models.yaml`. Run the eval again to requalify the model. |
| No CDS Hooks in the EHR | Use a launch button with SMART on FHIR. The GP starts the check by hand. |
| No medication in FHIR | Read medication from the note text. Mark it `source: ai` and lower the recall target for that element. |
