# What to build

All **[Design]**. Run: `python -m radar replay data/synthetic/stream.jsonl --speed 600x`

`600x` would take about 7 min for 72 h. For the demo use a faster speed or a short part.

## Must

| ID | Requirement |
|---|---|
| C3-M1 | Read tickets `{id, created_at, customer, product_area, text}`, a release log `{version, time, changed_components}`, owner map `{component: team}`. |
| C3-M2 | **First step:** remove Swedish identity numbers and phone numbers (regex) + names and addresses (detector). Use tokens. |
| C3-M3 | Clean: detect language, lowercase, remove signatures and boilerplate. |
| C3-M4 | Embeddings (text as numbers) through the Gateway interface. Local model in prototype. |
| C3-M5 | Add to the nearest active cluster above a threshold, else start a new one. |
| C3-M6 | Burst test: count in a sliding window (for example 2 h) against baseline, Poisson test, **and ≥ 3 distinct customers or wards**. |
| C3-M7 | Per cluster, a small LLM call: one-line title, likely component (text + changed components), 3 examples. |
| C3-M8 | Suggest the team. **Human confirms before paging.** |
| C3-M9 | Alert JSON + Markdown digest: title, count, first seen, customers, release, team, examples, safety flag (keywords: lab, medication, allergy, wrong patient). |
| C3-M10 | Embeddings or LLM down → keyword and product-area counts, same burst test. |
| C3-M11 | One command runs the eval. |

"Ward" is only in the text. Add a `ward` field or count customers only. If one customer has an incident, the 3-customer rule can hide it. Also let a human see smaller clusters.

## Should

C3-S1 nightly re-clustering (HDBSCAN) to merge and split · C3-S2 slow-trend detector · C3-S3 routing accuracy

## Not now

HL7 error signal, auto-created bugs, customer messages, real tickets.

## Output

```json
{"title": "Lab results list empty", "count": 5, "first_seen": "2026-11-30T07:40",
 "baseline_per_hour": 0.5, "release": "24.2", "suggested_team": "Lab",
 "customers": 3, "examples": ["T-101", "T-107", "T-112"],
 "possible_safety_impact": true, "needs_human_confirm": true, "degraded": false}
```

## Done when

- The three brief tickets give two groups.
- A planted incident makes one alert.
- Planted identifiers never reach the model call.

## 180 min

Frame 10 · stream + labels 40 · prototype 40 · run + fix 20 · architecture 20 · Part 5 10 · slides + backup 25 · log 5 · buffer 10

**Cut first:** HL7 signal, nightly re-clustering, routing (keep detection).
