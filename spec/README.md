# Case study spec: start here

**Task in one line:** build **one** small AI prototype for healthcare. **Prove how well it works**, and present it as Lead Developer.

**Next candidate:** [ticket-radar](../ticket-radar/spec/README.md). The referral check is done and lives in its own repo, `acme-reference-check`. [Why](03-recommendation.md).

## Read in this order (about 15 min)

1. [The task](00-brief/1-task.md) and [rules](00-brief/2-rules.md)
2. [Five parts](00-brief/5-five-parts.md) and [what to deliver](00-brief/6-deliverables.md)
3. [Recommendation](03-recommendation.md) → choose
4. Your case: README → users → build → eval
5. The [delivery plan](../ticket-radar/spec/5-delivery-plan.md), then start
6. [Open questions](04-open-questions.md): use the defaults

## Map

| Folder | What | When |
|---|---|---|
| [00-brief](00-brief/1-task.md) | Official facts | First |
| [01-shared](01-shared/2-users.md) | Same for all cases | While building and for slides |
| 02-cases | One folder per idea, six small files each | After choosing |
| [03-recommendation](03-recommendation.md) | Which one and why | To choose |
| [04-open-questions](04-open-questions.md) | Decisions with defaults | Before start |
| [05-reuse-map](05-reuse-map.md) | What code to take from `~/Git` | Before setup |
| [06-blueprint](06-blueprint.md) | How to build it: conventions from `ocr-reader` and `budget-buddy` | Before setup |
| [07-aspects](07-aspects.md) | 13 key aspects: need, reuse, new work; model per use case | Before setup |
| [10-aspect-case-alignment](10-aspect-case-alignment.md) | How the 13 aspects show up in the picked case | Before building |
| [08-regulation-map](08-regulation-map.md) | Which rules hit which use case, with dates | Before design |
| [09-tech-stack](09-tech-stack.md) | Chosen stack, spike results, rejected options | Before setup |

Brief: [task](00-brief/1-task.md) · [rules](00-brief/2-rules.md) · [company and tech](00-brief/3-company-and-tech.md) · [team](00-brief/4-team.md) · [five parts](00-brief/5-five-parts.md) · [deliverables](00-brief/6-deliverables.md) · [source check](00-brief/7-source-check.md)

Shared: [users](01-shared/2-users.md) · [architecture](01-shared/3-architecture.md) · [regulation](01-shared/4-regulation.md) · [test and release](01-shared/5-test-release-monitor.md) · [guardrails](01-shared/6-guardrails.md) · [team situations](01-shared/7-team-situations.md)

Cases: [1 referral check](02-cases/case-1-referral-check/README.md) · [2 shift handover](02-cases/case-2-shift-handover/README.md) · [3 ticket radar](02-cases/case-3-ticket-radar/README.md) · [4 legacy companion](02-cases/case-4-legacy-companion/README.md)

## Labels

- **[Brief]** official fact from `spec/Case Tech Lead.docx`. Cannot change.
- **[Design]** our choice. Can change.
- **[Assumption]** not confirmed. Say it aloud in the interview.

IDs such as `R-M3` (referral check) and `T-M3` (ticket radar): Must requirement 3. `S` = Should. Old `C1-M3` style IDs map to these in [02-cases](02-cases/README.md).

## Four things never to forget

1. Synthetic or public data only.
2. Eval before polish. Show a real failure.
3. Gateway is the only route for patient data.
4. The user decides. AI down must not stop the work.
