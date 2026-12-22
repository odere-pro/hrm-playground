# 9. Brief check

**Bottom line (2026-12-22):** the design parts are ready. The core flow, the cases and the results come from the build. A dress rehearsal built 11 of the 12 Musts in a throwaway copy. The [delivery plan](5-delivery-plan.md) ports it and fixes its faults. Nothing from it is in `main` yet.

| Brief asks | Where | Status |
|---|---|---|
| Idea and why, core problem, riskiest assumption | README, slide 1 | Ready |
| Working core flow | T-M1 to T-M12 | Build. Seams, test kit and fixtures are ready |
| 15–30 synthetic cases incl. tricky | [4-data-and-eval](4-data-and-eval.md) (25 cases, 20 streams) | Build. `eval/cases.yaml` holds 3 sample cases; the labels are yours |
| Right, wrong, why; one failure | `eval/RESULTS.md`, demo step 3 | Build (slices D4 and D5). Sample runs write `eval/RESULTS.sample.md` only |
| Components, data flow, FHIR/HL7, AI Gateway | [3-design](3-design.md), [6-product](6-product.md) (HL7 = Should, T-S2) | Ready |
| One ADR ≤ 1 page | [ADR 0001](../docs/adr/0001-signatures-decide-grouping.md), ADR-001 in 6-product | Ready |
| NFRs incl. AI unavailable | [6-product](6-product.md) | Ready. Cost and latency are measured |
| Test, release, monitor non-deterministic output | 4-data-and-eval, 6-product | Ready |
| Guardrails + team | `spec/01-shared/6-…`, `7-…` | Ready. Baselines measured |
| Regulations stated | README, `regulations.yaml`, [reg review](../docs/reg-review.md) | Ready. `make regcheck` has 0 FAIL |
| Synthetic data only | `make pii-scan` | Enforced |
