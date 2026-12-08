# 1. The case

**Bottom line:** the brief asks for one healthcare idea, a small working prototype, and proof of how well it works. We chose referral-check, because a model reads free text and code can prove each answer.

Source: `spec/00-brief/1-task.md`, `spec/00-brief/5-five-parts.md`.

## The brief

- A lead developer of an innovation team (IN-01) prepares the case at home. The brief sets a limit of about 3 hours.
- The interview lasts about 60 min: 30 min presentation, 30 min discussion.
- The panel wants a sound design, proof of non-deterministic output, written decisions, healthcare awareness and safe team practices.

## The 5 parts of the presentation

| Part | Content | Time |
|---|---|---|
| 1 | Idea and technical framing | about 3 min |
| 2 | Prototype and evaluation, with one shown failure | about 10 min |
| 3 | Target architecture, one ADR (Architecture Decision Record), non-functional requirements | about 7 min |
| 4 | How we built it, with the AI work log | about 4 min |
| 5 | Engineering practices and 4 team situations | about 6 min |

## The problem

A GP (general practitioner, the family doctor) writes a referral to a specialist. The specialist often finds that the letter lacks an item, such as current medication or a clinical question. The patient waits longer.

## Why referral-check

- It lists what a referral misses, with evidence. The GP decides. The tool gives no medical advice (`referral-check/spec/1-users.md`).
- The core step is checkable. Code reads the record and checks each quote. The model only reads language.
- The safe default is clear: when the model is down, the tool gives a rules-only result.

## The other candidate

ticket-radar groups support tickets after a release. It shares the base code. We did not submit it (`AGENTS.md`).
