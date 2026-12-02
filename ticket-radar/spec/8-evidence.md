# 8. Evidence (measured 2026-12-02, 9 pairs, synthetic)

| Method | Same bug pairs | Different bug pairs | Correct |
|---|---|---|---|
| `embeddinggemma-2` cosine | 0.70–0.84 | 0.77–0.87 | Best threshold 5/9 |
| `nemotron-3.5-embed:8b` cosine | 0.26–0.32 | 0.13–0.55 | No better |
| Signature, `gemma4:e4b-mlx` | 3/4 | 4/5 | **7/9**, 1.2 s/ticket |
| Signature, `qwen3.5:4b` | 2/4 | 4/5 | 6/9 |

Misses: "Receptutskrift ger felmeddelande" → referral (should be prescription); "wrong reference range" → missing_or_empty (should be wrong_content).

**Limits:** I wrote the enums knowing the pairs, so 7/9 is optimistic. Needs the 25-case set.
