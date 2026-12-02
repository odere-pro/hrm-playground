# 5. The five parts of the presentation

Everything here is **[Brief]**. Times are a guide. Total 30 min. A few slides per part is plenty.

## Part 1. Idea and technical framing (about 3 min)

- Which idea, and why?
- What is the core technical problem?
- What is the riskiest technical assumption, and how does the prototype test it?

## Part 2. Prototype and evaluation (demo, about 10 min)

- A small **working** prototype of the core flow.
- A small evaluation set, for example **15–30 synthetic cases, including tricky ones**.
- Run it and report: what is right, what is wrong, **and why**.
- **Show at least one failure.**

## Part 3. Target architecture (about 7 min)

- Sketch as a real Acme product: components, data flow, integration with the EHR (FHIR / HL7) and the AI Gateway.
- **One ADR** (Architecture Decision Record) for the most important decision: context, options, decision, consequences. **One page at most.**
- Key non-functional requirements. Examples: security and access control, PDL logging, latency, availability, cost per call, **what happens when AI is unavailable**.
- How to test, release and monitor output that is not deterministic.

## Part 4. How you built it (about 4 min)

Use the [AI work log](../01-shared/8-ai-work-log.md).

- Which tools for what?
- Where was AI wrong, and how did you catch it?
- What did you deliberately **not** let AI do?

## Part 5. Engineering practices (about 6 min)

- Guardrails for AI-assisted development, for example code review, PR size, testing, approved tools, ownership of generated code.
- How to handle: Jesper's large PRs, Fatima's concern, Oskar's prototypes reaching customers, Li's Gateway bypass.
- How would you know the practices work?

Answers: [guardrails](../01-shared/6-guardrails.md), [team situations](../01-shared/7-team-situations.md).
