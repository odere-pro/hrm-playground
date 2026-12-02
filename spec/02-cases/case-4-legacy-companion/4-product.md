# Target product

**[Design]**. MCP (a standard way to give tools to an AI assistant) support in the approved assistant is **[Assumption]**.

## Data flow

1. CI indexes main on every merge (symbols, graph, embeddings), inside the company network. Secret scan first.
2. Index and tools are an internal MCP server, used from the approved assistant in the IDE.
3. Model calls: approved assistant or Gateway only.
4. Impact report and tests attach to the PR. A human reviews. For the medication module, **a module expert must approve**.
5. Expert corrections are reviewed notes beside the code, and indexed. No training on code.
6. Audit: who, which module, model version, cited symbols.

EHR link: code stays in the repository. Show which FHIR or HL7 interfaces the changed code serves, and which contract tests to run. No patient data is needed.

## ADR-001. Tools for the approved assistant, not a new chatbot

- **Context:** one approved assistant; developers work there; answers must be verifiable; a new chat widens the policy risk.
- **Options:** (A) own chat app. (B) built-in assistant context only. (C) deterministic code tools (search, graph, impact, tests, mutation) through MCP.
- **Decision:** C.
- **Consequences:** + inside approved tools. + verifiable facts to cite. + reusable. − Needs MCP support, else CLI. − Index must stay fresh.

## NFRs

| Area | Requirement |
|---|---|
| Confidentiality | Approved tools only; internal index; repository permissions |
| Secrets | Scan before indexing; no credentials in index |
| Freshness | < 15 min after merge to main |
| Latency | Search and impact < 2 s; answers p95 < 20 s |
| Traceability (IEC 62304) | Reports and tests linked to PR and change request |
| Availability | Model down = search, graph, impact still work |
| Cost | Per question, tracked per team |

## Test and release

- CI: questions + mutation on each prompt, retriever, model change. Valid sources stay 100%.
- Pilot: two new developers + one expert reviewer, two weeks → wider.
- Monitor: thumbs-down, corrections, source failures, time to first merged PR, defects the impact report missed.
