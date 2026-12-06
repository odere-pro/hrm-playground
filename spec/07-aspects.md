# Key aspects: what the case needs and what to reuse

**[Design]** The 13 aspects you named. Each row gives the need, the best source in `~/Git` and the new work. Sources, by trust:

- **OCR** = `ocr-reader` and **BB** = `budget-buddy`: trusted.
- **LAB** = labs: small, tested with fakes.
- **VAULT** = `sdlc-vault` notes. **PG** = `agent-playground`: ideas only.

Code details: [05-reuse-map](05-reuse-map.md). Conventions: [06-blueprint](06-blueprint.md).

## Matrix

| # | Aspect | Case needs | Reuse (source: what) | New work |
|---|---|---|---|---|
| 1 | **Security** | Model local or Gateway only; untrusted text; no secrets | OCR ADR 0004 "local only" + `security.py` network guard + `http.py` (no proxy, no redirect); BB `provider_policy.py` (`loopback_only`, `refuse_cloud`); VAULT `security/Threat model`, `Prompt injection` | Map "loopback" to "AI Gateway" in the ADR text |
| 2 | **Compliance** | GDPR, PDL, MDR, AI Act, logging, intended purpose | Our `spec/01-shared/4-regulation.md`; BB ADR 0024 (log = events, not data); `brf-copilot` `SECURITY.md`, EU-region ADR (GDPR wording) | Intended purpose, DPIA notes, AuditEvent shape: **new** (no health project exists) |
| 3 | **PII detect + mask** | Personnummer, names, phone, email, address; refuse unmasked | OCR `untrusted.py` (`mask_numbers`, personnummer with separator), `provenance.py` (walk JSON); BB ADR 0009 (numbers → keyed aliases), `guard_answer` (mask shown text) | Personnummer **without** separator + check digit; names, address, phone, email; gateway refusal |
| 4 | **Frictionless** | One command to set up, check, demo | OCR `make setup` / `doctor` (model reachable, model present) / `test-fast`; BB `make help` with `##` comments | `make demo APP=` and a warm-up call |
| 5 | **Great UX** | Explain why; human decides; never block | BB ADR 0027 (run ends in a **draft** a person approves), ADR 0036 (headless core: controller per screen, views only markup); OCR `dashboard/markup.py` (escaped HTML) | One referral page; CLI alert view for radar |
| 6 | **Simple use** | Few concepts, clear errors | BB `ports/generator.py` error words (`down`, `budget`, `bad_response`); OCR stable `error_code`, "no crash on bad input" | Error code list per app |
| 7 | **Evals** | 15–30 cases, repeats, held-out, baseline | BB case YAML + family split + frozen test digest + `RESULTS.md` + `eval_metrics.py` (Wilson, confusion); LAB `passk.py`, `cohen_kappa`, `eval_gate.compare`, `route_gate.gate`; VAULT `evals/*` | Case files and labels (yours), per-element and per-pair scoring |
| 8 | **Observability** | What ran, how long, which model and prompt; no content | OCR `telemetry/sinks.py` (JSONL, `redact_value`), `private.py` (`without_content`), `queries.percentile`; BB `activity/applog.py` (fixed fields: event, result, codes, counts, duration, model) | HMAC patient ref; a 10-line `make stats` (p50/p95, degraded rate) |
| 9 | **Fallbacks** | AI down = rules-only, labelled | LAB `ollama-fallback` `probe_ollama`; BB "failed health check reads as off", time budget per call; OCR `ProviderError`/`ProviderTimeout`, retries on 502–504 | The rules-only path per app |
| 10 | **Easy model switch** | Change model by config, not code | OCR `adapters/models/` (`ollama.py` + `openai_compat.py` behind one `HttpProvider`, `make_client`); BB `ENV_MODEL`, `MODEL_PATTERN` | `GatewayClient` port with Ollama and OpenAI-compatible adapters (the AI Gateway is likely OpenAI-compatible) |
| 11 | **Model per use case** | Small fast model for extraction; other for labels or judge | BB **roles**: `REVIEW_MODEL`, `DEFAULT_DECIDE_MODEL`, `DEFAULT_SCORE_MODEL`, `LIGHT_MODEL`, `NUM_PREDICT` per role; ADR 0026 one model loaded at a time; LAB `smallest-model` ladder, `difficulty-router` gate | `models.yaml`: role → model, chosen by our eval |
| 12 | **Orchestrate + manage agents** | Prototype: none in the app. Build: Claude Code agents and skills | App side: BB `agent/` (one skill, one action per turn, `limits.py`, `stops.py`, drafts); dev side: OCR and BB `.claude/` skills, OCR `architecture-reviewer`; VAULT `patterns/*` | Nothing for the app (**no agent: the model has no tools**). Dev: `tester`, `reviewer` agents |
| 13 | **Prompts + guardrails** | Versioned prompts; fenced untrusted text; schema; checked output | LAB `prompt-versioning` (`name@vN.md`); OCR `prompts.py` `hash_templates`, `fence_text`, "JSON schema + mask + fence + verify by code"; LAB `structured-output` (retry ≤ 2, fail closed); `weekly-…` injection rules; VAULT `patterns/Guardrails` | Prompts per app; the quote check (referral) |

