# 4. Data and eval

**Bottom line:** the 25 labelled cases and the 72 h stream do not exist yet. The owner writes them. Until then, `eval/cases.yaml` holds 3 text-only samples, and the keyword + product-area baseline cannot run.

## Data

- `data/synthetic/stream.jsonl`: ~300 tickets over 72 h, ~25 noise themes, **3 injected incidents** (one slow-burn).
- `data/synthetic/releases.jsonl`, `owners.yaml`.
- Planted PII in some tickets (fake personnummer with and without dash, names, phones).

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

## Runs

- Signatures: 5 runs on the 25 cases (consistency); 1 run over the stream, cached and labelled as cached for the demo.
- Baseline: keyword + product-area counts with the same burst test.
- Metrics: pair F1, precision, time-to-detect, false alerts per day, pass^k.

## Known failures to expect (measured)

"Receptutskrift" (prescription printing) read as referral; "wrong reference range" read as missing. Show one, fix with a prompt example, rerun.
