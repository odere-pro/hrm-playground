# Report: referral-check

**Bottom line:** referral-check lists what a GP (general practitioner) referral misses, with evidence, and the GP decides. The last eval run passes every threshold: 19 of 20 stable cases, 0 of 40 false alarms (`referral-check/eval/RESULTS.md`). The first build took 988 clock min against a plan of 180 min. A rebuild with the kit fits 150 min (expected).

Each section gives its bottom line. The chapter file holds the detail.

## 1. The case

**Bottom line:** the brief asks for one healthcare idea, a small working prototype, and proof of how well it works. We chose referral-check, because a model reads free text and code can prove each answer.

Detail: [01-case.md](01-case.md)

## 2. The solution and its parts

**Bottom line:** referral-check reads a synthetic FHIR bundle and lists missing, unclear and conflicting elements. Code decides each finding. The model only returns a status and a quote per element.

Detail: [02-solution.md](02-solution.md)

## 3. Model choice

**Bottom line:** keep the local model `local/gemma4:e4b-mlx` as the default. It passes every threshold, has a p95 of 2.4 s, costs $0 per call and keeps the data on the machine.

Detail: [03-model-choice.md](03-model-choice.md)

| Use | Choice | Result | p95 | Cost per 1,000 referrals |
|---|---|---|---|---|
| Default | `local/gemma4:e4b-mlx` | Pass, 19 of 20 | 2.4 s | $0.00 |
| `CHAIN=1` | `deepseek-v4-flash`, `gemma-4-26b-a4b-parasail`, local Gemma | Pass, 19 of 20 | 2.5 s | $0.08 |
| `CHAIN=2` | `gemma-4-26b-a4b-parasail`, `mistral-small-3.2-24b`, local Gemma | Pass, 19 of 20 | 1.6 s | $0.12 |

Source: `docs/model-benchmark.csv`. All 21 models are in [model-choice.md](model-choice.md).

## 4. Why it works

**Bottom line:** it works because code decides and the model extracts. Code checks each quote, and a rules-only fallback answers after 10 s. The eval proves this on 20 synthetic cases.

Detail: [04-why-it-works.md](04-why-it-works.md)

## 5. How to use it

**Bottom line:** run three commands: `make setup`, `make check` and `make run BUNDLE=05`. Every step is local and uses synthetic data only.

Detail: [05-how-to-use.md](05-how-to-use.md)

## 6. Who it helps

**Bottom line:** the GP gets a list of gaps before sending. The clinic gets complete referrals. The patient waits less. The dev team and QA/RA get proof for each claim.

Detail: [06-who-it-helps.md](06-who-it-helps.md)

## 7. Regulations

**Bottom line:** 6 regulations apply. `make regcheck` finds no violation. This is not a compliance statement. A person answered the questions that code cannot check.

Detail: [07-regulations.md](07-regulations.md)

## 8. Evidence

**Bottom line:** the gates are green. The last eval run passed every threshold. The first run failed two, and one code fix cleared them. case-13 still fails.

Detail: [08-evidence.md](08-evidence.md)

| Metric | Before fix (07:11Z) | After (13:26Z) | After (13:55Z) |
|---|---|---|---|
| `pass_k` | 0.850 | 0.950 | 0.900 |
| `recall_missing` | 15 of 20 | 20 of 20 | 20 of 20 |

Source: `referral-check/spec/8-evidence.md`.

## 9. Open items

**Bottom line:** 8 items stay open. The owner decides items 1, 2, 5 and 8. Each item names its source.

Detail: [09-open-items.md](09-open-items.md)

Open items: R-M5 and R-M11 `eval failed`; the case-13 label; R-S1 to R-S3; the 10 s limit; the p95 gap; `FUTURE-PLANS.md`.
