# 8. Evidence

**Bottom line:** signatures separate the same bug from the same module better than embeddings. On 2026-12-22 we also measured the burst settings, the scrubber forms and the rehearsal code. Each of the 3 changed a condition of the build. All data is synthetic.

## Signatures and embeddings (measured 2026-12-02, 9 pairs)

| Method | Same bug pairs | Different bug pairs | Correct |
|---|---|---|---|
| `embeddinggemma-2` cosine | 0.70–0.84 | 0.77–0.87 | Best threshold 5/9 |
| `nemotron-3.5-embed:8b` cosine | 0.26–0.32 | 0.13–0.55 | No better |
| Signature, `gemma4:e4b-mlx` | 3/4 | 4/5 | **7/9**, 1.2 s/ticket |
| Signature, `qwen3.5:4b` | 2/4 | 4/5 | 6/9 |

Misses: "Receptutskrift ger felmeddelande" → referral (should be prescription); "wrong reference range" → missing_or_empty (should be wrong_content).

**Limits:** I wrote the enums knowing the pairs, so 7/9 is optimistic. Needs the 25-case set. `signature@v1` now holds both misses as examples, so a new run on them proves nothing (S24).

## Burst settings (simulation)

**Bottom line:** the rehearsal value alpha 0.01 fails 2 of our targets. Alpha 0.001 meets the false alert target and sits on the precision target. This is a simulation, not a result of the radar.

Setup: 200 seeds, 25 noise themes, 4.2 tickets per hour, 40 customers. Each seed has 24 h before the release, 48 h after it, and 2 incidents of 15 tickets in 3 h. The floor is 0.1 per hour.

| Alpha | False alerts per noise day (target ≤ 1) | Precision (target ≥ 0.8) | Found by ticket 5, right signature for 100% / 87% / 78% of the tickets |
|---|---:|---:|---|
| 0.01 (rehearsal) | 1.68 | 0.37 | 99% / 97% / 88% |
| 0.002 | 0.77 | 0.56 | 99% / 95% / 84% |
| **0.001 (S4)** | 0.27 | 0.79 | 100% / 89% / 73% |
| 0.0005 | 0.22 | 0.82 | 100% / 87% / 71% |

- We take 0.001, not 0.0005. The difference is too small for a choice from a simulation.
- **Baseline hours:** the rehearsal divides by 7 days also when the stream covers 24 h. With alpha 0.001 this gives 1.12 false alerts per noise day, not 0.27.
- **Limit of "by ticket 5":** with alpha 0.001, 5 tickets in 2 h are enough only for a baseline of 0.36 per hour or less. A baseline of 0.5 per hour needs 6 tickets.
- **10 times the volume:** 1.34 false alerts per noise day, and 37% of the incidents by ticket 5. The rule needs new values for that load.
- **Limits of the simulation:** each theme has its own signature, and a wrong signature removes the ticket. Real errors also add tickets to a wrong group.
- The script is not in the repo. Slice D4 of the [delivery plan](5-delivery-plan.md) replaces these numbers with the 20 streams.

## Personnummer forms

**Bottom line:** the shared mask finds 5 of 14 tested forms. The gateway uses the same search, so it does not refuse the other 9. Such a number goes to the model.

| Form | Mask today | After a Unicode clean step |
|---|---|---|
| Hyphen, no separator, plus, 12 digits with hyphen, full-width digits | Found | Found |
| En dash, no-break hyphen, minus sign, soft hyphen, zero-width space | Missed | Found |
| Space, no-break space, hyphen with spaces, 12 digits with space | Missed | Missed: the clean step must also join the 2 parts (S18) |

Word processors and web pages make these forms, so a pasted ticket can hold them.

## Rehearsal code

**Bottom line:** the rehearsal build is a good start, not a finished one. 63 of its 64 tests pass on the shared base of today. The failed test is in the eval task. A probe with fake models found the faults below.

| Input | Result in the rehearsal | Condition now |
|---|---|---|
| Each second model call fails, 1 incident of 4 tickets | No alert. The healthy run gives 1 alert | T-M11, S17 |
| Model down, 40 tickets | 40 calls | T-M11, S19 |
| The gateway refuses 1 ticket | The replay stops with an error | T-M2 |
| The audit file is not writable | The replay stops with a stack trace | T-M10, S21 |
| 1 ticket ID sent 4 times | It counts as 4 tickets | T-M1 |

The eval of the rehearsal used 3 sample cases, and 5 of its 7 thresholds had no data.
