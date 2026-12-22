# Target architecture: ticket-radar

**Bottom line:** the radar reads each new support ticket, scrubs it, and gets a closed-list signature from the AI Gateway in the Swedish data centre. Code groups the signatures, runs the burst test and raises an alert. A person confirms each alert before any page, bug or QA/RA hand-off. **[Design]**, built on the [ADR](adr/0001-signatures-decide-grouping.md) and the [shared architecture](../../spec/01-shared/3-architecture.md).

## Diagram

```mermaid
flowchart LR
  TS[Ticket system] -->|webhook per new ticket| IN[Ingest + queue]
  subgraph EHR[EHR - Acme product at customers]
    FHIR[(FHIR R4 API)]
    HL7[HL7 v2 ORU^R01 interface]
    LOG[(EHR audit log)]
  end
  HL7 -->|error counts per customer, no message content| IN
  CI[CI/CD release log] --> IN
  CAT[Service catalogue: owners] --> IN
  subgraph SVC[ticket-radar service]
    IN --> SC[Scrubber]
    SC --> NO[Normaliser]
    VA[Validator: closed enums]
    GR[Group: signature + release window]
    BT[Burst test: Poisson tail + 3 customers]
    AL[Alert builder]
    ST[(Store: ids, signatures, counts)]
    AU[Audit writer]
    TE[Telemetry: no content]
    VA --> GR --> BT --> AL
    GR --> ST
  end
  subgraph SDC[Swedish data centre]
    GW[AI Gateway]
  end
  NO -->|scrubbed text| GW
  GW -->|object, action, symptom| VA
  GW -. down .-> KW[Keyword + product-area counts]
  KW --> GR
  AL --> TRI{Person confirms?}
  TRI -- yes --> BUG[Bug in team tracker]
  TRI -- yes, safety flag --> QA[QA/RA vigilance + NIS2 incident process]
  AL --> AU
  AU -->|AuditEvent, own log| ALOG[(Radar audit log)]
  AL --> TE
  TE -->|precision, time-to-detect, other share| OPS[(Monitoring)]
```

The radar does not read the FHIR API and does not write to the EHR audit log. It reads no patient record. Patient data reaches it only by accident, pasted into ticket text.

## Data flow

1. The ticket system sends a webhook per new ticket **[Assumption]**. The ingest step puts it on a queue with replay, so no ticket is lost.
2. The scrubber first cleans the Unicode forms, then masks personnummer, phone, email, names and address. The gateway refuses text that is not masked.
3. The normaliser applies lowercase and removes greeting lines and e-mail sign-offs.
4. The AI Gateway returns `object`, `action` and `symptom` from closed enums. The schema refuses any other value, and that ticket takes the keyword path.
5. The group step groups by signature inside a release window. The store holds ids, signatures and counts, not raw text.
6. The burst test compares a 2 h window with the baseline (Poisson tail) and requires ≥ 3 distinct customers.
7. The alert builder adds counts, baseline, examples, release, suggested team and a safety flag.
8. A person confirms or dismisses the alert in the triage channel. Only a confirm creates a bug or a hand-off.
9. If the safety flag is set, QA/RA sees the cluster at once. QA/RA decides vigilance; the incident manager decides NIS2 reporting.
10. Telemetry holds counts and timings only: precision from confirm and dismiss, time-to-detect, `other` share, scrubber hits.

## How the radar uses HL7 v2

- Customer sites receive lab results as HL7 v2 ORU^R01 messages **[Brief]**. The interface engine counts rejected and failed messages per customer.
- The radar reads these error counts per customer and hour. It never reads the message content.
- If a `lab_result` cluster and an HL7 error rise at the same customers in the same window, the alert gets a higher confidence. This is T-S2 (Should).
- HL7 errors alone never raise an alert. The burst test on tickets stays the only trigger.
- The prototype reads no HL7. The `hl7==0.5.0` spike parsed ORU^R01 ([tech stack](../../spec/09-tech-stack.md)).

## Integration points

| Point | Standard | Owner | Status |
|---|---|---|---|
| New tickets | Webhook, JSON | Support tooling team | **[Assumption]** |
| Release log | CI/CD API | Platform team | **[Assumption]** |
| Owners | Service catalogue | Engineering managers | **[Assumption]** |
| HL7 error counts | Interface engine metrics | EHR integration team | **[Assumption]**, T-S2 |
| Model call | OpenAI-compatible API, Swedish data centre | Gateway owner | **[Brief]** Gateway exists; latency and price open |
| Hand-off | Triage channel, team tracker, QA/RA, incident process | Support lead, QA/RA, incident manager | **[Design]** |

## Changed-assumption answers

These answers moved here from [presentation](../spec/7-presentation.md).

| Change | Answer |
|---|---|
| 10 times the volume | Batch the signature calls. Cache by ticket hash. The burst rule needs new values first: a [simulation](../spec/8-evidence.md#burst-settings-simulation) found 37% of incidents by ticket 5, not 100%. |
| Auto-create bugs | Create internal bugs above a high confidence only. Customer messages stay with a person. |
| No model allowed | Keyword mode exists. Precision drops; show the keyword baseline. |
| Norwegian and Danish tickets | Add eval cases first. The enums do not depend on the language. |
| Gateway down for 1 h | Keyword mode runs. The queue replays the tickets through the gateway when it is back. |
