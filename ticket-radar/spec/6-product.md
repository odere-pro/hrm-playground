# 6. Target product

## Data flow

1. Ticket system webhook per new ticket **[Assumption]**.
2. Scrub → AI Gateway (tickets can hold patient data) → signature.
3. Clusters and burst state in a small store (ids, signatures, counts; no raw text).
4. Release data from CI/CD; owners from the service catalogue.
5. Optional: HL7 interface errors per customer raise lab-alert confidence.
6. Alert → triage channel → confirm → bug in the team tracker; safety clusters → QA/RA (vigilance) and the NIS2 incident process.

## ADR-001: closed-list signatures decide grouping; embeddings only hint

- **Context:** hundreds of tickets, near real time, explainable alerts. Spike: embeddings scored different bugs as similar as same bugs.
- **Options:** (A) embeddings + clustering; (B) keyword rules; (C) small model gives a closed-list signature, code groups and tests bursts.
- **Decision:** C.
- **Consequences:** explainable ("5 in 92 min vs 0.5/h"), cheap, testable. Enums need care and versions; unknowns land in `other`.

## NFRs

**Bottom line:** one NFR is measured, four are targets, and two rest on assumptions about other systems. Each assumption has a question for its owner. **Source:** `measured` = [evidence](8-evidence.md), `target` = our goal, `assumption` = not confirmed.

| Area | Requirement | Source | Question for the owner |
|---|---|---|---|
| Data protection | Scrub first; gateway only; no raw text stored | target | – |
| Latency | Signature < 1 min after ticket; alert < 5 min after threshold | measured in the dress rehearsal, local `gemma4:e4b-mlx`, n = 25 calls: p50 0.47 s, p95 0.64 s; first cold call 1.65 s ([rehearsal](../../docs/rehearsal.md)) | Gateway owner: what is the p95 latency for a 430-token call? |
| Throughput | 1,000 tickets/hour peak | assumption | Gateway owner: what rate limit per tenant? Support lead: what is the real peak per hour? |
| Availability | Keyword mode; queue with replay; no ticket lost | target | – |
| Cost | One small call per ticket, about $0.000029 (below) | measured tokens, list price | Gateway owner: what is the price per 1M tokens, and who pays? |
| Explainability | Counts, baseline, examples, versions on every alert | target | – |
| Access | Support and engineering roles only | target | – |

## Cost per call (measured tokens)

**Bottom line:** one signature call costs about **$0.000029** at the recorded list price, so the 1,000-ticket peak hour costs about $0.029. On the local model the cost per token is $0.

| Input | Value | Source |
|---|---|---|
| Input tokens | p50 419, p95 422 | measured, dress rehearsal, n = 25 calls on the 3 sample cases |
| Output tokens | p50 40, p95 47 | measured, same run |
| Price | $0.05 in / $0.20 out per 1M tokens | `models.yaml` `price` of `openrouter/nemotron-3.5-lightning`: OpenRouter list price, 25 Nov 2026 |

Arithmetic: 419 × $0.05 / 1,000,000 = $0.0000210. 40 × $0.20 / 1,000,000 = $0.0000080. Sum = $0.000029 per call.

- `make cost APP=ticket-radar` prints these numbers from `eval/calls.jsonl` after an eval run.
- The tokens come from `gemma4:e4b-mlx`. Another model counts tokens in a different way, so the priced model can differ by some percent.
- Granite 8B has no list price on record. Nemotron Lightning is the priced candidate for the `classify` role.
- The cache by ticket hash makes a repeated ticket cost $0.
- The production price comes from the gateway owner (open question 17 in [open questions](../../spec/04-open-questions.md)).

## Test, release and monitor output that is not deterministic

**Bottom line:** code groups and decides alerts, so only the signature step varies. We test it with repeated eval runs, release it in shadow first, and watch precision. Shared method: [test, release, monitor](../../spec/01-shared/5-test-release-monitor.md).

- **Test:** run the 25 labelled cases several times with temperature 0, a pinned model and a pinned prompt. Report pair grouping F1 (target ≥ 0.85) and its spread.
- **Test the stream:** replay the 72 h stream. The planted incident must alert by the 5th ticket. False alerts must stay ≤ 1 per day of noise.
- **Test the safety net:** injection tickets must change 0 priorities and 0 teams. Planted PII must be 100% masked.
- **Release:** a new model, prompt or enum version runs the full eval first. A regression on any threshold stops the release.

## Release and monitor

**Release gates:** a DPIA comes before the radar reads real tickets, because customers paste patient data into them. QA/RA and the incident manager agree the hand-off first.

1. Shadow for two releases. Compare the alerts with human detection.
2. Live for one team. A person confirms every alert.

**Monitor:** precision from confirm and dismiss, time-to-detect, `other` share and scrubber hits. If the `other` share passes 20% in a week, review the enums.
