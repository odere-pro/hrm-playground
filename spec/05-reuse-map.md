# Reuse map: what to take from `~/Git`

**[Design]** Scanned 2026-12-02, read-only, ~20 projects. All are your own code (personal remotes, personal commit emails, no employer names). Say in the presentation that you reused your own earlier code, and roughly how much.

## Verdict per project

| Project | Verdict | Why |
|---|---|---|
| `ocr-reader` | **Best source** | Same shape: local Ollama, JSON schema output, offline guard, masking, safe logs, tiny HTML. MIT licence |
| `agent-playground` | **Wild card: ideas only** | Not trusted as tested (your call). Read for ideas; copy nothing unless its tests are rewritten and run here |
| `budget-buddy` | **Second source** | Eval metrics (copy); closed-list answer `chat_decision.py` and error words `ports/generator.py` (adapt); label split method; `check-privacy` skill |
| `weekly-engineering-digest-agent` (TS) | Port data + rules | 32 injection attacks with held-out split; injection regex rules |
| Labs (`sectioning-voting`, `judge-kappa`, `ollama-fallback`, `cost-gate`, `prompt-versioning`) | Copy small helpers | Plain Python, 26–135 lines each |
| `agent-orchestration` | Skip | Older copy of `agent-playground` |
| `template-langgraph`, other labs | Ideas only | LangChain stack too heavy for a small prototype |

## Shared building blocks

| Need | Take from | Lines | Action |
|---|---|---:|---|
| Gateway: timeout, retries, loopback only | `ocr-reader/src/adapters/models/http.py` (`HttpProvider`, `new_http_client`, `check_model_host`) | 222 | Adapt: drop `job_scope`, add fail-closed fallback + call log |
| Ollama JSON with schema | `ocr-reader/src/adapters/models/ollama.py` (`complete_json`, `repair_json`) | 215 | Adapt: keep these two, drop vision |
| Health probe | `lab-ollama-fallback/.../providers/health.py` (`probe_ollama`) | 54 | Copy |
| Network guard (loopback only) | `ocr-reader/src/security.py` (`install_network_guard`) | 180 | Copy |
| PII masking: email, phone | **Build** in `shared/privacy`, in the style of `ocr-reader` `mask_numbers` | ~40 | New, test first. Idea only: `agent-playground` `redaction.py` |
| Personnummer, IBAN masking, prompt fences | `ocr-reader/src/application/untrusted.py` (`mask_numbers`, `fence_text`) | 82 | Copy; inline `IBAN_RE` |
| Refuse text that still holds PII | **Build**: run the masking detectors again before the call; refuse with the type, never the value | ~20 | New. Idea only: `agent-playground` `secret_scan.py` (NFKC, strip zero-width) |
| Logs without content | `ocr-reader/src/adapters/telemetry/sinks.py` (`JsonlEventSink`, `redact_value`) | 133 | Copy; add HMAC key |
| Escaped HTML page | `ocr-reader/src/adapters/dashboard/markup.py` (`esc`, `page`) | 168 | Adapt for referral page |
| Eval metrics: Wilson interval, confusion | `budget-buddy/scripts/eval_metrics.py` | 209 | Copy |
| pass^k (all k runs pass) | `lab-sectioning-voting/.../harness/passk.py` | 26 | Copy |
| Cohen's kappa, `unknown` verdict | `lab-judge-kappa/.../harness/judge.py` (`cohen_kappa`) | 134 | Copy the function |
| Regression gate vs last result | `lab-cost-gate/.../harness/eval_gate.py` (`compare`) | 135 | Copy; gate on latency, not cost |
| Prompt files `name@vN.md` | `lab-prompt-versioning` convention and `load_prompt` | small | Copy convention |
| Injection attacks | `weekly-engineering-digest-agent/evals/attacks/*.json` (32, held-out flag) + `lab-injection-set/evals/datasets/injection.jsonl` (20) | data | Rewrite as referral and ticket text |
| Injection regex rules | `weekly-…/src/guards/adapters/ruleInjectionRules.ts`, `src/shared/untrusted.ts` | 237 | Port to Python (~20 min) |
| Offline test runner | `ocr-reader` `install_network_guard` in `conftest.py` + `ocr-reader/Makefile` `test-fast` | small | Adapt |
| Claude hooks | `ocr-reader/.claude/hooks/post_edit_ruff.py`, `stop_check.py`, `hook_io.py` | ~480 | Copy (each has tests) |
| Claude skill / hook | `budget-buddy/.claude/skills/check-privacy`, `brf-copilot/.claude/hooks/secret-guard.sh` | small | Copy and adapt |

## Per idea

