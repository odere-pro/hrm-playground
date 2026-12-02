# Target product

**[Design]**. The ticket system and its webhook are **[Assumption]**.

## Data flow

1. Ticket system (ITSM) sends a webhook per new or updated ticket.
2. Scrubber runs first. Text goes through the **AI Gateway** (tickets can contain patient data).
3. Clusters and burst state in Postgres + vector extension. Raw text stays in ITSM.
4. Release data from CI/CD. Owners from service catalogue or CODEOWNERS.
5. Optional: HL7 engine errors (negative acknowledgements, rejected ORU messages) per customer. Lab cluster + error spike = much stronger signal. **This is the EHR integration story.**
6. Alert to triage channel. On confirm: bug in team tracker with link. Safety clusters also notify QA/RA.
7. Audit: who confirmed or dismissed, model and threshold versions.

Do not wait for confirmation to let QA/RA **see** a possible safety cluster. Whether unconfirmed clusters are pushed to QA/RA is an [open question](../../04-open-questions.md).

> **Superseded (2026-12-02):** a spike showed embeddings cannot tell "same bug" from "same module, different bug" (best 5 of 9 pairs). The current design groups by a closed-list signature: [ticket-radar ADR](../../../ticket-radar/spec/6-product.md).

## ADR-001. Embeddings + clustering + burst test; LLM only for labels

- **Context:** hundreds of tickets, near real time, cost matters, alerts must be explainable.
- **Options:** (A) LLM classifies every ticket. (B) Keywords and area counts. (C) Embeddings, density clustering, statistical burst test, LLM once per cluster.
- **Decision:** C.
- **Consequences:**
  - \+ Cheap: one embedding per ticket. Explainable: "7 tickets in 90 min vs 0.5/h". Tunable and testable.
  - − Needs an embedding model on the Gateway, tuning per product and a slow-trend detector.

## NFRs

| Area | Requirement |
|---|---|
| Data protection | Scrub first; still treat as patient data; Gateway only |
| Retention | Ids, embeddings, titles; no raw text; ITSM policy. Embeddings and titles may still reveal data: protect them |
| Latency | Clustered < 1 min; alert < 5 min after threshold |
| Throughput | 1,000 tickets/hour peak |
| Availability | Keyword mode; queue with replay, no ticket lost |
| Cost | One embedding per ticket, one LLM call per new cluster; track per release |
| Explainability | Counts, baseline, examples, threshold version |
| Access | Support and engineering roles; customer names for support only |

## Test and release

- CI: replay stream + pairs on each threshold, model, prompt change. Detection time and precision must not get worse.
- Shadow for two releases (compare with humans) → live for one team.
- Monitor: precision from confirm/dismiss, time-to-detect vs human report, cluster drift, scrubber hits.
