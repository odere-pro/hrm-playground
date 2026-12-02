# 8. Evidence (measured 2026-12-02, synthetic, small samples)

| Test | Result |
|---|---|
| 4 referrals × 4 local models, direct Ollama `/api/chat` with schema | `gemma4:e4b-mlx` 20/20 fields as expected; `qwen3.5:4b`, `qwen3.5:9b`, `gemma4:12b` 1–3 errors each |
| Latency direct | 1.3–2.3 s warm; 7 s first call |
| Via PydanticAI, default | 10–21 s (~750 output tokens of reasoning) |
| Via PydanticAI, `openai_reasoning_effort="none"` | 1.5 s, 89 tokens |
| Fallback dead → good | Same answer |
| Traces default | Referral text inside span attributes |
| Traces `include_content=False` | No text |
| "Please assess." via PydanticAI | `present` (wrong); direct call said `unclear` |
| Invented quotes | 0 in 16 direct calls |

**Limits:** 4 easy texts, one author, temperature 0. A signal, not proof.