## Status of the new work (2026-12-06)

The matrix above is the plan from step 1. This table says what the shared base holds now. App logic stays for the 3-hour build.

| # | Aspect | Done in the shared base | Open |
|---|---|---|---|
| 1 | Security | Gateway with an allowlist; 0 endpoints off it (regcheck) | – |
| 2 | Compliance | `regulations.yaml` per app; `make regcheck`; `AuditEvent` | DPIA and QA/RA sign-off are paper |
| 3 | PII | Personnummer with and without separator plus check digit, names list, phones, email; the gateway refuses unmasked text; mutation score 94% | – |
| 4 | Frictionless | `make setup`, `make doctor`, `make check` | `make demo` and the warm-up call |
| 7 | Evals | Runner, pass^k, kappa, rules-only baseline, sample results file | Cases and labels (yours) |
| 8 | Observability | `make cost`: tokens, cost, p50 and p95 per call | – |
| 10, 11 | Model switch, model per use case | `models.yaml` roles, routes and sourced prices | Eval per model on your cases |
| 12 | Agents (dev side) | `tester` and `reviewer` agents; the 4 plugins, public as `regkit-claude-marketplace` | Behaviour evals ([TODO](../TODO.md) item 4) |

## Model per use case (measured 2026-12-02, small samples)

| Role | Referral check | Ticket radar | Pick |
|---|---|---|---|
| Extract / label | Status per element + quote | Signature from closed lists | `gemma4:e4b-mlx` (20/20 fields; 7/9 pairs; 1.2–2.3 s) |
| Contrast (weaker, faster) | Show the gap | Show the gap | `qwen3.5:4b` |
| Larger check (optional) | Second opinion | Second opinion | `qwen3.5:9b` or `gemma4:12b` |
| Embeddings | – | Suggest merges only | `embeddinggemma-2` (cannot decide alone: 5/9) |
| Judge | Not needed: code grades | Not needed: code grades | – |

Rule from BB and LAB: **move a task to a smaller model only when its eval clears the same bar** (`route_gate`).

## Orchestration: the honest position

- **In the app:** no agent. One bounded model call per item, code around it. This *is* the guardrail (VAULT `Prompt injection`: "the wall is what the agent cannot do").
- **If asked "make it an agent":** BB `agent/` is the pattern. One skill, read-only tools, one action per turn, limits, one stop reason, output is a draft a person approves.
- **In development:** Claude Code is the orchestrator. Skills for steps, `tester` and `reviewer` agents, hooks as gates (see setup).
