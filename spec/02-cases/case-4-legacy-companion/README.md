# Case 4. Legacy code companion

## Problem [Brief]

Parts of Acme's record system are **more than 15 years old**. Only **two people** understand the medication module well. New developers need **months** to be productive there. Changes are risky.

**Idea:** an AI companion that helps developers **understand, document and safely change** legacy code.

Use any **public open-source** codebase as stand-in. **Not code from an employer.**

**[Design]** Suggested: OpenMRS core (Java, has drug-order logic). Check its licence first.

## What you build, in one line [Design]

Two commands: `ask` (answer with code sources) and `impact` (what may break).

## Why this idea

Key-person risk, onboarding time and change risk in the most safety-critical module. It also shapes how the team works with AI.

## Core technical problem

**Grounding.** Answers must point to real files, symbols and call paths. Safe change needs impact analysis and tests that pin today's behaviour first.

## Riskiest assumption

Answers are correct and grounded (no invented methods or paths), **and** generated tests detect behaviour changes. Running the code is not enough.

Test: checked questions, automatic source check, impact recall against a call graph, mutation testing.

## Intended purpose

Internal developer tool. **Not a medical device.** But it helps change code that may be part of one. Outputs feed IEC 62304 change control. They are **review inputs, never approvals**.

## Weak point against the brief

Part 3 asks for EHR integration (FHIR / HL7). This case has little. Show the link: medication code behind FHIR resources, FHIR contract tests in the impact list, and the approved assistant / Gateway route.

## Files

[Users](1-users.md) · [Build](2-build.md) · [Eval](3-eval.md) · [Product](4-product.md) · [Risks](5-risks-and-questions.md)