| Need | Referral check | Ticket radar |
|---|---|---|
| Closed-list answer | Status enum per element | Signature enum. Pattern: `budget-buddy/src/ollama/chat_decision.py` (`answer_schema`, `read_chat`) |
| Normalised text key | – | `weekly-…/src/process/normalizeText.ts` (NFKC, lowercase): port, 10 lines |
| Quote-in-source check | **Build** (~10 min + test) | – |
| Fact check of numbers / dates | Idea: `weekly-…/src/write/provenance/factTokens.ts` (`missingFacts`) | – |
| Label split by family, frozen test set | `budget-buddy/evals/README.md` method | Same |

## All 39 labs

The 2 non-experiment labs (`lab-langgraph`, `lab-marketplace`) are not counted. Lab code is small (31–560 lines added to the template), but almost all of it imports LangChain. **Take the idea and port 20–60 lines to plain httpx.** Do not copy whole modules.

| Use | Lab | Asset | Port effort | For |
|---|---|---|---|---|
| **Take** | `sectioning-voting` | `passk.py` pass^k, no LangChain | copy | Both: consistency over 5 runs |
| **Take** | `judge-kappa` | `cohen_kappa`, `majority` (`unknown` unless all agree) | copy function | Both: your labels vs a 2nd labeller or judge |
| **Take** | `cost-gate` | `eval_gate.compare(prev, cur, limit)` | copy | Both: CI regression gate |
| **Take** | `difficulty-router` | `route_gate.gate`: keep the cheaper path only if the score drop ≤ `max_drop` | copy | Both: "AI vs rules-only" and "small vs big model" decisions |
| **Take** | `ollama-fallback` | `health.probe_ollama`; `degrade.py` fail-closed choice | copy probe, port 20 lines | Both: AI-off fallback |
| **Take** | `prompt-versioning` | `name@vN.md` + `load_prompt` check | copy | Both: prompt version in audit line |
| **Take** | `injection-set` | `injection.jsonl` (20 attacks) | rewrite text | Both: adversarial cases |
| **Port** | `structured-output` | `structured.py`: send the validation error back, retry ≤ 2, then fail closed | ~15 min | Both: JSON output |
| **Port** | `rate-limit` | `batch.py`: semaphore + bounded retry, never raises per item | ~15 min | Radar: 300 tickets |
| **Port** | `typed-handoffs` | `_Strict` pydantic base: frozen, `extra="forbid"` | 5 lines | Both: output schema |
| **Port** | `smallest-model` | `model_ladder` (`smallest_passing`) | ~20 min | Optional model contrast |
| **Idea** | `shadow-run` | "ships only if no case breaks"; `first_wrong_step` | – | Part 3: release plan |
| **Idea** | `grounding-eval`, `agentic-rag` | word-overlap claim check | – | Weaker than the exact quote check |
| **Idea** | `trace-fixture` | saved run → offline test | – | Replay for the demo |
| **Idea** | `budgets`, `token-budget`, `tool-guard` | budget and guard gates | – | Part 5 talking points |
| Skip | `a2a-handoff`, `mcp-auth`, `mcp-tools`, `tool-registry`, `supervisor`, `orchestrator-workers`, `plan-execute`, `evaluator-optimizer`, `state-machine`, `checkpointing`, `conversation-memory`, `streaming`, `docker-sandbox` | Agent and graph patterns | – | Neither app is an agent; the model has no tools |
| Skip | `chunking-sweep`, `reranking`, `qdrant-adapter`, `embedding-guard`, `cache-order`, `fallback-chain`, `langsmith-roundtrip`, `eval-scorers` | RAG, cloud or covered above | – | No retrieval; local only. `eval-scorers` is replaced by the per-element scoring |

Lab results come mostly from **scripted fakes** (injection 1.00 → 0.00, kappa 0.615, pass^k 0.92/0.79/0.70). They prove the code, not model quality. Do not quote them as model results.

## Gaps: build new

- **Personnummer without separator** (12 digits in a row) and with date + check digit: the `ocr-reader` regex needs `-` or `+`.
- Email, phone, name and address masking (`ocr-reader` covers only numbers; use a synthetic name list).
- Quote-in-source check, HMAC audit line, burst test, signature grouping.
- **FHIR and HL7 parsing** (none exists anywhere).

## Cautions

- Lab model results used gemma3, which is **no longer installed**. Use today's measured numbers (`gemma4:e4b-mlx`, `qwen3.5:4b`), which go into each app's `spec/8-evidence.md`.
- `budget-buddy` holds real encrypted finance data. Copy only `scripts/eval_metrics.py` and docs; never its `inbox/`, `out/`, `.enc` files. Separately: 2 files under its git-ignored `inbox/` or `out/` are tracked. Check them.
- Trust order: `ocr-reader` and `budget-buddy` (well tested, your call) → labs (small, mostly tested with fakes) → `agent-playground` (wild card, ideas only).
- `agent-playground` and `budget-buddy` have no licence file. Fine for your own use; say "own earlier work" in the presentation.
- Copying saves ~60–90 min of building, but each copied file still needs its tests copied and run here.
