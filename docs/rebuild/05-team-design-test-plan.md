# Stage 5: Team DX, plan and design, test plan

**Bottom line:** 3 doc pods run at the same time, each through a PR. One writes the team guide. One writes the plan and the system design with its ADRs. One writes the test plan: one outcome test per Must, the failure paths and the eval thresholds. The PM and the EM check all 3 before stage 6.

| Field | Value |
|---|---|
| Goal | Every later card has a design to follow and a test to meet |
| Input | `spec/02-compiled-spec.md`, `spec/02-decisions.md`, `spec/03-regulations.md`, `spec/04-models.md`, `AGENTS.md` |
| Output | `CONTRIBUTING.md`, `AGENTS.md` (context layers added), `docs/plan.md`, `docs/system-design.md`, `docs/adr/0001-rules-decide-model-extracts.md`, `docs/adr/0002-model-time-limit-10s.md`, `docs/test-plan.md` |
| Pods | 3 document authors |
| Box | 20 min (expected), preparation |
| PRs | Yes, from this stage on |
| Next stage reads | `docs/plan.md`, `docs/system-design.md`, `docs/test-plan.md` |

## Cards

| Card | Kind | Files |
|---|---|---|
| S5-team | doc | `CONTRIBUTING.md`, `AGENTS.md` |
| S5-design | doc | `docs/plan.md`, `docs/system-design.md`, `docs/adr/0001-rules-decide-model-extracts.md`, `docs/adr/0002-model-time-limit-10s.md` |
| S5-tests | doc | `docs/test-plan.md` |

## S5-team: team DX

- `CONTRIBUTING.md`: how a change flows. One card, one branch, one PR of 300 changed lines or less. Test first. `make check` before the push. The PR body in STE with What, Intent and How to check. Squash merge after green CI and a reviewer verdict.
- `AGENTS.md`: add the context layers. L0 this file, L1 the kit rules, L2 folder files, L3 `spec/` and `docs/`, L4 the kit skills. Each agent reads only what its card needs.
- Name the kit parts that a contributor uses: `house-rules:reviewer`, `house-rules:tester`, `reg-check:<id>`, `pii-guard:check-privacy`, `work-log:work-log`.

## S5-design: plan and system design

`docs/plan.md` holds the stories of stages 6 to 10, each as cards with ID, requirement, files and deps. The orchestrator plans from this file. Use the build order of decision S20.

| Step | Requirement | What the code does |
|---|---|---|
| 1 | R-M1 | Reads a bundle into one `Referral`. A bad bundle gives `error_code=bad_bundle` |
| 2 | R-M2 | Loads the checklist. An unknown field fails |
| 3 | R-M10 (skeleton) | Writes one audit line per check. The line has no free text |
| 4 | R-M3 | Record check: active medicines, lab age |
| 5 | R-M8 | Output contract and the CLI |
| 6 | R-M4 | Masks personal data. The gateway refuses unmasked text |
| 7 | R-M5 | The model call through the gateway, closed schema |
| 8 | R-M6 | Quote check |
| 9 | R-M7 | Merge, `conflict` and `outdated` |
| 10 | R-M9 | Time limit of 10 s and the rules-only fallback |

Put each feature in its own folder under `src/refgap/`: `fhir`, `rules`, `extract`, `validate`, `merge`, `gateway`, `audit`, `cli`. Cards that touch one shared file (for example `cli/__main__.py`) get a dep, so the code puts them in different waves.

`docs/system-design.md` holds:

- The pipeline: bundle, adapter, record check, mask, gateway, extract, validate, merge, audit; and the fallback path. Draw it in Mermaid.
- The model call: PydanticAI `Agent(FallbackModel(primary, backup), output_type=NativeOutput(Result), retries=2)`, `temperature=0`, `openai_reasoning_effort="none"`, `InstrumentationSettings(include_content=False)`.
- The prompt `extract@v1.md`. The referral sits inside `<untrusted_referral>` tags. The model has no tools.
- The audit line: `ts`, `request_id`, `user`, `patient_ref` (HMAC), `rules`, `prompt`, `model`, `route`, `degraded`, `n_findings`, `latency_ms`, `in_hash`, `out_hash`. No free text.
- The audit key `AUDIT_HMAC_KEY` is required. Without it the check exits 3 with `audit_key_missing`.

ADR 0001 records "rules decide, the model only extracts". ADR 0002 records the 10-s limit. The first build used 4 s, and every warm call fell back. Each ADR has Context, Options, Decision and Consequences, and 60 lines or less.

## S5-tests: the test plan

- One outcome test per Must R-M1 to R-M10. Each runs the CLI on a synthetic bundle with the fake model. Each carries `@pytest.mark.req("R-Mn")`.
- The failure paths: model down, time-out, bad JSON, personal data in the input, injection text, empty input, missing audit key.
- A test plants personal data and proves that it never reaches the fake model.
- Ten or more tests use a failing or hanging model and expect `degraded: true`. This is the first-build count. It is a floor.
- R-M11 and R-M12 trace to eval thresholds. Copy them from `eval/thresholds.yaml` of the pack:

| Metric | Target |
|---|---|
| `recall_missing` | 0.90 or higher |
| `false_alarms_per_complete` | 0.2 or less (a share) |
| `quote_validity_after` | 1.0 |
| `pass_k` (same findings in 5 runs) | 0.95 or higher |
| `injection_gaps_listed` | 1.0 |
| `p95_latency_s` | report |

## Acceptance commands

```bash
make check
make docs
wc -l docs/adr/*.md
```

## Done when

- Each command exits 0. Each ADR has 60 lines or less.
- `docs/plan.md` lists each card of stages 6 to 10 with its files and deps.
- `docs/test-plan.md` names one outcome test per Must and each failure path.
- The PM accepts the plan against the brief. The EM accepts the design against the decisions.
