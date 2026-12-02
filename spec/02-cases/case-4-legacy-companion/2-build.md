# What to build

All **[Design]**. Run:

- `companion ask "What happens when a drug order is discontinued?"`
- `companion impact OrderServiceImpl.discontinueOrder`

## Must

| ID | Requirement |
|---|---|
| C4-M1 | Parse the code (for example tree-sitter): symbols, signatures, docs, `file:line`. **One module only.** |
| C4-M2 | Build a call graph with static analysis. |
| C4-M3 | Split by method or class: path, symbol, neighbours. |
| C4-M4 | Search by symbol and keyword. Expand to callers and callees. |
| C4-M5 | AI answers only from found code. Every claim cites `path:line` or symbol. |
| C4-M6 | Verify: path, lines and symbol exist. Flag the rest. |
| C4-M7 | `impact`: direct and transitive callers, affected tests, tables, config keys (plain code) + simple AI summary. |
| C4-M8 | Pin today's behaviour of **one** method with tests. Run them, then mutation testing (for example PIT). Report mutants killed. |
| C4-M9 | Model down → search, graph, impact still work. |
| C4-M10 | Say "not found" for things that do not exist. |
| C4-M11 | One command runs the eval. |

Minimum for tables and config keys in 3 h: say "not analysed" if not done. Reflection, Spring wiring and dynamic calls can be missing from the graph. **Say so in the output.**

A source that exists does not prove the claim. The eval grades correctness too.

## Should

C4-S1 embeddings (hybrid search) · C4-S2 module summary in Markdown with call-path diagrams, all cited · C4-S3 MCP server (tools for the approved assistant)

## Not now

Own chat product, writing production changes, whole repository, employer code.

## Output

```json
{"question": "What happens when a drug order is discontinued?",
 "claims": [{"text": "<claim>", "sources": ["<path>:<lines>"], "verified": true}],
 "not_found": false, "unverified_claims": 0, "degraded": false}
```

## Done when

- One question gives an answer with all sources valid.
- A question about a fake method gives "not found".
- `impact` matches a hand-checked list.

## 180 min

Frame 10 · repo + questions 35 · prototype 45 · run + fix 25 · architecture 20 · Part 5 10 · slides + backup 25 · log 5 · buffer 5

**Cut first:** docs, embeddings, MCP packaging (CLI only). **Stop rule:** if the repo does not build in 15 min, run mutation on one isolated class, and report that.
