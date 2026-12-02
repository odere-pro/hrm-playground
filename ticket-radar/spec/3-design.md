# 3. Design

## Flow

```mermaid
flowchart LR
  T[tickets.jsonl] --> S[privacy: scrub]
  S --> N[normalise]
  N --> G[gateway: signature]
  G --> K[group by signature + release]
  K --> B[burst test]
  B --> A[alert]
  A --> H{human confirms?}
  H -- yes --> P[page team / notify QA-RA]
  G -. down .-> W[keyword + area counts]
  W --> B
```

## Folders (step 2)

```text
ticket-radar/src/radar/
  ingest/     tickets, release log, owner map
  signature/  prompt signature@v1.md, enums, cache by ticket hash
  group/      signature + release window
  detect/     Poisson burst, distinct customers, slow trend (Should)
  alert/      alert model, CLI view, confirm/dismiss
  cli.py  wiring.py
```

## Signature contract

```json
{"object": "lab_result", "action": "view", "symptom": "missing_or_empty", "component_hint": "lab-list"}
```

Enums (v1):

- object: lab_result, prescription, referral, medication_list, appointment, note, login, other
- action: view, print, save, send, search, login, other
- symptom: missing_or_empty, error_message, slow, wrong_content, crash, question, other

## Alert contract

The JSON below matches `radar.contracts.Alert`. Code fills every field. No field comes from a model.

```json
{"alert_id": "a-003", "title": "lab_result/view/missing_or_empty after 24.2",
 "signature": "lab_result/view/missing_or_empty", "count": 5, "baseline_per_hour": 0.5,
 "first_seen": "2026-11-30T07:40:00", "customers": 3, "release": "24.2", "team": "Lab",
 "examples": ["T-101", "T-107", "T-112"], "safety_flag": true, "degraded": false,
 "source": "ai", "versions": {"prompt": "signature@v1", "enums": "v1", "model": "<pinned id>"}}
```

- `alert_id`: `a-NNN`, in the order the replay raises the alerts.
- `source`: `ai` when the signature step made the groups; `rules` when the keyword path made them (T-M11).
- `examples`: ticket ids only, at most 3.
- `safety_flag`: the QA/RA view lists the alert at once. That is not a page. Paging a team still needs a confirm (T-M8).
- The rules for `count`, `first_seen`, `team` and `safety_flag` are open. See [10-decide-before-build](10-decide-before-build.md).

## Stack

Same base as referral check. Burst test in plain Python (Poisson tail). Embeddings: local `embeddinggemma-2`, hints only.
