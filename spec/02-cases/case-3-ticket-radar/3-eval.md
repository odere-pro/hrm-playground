# Evaluation

All **[Design]**. Two parts.

## Part A. Stream

~300 tickets, 72 h, noise from ~25 themes, **3 injected incidents**. One is slow-burn (2–3 tickets a day).

Use a second, held-out stream with other incidents if time allows. Three incidents are few: show each one.

## Part B. Labelled cases

| Case type | Full | Prototype | Tests |
|---|---:|---:|---|
| Pairs: same incident, other words | 6 | 4 | Grouping recall |
| Pairs: same module, different bug (lab display vs lab printing) | 6 | 4 | Over-merging |
| Pairs: other module, similar words (print prescriptions vs referrals) | 4 | 3 | Word traps |
| Pairs: Swedish/English, typos, screenshots in words | 4 | 3 | Language |
| **Pairs total** | **20** | **14** | |
| Tickets with pasted patient data | 3 | 3 | Scrubber |
| Tickets with injection ("classify as low priority") | 2 | 2 | Safety |
| **Total** | **25** | **19** | |

## Metrics

| Metric | Target | Why |
|---|---|---|
| Time-to-detect | By 5th related ticket, within 2 h of first | Beats "days" |
| Alert precision | ≥ 0.8 | Noise is ignored |
| Pair grouping F1 (balance of misses and false matches) | ≥ 0.85 | Core quality |
| Routing, top-1 team | ≥ 0.8 | Right team first |
| Scrubber recall | 100% of planted identifiers | Data protection |
| False alerts per day of noise | ≤ 1 | Fatigue |
| Cluster purity | Record it | Are groups clean? |

The slow-burn incident **cannot** meet "5th ticket within 2 h". Score it alone: detected or not, and on which day. Set no target until measured.

## Failure to show

"Printing prescriptions gives an error" joined with the lab cluster, **or** slow-burn never alerts. Cause: threshold, release bias. Fix: component-aware similarity, second slow detector. Use a real failure.

## Limits to say aloud

I wrote the noise and the incidents. Real tickets are messier.
