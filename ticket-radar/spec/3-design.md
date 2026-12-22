# 3. Design

**Bottom line:** the radar works with no model first. Code reads, cleans, groups, tests for a burst and raises the alert. The model adds one thing: a better group key. When it fails, the keyword key is still there.

## Flow

```mermaid
flowchart LR
  T[tickets.jsonl] --> S[clean + scrub]
  S --> N[normalise]
  N --> W[keyword key: always]
  N --> G[gateway: signature]
  G --> K[group by key + release]
  W --> K
  K --> B[burst test]
  B --> A[alert]
  A --> U[audit line]
  U --> O[output]
  O --> H{human confirms?}
  H -- yes --> P[page team]
  O -- safety flag --> Q[QA/RA view]
```

The audit line comes before the output. If the audit write fails, there is no output (S21).

## Folders

```text
ticket-radar/src/radar/
  ingest/     tickets, release log, owner map
  scrub/      Unicode clean step, then the shared mask
  normalise/  lowercase, greeting lines, sign-offs
  signature/  prompt signature@v2.md, call, cache, stop after 3 faults
  detect/     keyword key, Poisson burst, distinct customers
  group/      key + release window
  alert/      build, view, confirm, audit
  contracts.py  cli.py  wiring.py  testkit.py
```

## Core and boundary

| Part | Modules | Rule |
|---|---|---|
| Core | `contracts`, `scrub`, `normalise`, `detect`, `group`, `alert/build.py`, `alert/view.py` | Takes values and gives values. No file, no clock, no environment, no gateway |
| Boundary | `ingest`, `signature`, `alert/audit.py`, `alert/confirm.py` | Reads or writes a file, or calls the gateway |
| Join | `wiring` | The only module that joins the features. Only `cli` and the eval task import it |

One test, `test_architecture.py`, reads the imports and holds these rules. It needs no new package.

## Signature contract

```json
{"object": "lab_result", "action": "view", "symptom": "missing_or_empty"}
```

Enums (v1):

- object: lab_result, prescription, referral, medication_list, appointment, note, login, other
- action: view, print, save, send, search, login, other
- symptom: missing_or_empty, error_message, slow, wrong_content, crash, question, other

The model returns no free text. `radar.contracts.Signature` still has `component_hint`; slice C1 removes it.

## Alert contract

Code fills every field. No field comes from a model.

```json
{"alert_id": "a-003", "title": "lab_result/view/missing_or_empty after 24.2",
 "signature": "lab_result/view/missing_or_empty", "count": 5, "total": 14, "baseline_per_hour": 0.25,
 "first_seen": "2026-11-30T07:40:00+01:00", "raised_at": "2026-11-30T09:12:00+01:00",
 "customers": 3, "release": "24.2", "team": "Lab",
 "examples": ["T-101", "T-107", "T-112"], "safety_flag": true, "degraded": false,
 "source": "ai", "versions": {"prompt": "signature@v2", "enums": "v1", "model": "<pinned id>"}}
```

- `alert_id`: `a-NNN`, in the order the replay raises the alerts.
- `source`: `ai` when the signature step made the groups; `rules` when the keyword path made them (T-M11).
- `examples`: ticket ids only, at most 3.
- `count`, `customers`, `first_seen` and `examples` cover the 2 h window that raised the alert. `total` covers the group (S7).
- `safety_flag`: the QA/RA view lists the alert at once. That is not a page. Paging a team still needs a confirm (T-M8).
- `radar.contracts.Alert` has no `total` and no `raised_at` yet. Slice C1 adds them, and times with an offset (S23).

## Model step

| Item | Value | Why |
|---|---|---|
| Time limit | 8 s per ticket, in the gateway (`models.yaml` `timeout_s`) | The measured p95 is 0.64 s and the first call takes 1.65 s |
| Warm-up | 1 call before a demo or an eval | The first call is slow |
| Retries | 2 on a bad answer, in the gateway | A time-out has no retry |
| Stop | 3 faults in a row end the model step (S19) | A model that hangs costs 8 s per ticket |
| Off switch | `RADAR_MODEL_OFF=1` | Rollback in one step, and demo step 4 |
| Cache | `out/`, key of S20 | A second demo or eval run makes no call for a known ticket |

## Stack

Shared base in `shared/`: gateway, mask, audit writer and eval runner. Burst test in plain Python (Poisson tail). Embeddings: local `embeddinggemma-2`, hints only. The build adds no package.
