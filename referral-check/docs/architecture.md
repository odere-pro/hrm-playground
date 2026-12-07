# Target architecture: referral-check

**Bottom line:** the EHR calls the service when the GP signs a referral. The service reads FHIR R4 data as that GP, and code decides each finding. The model only extracts a status and a quote per element, through the AI Gateway in the Swedish data centre. The service never blocks sending. **[Design]**, built on the [ADR](adr/0001-rules-decide-model-extracts.md) and the [shared architecture](../../spec/01-shared/3-architecture.md).

## Words used here

| Word | Meaning |
|---|---|
| GP | General practitioner: the family doctor who writes the referral |
| Referral | A letter from the GP that asks a specialist to see a patient |
| EHR | Electronic health record: the system that holds the patient records. Acme makes it |
| FHIR R4 | A standard format for health data, so that systems can exchange it. R4 is the version |
| HL7 v2 | An older message format. Lab systems use it to send test results |
| API | A door that lets one program ask another program for data |
| CDS Hooks | A standard way for the EHR to call a service at a fixed moment, here when the GP signs |
| PII | Personal data that identifies a person: name, personal number, phone, address |
| AI Gateway | The one door between the service and a language model. It checks each request before it goes out |
| Local model | A language model that runs on this computer. No data leaves the machine |
| OpenRouter | An internet service that runs many language models. Use it for synthetic data only |
| Quote | The exact words from the referral that the model gives as evidence |
| Card | The short result that the GP sees: what is missing, with the evidence |
| PDL | The Swedish Patient Data Act. It says who can read patient data, and that each read is logged |
| Rules-only, degraded | The result when the model does not answer. Code checks the record data alone, and the result has the flag `degraded: true` |

## Diagram

```mermaid
flowchart LR
  GP["GP (family doctor)"] -->|"sign: CDS Hooks (EHR call), user token"| API[referral-check API]
  subgraph EHR["EHR (patient records) - Acme"]
    FHIR[("FHIR R4 API (health data format)")]
    LOG[("EHR log: who read what")]
  end
  LAB[Lab system] -->|"HL7 v2 (lab message format)"| IF[HL7 v2 interface]
  IF -->|parsed to FHIR Observation| FHIR
  API -->|read as the GP| FHIR
  subgraph SVC[referral-check service]
    API --> RD[FHIR reader: Referral]
    CL[(Checklist per receiving unit, versioned)] --> RU[Rules: record check, lab age]
    RD --> RU
    RD --> MK["Masker: hides PII (personal data)"]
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

The prototype calls the local model by default. The choice of an OpenRouter model with `MODEL=` is planned and is not built yet.

## How the doctor's system calls the service and shows the result

The service is a backend only. It has no screen. The EHR calls it and shows the result in its own referral screen **[Assumption]**, open question 16.

**Trigger:**

1. The GP writes the referral in the EHR and clicks **Sign**.
2. The EHR sends one HTTPS call to the service: the CDS Hooks `order-sign` hook.
3. The call holds the referral id, the patient id and a SMART on FHIR token. The token is a short-lived key with the GP's own access rights.
4. The service reads the FHIR data with that token. It cannot see more than the GP.

**Result:**

1. The service runs the check and returns one CDS Hooks card for each finding.
2. The EHR shows the cards in the signing screen, before the referral leaves.
3. On each card, the GP fixes the letter, dismisses the card or sends anyway. Send anyway always works.
4. The EHR sends the choice back. Telemetry counts accepted and dismissed cards, with no text.

```text
GP clicks Sign
  -> EHR: CDS Hooks call (referral id, patient id, GP token)
     -> service reads FHIR as the GP, then runs the check
     <- cards (finding, evidence, source)
  <- EHR shows the cards; the GP fixes, dismisses or sends anyway
```

**If the EHR has no CDS Hooks:** a "Check referral" button in the EHR starts a SMART on FHIR app launch. The GP starts the check by hand.

**In the prototype:** `make run BUNDLE=05` takes the place of the EHR call. A FHIR bundle file takes the place of the FHIR API. The JSON result or the local web page (R-S1) takes the place of the cards. The check code is the same.

## Where the logs go

The service writes three kinds of records. None of them holds letter text, names or prompts.

| Record | What it holds | Target | Prototype | Who reads it |
|---|---|---|---|---|
| Audit line (PDL log) | Who checked, which patient as a keyed hash, versions, result code, time | FHIR AuditEvent and Provenance in the EHR audit log | One JSON line per check in `referral-check/out/audit.jsonl` (eval: `out/eval-audit.jsonl`) | The region, in its log follow-up |
| Telemetry | Counts and timings: latency, degraded rate, accepted and dismissed cards | Monitoring | `make cost` reads `eval/calls.jsonl` | The product team and QA/RA |
| Traces | One span per model call, with `include_content=False` | Monitoring | Off by default; tests write spans to a temp file | Developers, to find slow or failed calls |

- One audit line for each check, also when the check fails (R-M10, PDL-01).
- Without `AUDIT_HMAC_KEY`, the check does not run, so no check goes without a log line.

## One check, step by step

```mermaid
flowchart LR
  R["Read record: FHIR (data file)"] --> C["Check record: medicines, labs"]
  C --> H["Hide names: PII (personal data)"]
  H --> M["Model reads: status + quote"]
  M --> Q["Check quote: words in the letter?"]
  Q --> J["Join results: the record wins"]
  C --> J
  M -. "down or over 10 s" .-> J
  J --> G["Card to GP (family doctor)"]
  J --> L["Log line: codes, no text"]
```

In plain words:

1. The GP writes a referral and clicks "sign".
2. The EHR sends the referral to the service.
3. The service reads the record with the GP's own access rights. It cannot see more than the GP.
4. Code checks the record. Are the current medicines listed? Are the lab results new enough?
5. Code hides the name and other personal data in the letter text.
6. The masked text goes through the gateway to the model. For each checklist item, the model says if the item is in the letter and gives the exact words.
7. Code checks that each quote is in the letter. If a quote is not there, the item becomes `unclear`.
8. Code joins the record and the model answers. If they do not agree, the record wins.
9. The GP sees what is missing, with the evidence. The GP fixes the letter or sends it as it is.
10. The service writes one log line: who checked, which patient as a secret code, and when. The line holds no letter text.

If the model is slow or down, the service skips steps 6 and 7. The GP gets a result from the record data alone, marked `degraded`. The GP can always send the referral.

The model never decides, never gives medical advice and never sees a name. Code makes each decision.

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
