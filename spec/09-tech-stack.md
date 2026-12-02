# Tech stack decision

**[Design]** Chosen 2026-12-02 after a spike on this machine (M1 Pro, Ollama, synthetic text). Versions are pinned because PydanticAI moves fast.

## Decision in one line

**Python 3.12 + uv + pydantic, with PydanticAI for model calls and pydantic-evals for evals. Everything else is small code of our own, copied from `ocr-reader` and `budget-buddy`.** No LangGraph, no agent framework, no hosted service.

## Stack against the 13 aspects

| Aspect | Choice | Pinned | Why |
|---|---|---|---|
| Model switch | PydanticAI providers: `OllamaProvider` now; OpenAI-compatible for the AI Gateway; Anthropic optional | `pydantic-ai-slim[openai]==2.77.0` | One config line per role. Spike: works with `gemma4:e4b-mlx` |
| Model per use case | `models.yaml`: role → model + settings | – | BB pattern (role constants); chosen by eval |
| Fallback | `FallbackModel(primary, backup)` + our rules-only path when all fail | – | Spike: dead endpoint → backup, same answer |
| Structured output, retries | `NativeOutput(Model)`, `retries=2`, then fail closed | – | JSON schema to Ollama; validation error sent back |
| Prompts | `prompts/<name>@vN.md`, version in every audit line | – | LAB `prompt-versioning` convention |
| Guardrails | Our code: mask → fence → schema → quote check → rules decide | – | OCR ADR 0003. The model has **no tools** |
| PII | Own `shared/privacy` (regex + Luhn + date check + name list) | – | Presidio rejected: needs a spaCy model, no Swedish personnummer, slow to set up |
| Observability | OpenTelemetry SDK, `InstrumentationSettings(include_content=False)`, local JSONL exporter; content-free audit log | `opentelemetry-sdk==1.45.3` | Spike: no text in spans. Logfire cloud **not** used (data residency) |
| Evals | `pydantic-evals` (`Dataset`, `Case`, `repeat`) + our metrics (pass^k, Wilson, kappa) | `pydantic-evals==2.77.0` | Same stack as the app; offline; reports per case |
| FHIR | `fhir.resources` R4B models | `fhir.resources==8.4.0` | Validates bundles. R4B ≈ R4 for these resources **[Assumption]** |
| HL7 v2 | `hl7` (Should, radar signal and lab results) | `hl7==0.5.0` | Parses ORU^R01 in 1 line |
| Web (referral only) | FastAPI + one HTML template (escaped) | `fastapi==0.165.0` | Same as OCR and BB |
| Stats (radar) | Plain Python Poisson tail | – | No scipy needed |
| Security | Loopback guard, no proxy, no redirect, refuse cloud model names | – | OCR `security.py`, BB `provider_policy.py` |
| Simple use | `make setup / doctor / demo / test / eval / check` | – | OCR `doctor` |
| Agents (dev) | Claude Code skills, `tester` + `reviewer` agents, Python hooks | – | No agent inside the app |
| Quality gates | ruff, mypy strict, pytest (+cov, xdist, socket), gitleaks, markdownlint-cli2 | latest via `uv.lock` | BB and OCR gates, scaled down |

## Spike results (2026-12-02)

| Check | Result |
|---|---|
| Structured output via PydanticAI + Ollama | Works; schema-valid every time (8 calls) |
| Speed, default settings | **10–21 s**, ~750 output tokens: the model "thinks" |
| Speed with `openai_reasoning_effort="none"` | **1.5 s**, 89 tokens. `extra_body={"think": False}` did **not** help (8.6 s) |
| Fallback (dead endpoint → good model) | Works, same answer |
| Traces with default settings | **Referral text inside span attributes**: a leak |
| Traces with `include_content=False` | No text; model names and token counts kept |
| pydantic-evals `repeat=3` with `run_sync` | Event-loop error on 1 of 3. **Use an async task** (`await agent.run`) |
| Accuracy note | Via PydanticAI, "Please assess." came back `present`; the direct Ollama call earlier said `unclear`. **Evaluate the exact stack you ship** |
| `fhir.resources` R4B Bundle + ServiceRequest | Validates |
| `hl7` ORU^R01 OBX | Parses |
| Install size | ~58 MB for PydanticAI-slim + evals + OTel |

## Rejected

| Option | Why not |
|---|---|
| LangGraph / LangChain (your template) | Graphs and agents not needed; heavy; 3 h |
| LiteLLM | PydanticAI already switches models; one less layer |
| Instructor, Outlines | Structured output only; PydanticAI covers it plus fallback and traces |
| Guardrails AI, NeMo Guardrails | Heavy; our guards are plain code and testable |
| DeepEval, Inspect AI, promptfoo | Good, but a second stack; pydantic-evals shares types with the app |
| Langfuse, Arize Phoenix, Logfire | Servers or cloud; local JSONL is enough for a prototype. Phoenix is Elastic-2.0 |
| Presidio | See PII row |
| HDBSCAN / scikit-learn | Radar groups by signature, not by clusters (embeddings failed the spike) |

## Settings to copy exactly

```python
settings = {"temperature": 0, "openai_reasoning_effort": "none"}  # 1.5 s, not 15 s
Agent.instrument_all(InstrumentationSettings(include_content=False))  # no text in traces
agent = Agent(FallbackModel(primary, backup), output_type=NativeOutput(Result), retries=2)
```
