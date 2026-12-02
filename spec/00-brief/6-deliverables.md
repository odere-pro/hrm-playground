# 6. What to deliver

**[Brief]** Email to `karin.bogren@partner.cgm.com` by **12:00 on the day of the interview**, if you can. Otherwise bring it.

- [ ] Presentation (PowerPoint, PDF or link), **including the architecture sketch and the ADR**
- [ ] AI work log (their template or your own format)
- [ ] Access to prototype and evaluation: repository or zip, **including the evaluation set and the results**
- [ ] Roughly how many hours you spent

On the day:

- [ ] Own laptop with the prototype **ready to demo**
- [ ] Backup: screenshots or a short recording

## Suggested repository [Design]

```text
README.md            how to run, one command for the eval
data/synthetic/      made-up records (FHIR JSON, HL7 v2, text)
eval/cases.jsonl     input, expected result, tags (normal | edge | adversarial)
eval/run_eval.py     runs N repeats per case
eval/results.md      metrics, failure table, one deep-dive
src/                 adapter, minimiser, rules, gateway client, validator, audit
docs/ADR-001.md
docs/architecture.md
docs/ai-work-log.md
```

Before sending a zip: check there are no API keys and no real data in it.
