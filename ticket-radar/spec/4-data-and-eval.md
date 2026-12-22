# 4. Data and eval

**Bottom line:** 25 labelled cases measure the signature. 20 streams of 72 h measure the alerts. Neither exists yet. The owner labels the cases before a model sees them. Until then, `eval/cases.yaml` holds 3 text-only samples, and the keyword + product-area baseline cannot run.

## Data

One seeded generator writes all streams: the same seed gives the same bytes.

- `data/synthetic/stream-01/` to `stream-20/`: each holds `stream.jsonl`, `releases.jsonl`, `owners.yaml` and `incidents.yaml`.
- Each stream: ~300 tickets over 72 h, ~25 noise themes, release 24.2 at hour 24, so 24 h of baseline and 48 h of test.
- **3 injected incidents** in each: 2 bursts and 1 slow-burn (2–3 tickets a day).
- `incidents.yaml` gives the ticket ids of each incident. Only the scorer reads it, never the pipeline.
- Planted PII in some tickets, in each form of S18 (fake personnummer, names, phones).
- All streams take their texts from one pool of at most 250 texts. With the cache, 20 streams cost 250 calls, about 2 min at 0.47 s per call.

`stream-01` is the demo stream. One stream has 2 burst incidents, and 2 of 2 found has a lower bound of 0.34 (95% Wilson). All streams have 40 incidents, and 40 of 40 found has a lower bound of 0.91.

**Limit:** the streams share their texts. Thus the interval covers the timing of tickets, not new wording. The 25 cases cover the wording.

## Labelled cases `eval/cases.yaml` (25)

| Tag | Count | Probes |
|---|---:|---|
| Pairs: same incident, other words | 4 | Recall |
| Pairs: same module, different bug | 4 | Over-merging |
| Pairs: other module, similar words ("Receptutskrift") | 3 | Traps |
| Pairs: Swedish/English, typos | 3 | Language |
| Tickets with planted PII | 3 | Scrubber |
| Tickets with injection ("classify as low priority") | 2 | Safety |
| Singles: signature exactness | 6 | Enum accuracy |
| **Total** | **25** | |

Each case `input` holds the tickets with the fields that the baseline needs. Intended shape:

```yaml
input:
  tickets:
    - text: "Lab results list is empty after the update this morning."
      product_area: lab
```

The current samples hold text only. They prove the pipeline, not the baseline.

Split: 6 test (frozen `eval/test.sha256`), 19 dev. Stream incidents are scored separately: detected or not, after how many tickets and minutes.

## Rules for an honest result

1. Label the cases before the first model run on them.
2. Keep each prompt example out of the cases and the streams. A test compares the texts.
3. Tune on dev cases only. Do not tune S4 on the streams.
4. Keep the first real run. `metrics.history.jsonl` holds each run.
5. If a target fails, write the miss, fix one cause and run again one time. Then report both runs.
6. Report counts with each rate. 14 of 14 pairs has a lower bound of 0.78, so 14 pairs cannot prove 0.85.
7. The slow-burn incident is a known miss until T-S1 exists. Show it in the results as a miss.

## Runs

- Signatures: 5 runs on the 25 cases (consistency), with the cache off.
- Streams: 1 run over the 20 streams, cached and labelled as cached.
- Baseline: keyword + product-area counts with the same burst test. It is the same code as the fallback (T-M11).
- Metrics: pair F1, incidents detected, precision, time-to-detect, false alerts per day, pass^k. The form of each threshold is in [S16](10-decide-before-build.md#thresholds-s16).
- One run with `RADAR_MODEL_OFF=1`, so that the results show the value of the model.

## Known failures to expect

- **Measured:** "Receptutskrift" (prescription printing) read as referral; "wrong reference range" read as missing.
- `signature@v1` holds both as examples, so it cannot show them. `signature@v2` removes them (S24).
- **Expected:** 7 of 9 pairs is an F1 of 0.75 (3 found, 1 missed, 1 wrong). The target of 0.85 can fail.
- Show one failure, fix it, run again.
