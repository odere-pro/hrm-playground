# 9. Brief check

**Bottom line (2026-12-06):** the design parts are ready. The core flow, the cases, the results and the work-log hours come from your 3-hour build. A dress rehearsal built all 12 Musts in a throwaway copy ([rehearsal](../../docs/rehearsal.md)). Nothing from it is in `main`.

| Brief asks | Where | Status |
|---|---|---|
| Idea and why, core problem, riskiest assumption | README, slide 1 | Ready |
| Working core flow | R-M1 to R-M12 | Build. Seams, test kit and fixtures are ready; rehearsal: 891 s for all 12 |
| 15–30 synthetic cases incl. tricky | [4-data-and-eval](4-data-and-eval.md) (20 cases) | Build. `eval/cases.yaml` holds 3 sample cases; the labels are yours |
| Right, wrong, why; one failure | `eval/RESULTS.md`, demo step 5 | Build. Sample runs write `eval/RESULTS.sample.md` only |
| Components, data flow, FHIR/HL7, AI Gateway | [3-design](3-design.md), [6-product](6-product.md) | Ready (HL7 = Not now) |
| One ADR ≤ 1 page | [ADR 0001](../docs/adr/0001-rules-decide-model-extracts.md), ADR-001 in 6-product | Ready |
| NFRs incl. AI unavailable | [6-product](6-product.md) | Ready. Cost and latency are measured: p95 8.52 s ([RESULTS](../eval/RESULTS.md)) against the 2 s target in the Latency row of [6-product](6-product.md). This is a miss, reported as a miss |
| Test, release, monitor non-deterministic output | 4-data-and-eval, 6-product | Ready |
| AI work log, where AI was wrong, what not delegated | `docs/work-log.jsonl`, `make worklog` writes `docs/ai-work-log.md` | 13 prep rows; build rows and the reflection come during the build |
| Guardrails + 4 team situations + how we know | `spec/01-shared/6-…`, `7-…` | Ready. Baselines measured |
| Regulations stated | README, `regulations.yaml`, [reg review](../docs/reg-review.md) | Ready. `make regcheck` has 0 FAIL |
| Synthetic data only | `make pii-scan`, rule 1 | Enforced |
| Hours reported | [hours](../../docs/hours.md) | Prep minutes wait on you ([TODO](../../TODO.md) item 2); build hours come during the build |
