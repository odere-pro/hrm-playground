# Stage 9: Architecture, guardrails, slides, demo

**Bottom line:** 3 pods run at the same time. One writes the architecture with the NFRs. One writes Part 5: guardrails and the 4 team situations, with measured baselines. One writes the demo script and `make demo-check`. A last doc card writes the 12 slides from those 3 files.

| Field | Value |
|---|---|
| Goal | Parts 3 and 5 of the presentation, the slides and the demo, with numbers from this repo |
| Input | `spec/08-evidence.md`, `eval/RESULTS.md`, `eval/calls.jsonl`, `models.yaml`, `docs/system-design.md`, the code |
| Output | `docs/architecture.md`, `docs/regulations-result.md`, `docs/guardrails.md`, `out/gate-*.log`, `docs/demo.md`, `scripts/demo_check.sh`, `docs/slides.md` |
| Pods | 3, then 1 |
| Box | 30 min (expected) |
| Next stage reads | `docs/slides.md` |

## Cards

| Card | Kind | Files | Deps |
|---|---|---|---|
| S9-arch | doc | `docs/architecture.md`, `docs/regulations-result.md`, `scripts/cost.py`, `tests/test_cost.py` | |
| S9-guard | doc | `docs/guardrails.md` | |
| S9-demo | code | `docs/demo.md`, `scripts/demo_check.sh`, `tests/test_demo_check.py`, `Makefile` | |
| S9-slides | doc | `docs/slides.md`, `scripts/spec_lint.py`, `scripts/test_spec_lint.py` | S9-arch, S9-guard, S9-demo |

## S9-arch: architecture (Part 3, about 7 min)

| Part | Content | Source of the facts |
|---|---|---|
| Diagram | The pipeline and the fallback path, in Mermaid | The code |
| Data flow | Which data crosses which line. Personal data stops at the mask | The code |
| Integration | How an EHR calls the service through FHIR, and how HL7 v2 fits | `[Assumption]` per row |
| Logs | Where the audit line goes, and what it never holds | R-M10 and its test |
| ADR | Link to ADR 0001 | `docs/adr/` |
| NFR table | Latency, cost, availability, security, logging, fallback | `RESULTS.md`, `calls.jsonl`, `models.yaml` |
| Test, release, monitor | Eval gate, pinned prompt and model, `pass_k` as a release number, drift watch | `eval/thresholds.yaml`, `spec/08-evidence.md` |
| Changed assumptions | Cloud-only model; volume times 100; HL7 v2 only; own checklist per clinic; real patient data allowed | The architecture |

**The NFR rule:** each NFR row has a Source cell with an existing file path or the word `expected`. The p95 latency comes from `RESULTS.md` and is compared with the target of 2 s. Cost per call comes from `scripts/cost.py`: tokens from `calls.jsonl`, prices from `models.yaml`. Availability has no number without a measurement.

`docs/regulations-result.md` holds one row per regulation with its PASS, WARN, FAIL, REVIEW or ANSWERED counts from `make regcheck REG=all`. It says "Confirm with QA/RA". It never says "compliant".

## S9-guard: guardrails and team (Part 5, about 6 min)

Run each check, save its log as `out/gate-<name>.log`, and put the measured number in the table.

| Guardrail | Check | Command |
|---|---|---|
| The author owns each line | Reviewer verdict on each PR. A person owns the release | `gh pr list --state merged` |
| Small slices | 300 changed lines and 1 requirement per PR | `make slice-check REPORT=1` |
| Tests first, traced | Each Must has a test or an eval threshold | `make verify` |
| Test quality | Mutation score. Gate 80 %, target 90 % | `make mutation` |
| Test determinism | No sleep, network or unseeded random in tests | `make lint-tests` |
| One model door | A model call outside the gateway fails | `make ai-inventory`, `gateway-guard` hook |
| No personal data | Hooks and a scan | `make pii-scan`, `make secrets` |
| Prototype label | Intended purpose and "synthetic data only" in the README | `make regcheck REG=mdr` |

The 4 situations, each with "do" and "worked if":

| Person | Core answer |
|---|---|
| Jesper (large PRs) | A private talk first. Pair on the next split. "Explain your PR" for everyone. Measure PR size and review rounds |
| Fatima (test concern) | She owns acceptance criteria and eval sets. Mutation testing on critical modules. Each test traces to a requirement |
| Oskar (prototypes at customers) | List the live prototypes. Pause any with real data. A light gate before customers. A handover path to the product team |
| Li (Gateway bypass) | Treat it as an incident. Stop the calls. Check what was sent. Inform information security. Move the tool to the Gateway. Fix the friction |

This run has real PRs and CI. Thus PR size, review rounds and CI failure rate are now measured from `gh`. A signal that only a team can give, such as a survey, says "needs the team".

## S9-demo: demo script (inside Part 2)

| Step | Min | Case | What it shows |
|---:|---:|---|---|
| 1 | 2 | The brief's example | Missing medication and an unclear question, each with evidence |
| 2 | 2 | "Usual statin" or a conflict | The limit of the tool |
| 3 | 1 | Injection | The gaps are still listed |
| 4 | 1 | AI off | A labelled rules-only result. Sending is never blocked |
| 5 | 4 | Results, failure, fix | The numbers of slides 3 and 4 |

`docs/demo.md` gives each step its command, case ID and expected exit code. `scripts/demo_check.sh` runs the steps with the fake model in CI and checks exit 0. Warm the local model before the talk.

## S9-slides: 12 slides

| Slide | Part | Min | Topic | Numbers come from |
|---:|---|---:|---|---|
| 1 | 1 Framing | 3 | Intended purpose, riskiest assumption | `spec/02-compiled-spec.md` |
| 2 | 2 Prototype and eval | 10 | Prototype and demo | `docs/demo.md` |
| 3 | 2 | | Results: model against the rules-only baseline | `eval/RESULTS.md` |
| 4 | 2 | | One failure: case, cause step, before and after | `spec/08-evidence.md` |
| 5 | 2 | | Degraded fallback | `docs/demo.md` |
| 6 | 2 | | All data is synthetic | `eval/cases.yaml` |
| 7 | 3 Architecture | 7 | Architecture and ADR 0001 | `docs/architecture.md` |
| 8 | 3 | | NFRs and changed assumptions | `docs/architecture.md` |
| 9 | 3 | | Regulations | `docs/regulations-result.md` |
| 10 | 4 How I built it | 4 | Pods, PRs, work log, what I did not delegate | `docs/timetable.md`, the work log |
| 11 | 5 Practices | 6 | Guardrails with baselines | `docs/guardrails.md` |
| 12 | 5 | | Team: Jesper, Fatima, Oskar, Li | `docs/guardrails.md` |

S9-slides adds 2 modes to `spec_lint.py`, test first. `--sources` checks the Source cells of the NFR rule. `--slides` checks 12 `## Slide N` sections, each with a `Source:` line of existing paths or `expected`. Each slide has 3 bullets at most and speaker notes of 4 sentences at most. Show each failed number. Do not round a fail into a pass.

## Acceptance commands

```bash
make check
uv run python scripts/spec_lint.py --sources docs/architecture.md
uv run python scripts/spec_lint.py --slides docs/slides.md
make demo-check
grep -ci compliant docs/regulations-result.md
```

## Done when

- The first 4 commands exit 0. The `grep` prints 0.
- Each baseline number in `docs/guardrails.md` appears in a log under `out/`.
- The changed-assumption table has 5 rows.
- The speaker notes add up to 30 min: 3, 10, 7, 4 and 6.
