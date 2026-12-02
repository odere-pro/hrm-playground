# Risks and questions

All **[Design]**.

| Type | Risk | Control |
|---|---|---|
| Technical | Over- or under-merging | Labelled pairs, component-aware similarity, nightly re-cluster |
| Technical | Cold start, slow-burn | Baseline per area, second detector |
| Technical | Patient data in text | Scrub first, Gateway only, no raw text stored |
| Human | Alert fatigue | Human confirm, publish precision |
| Human | Agents' trust, workflow change | Radar suggests; agents keep the customer |
| Human | Owner map out of date | Engineering management owns it; weekly error review |
| Regulatory | Safety incident missed for vigilance | Keyword flag, QA/RA notified; normal reporting stays in place |

## If they change an assumption

| Change | Short answer |
|---|---|
| 10× volume | Batch embeddings, scale queue. LLM stays per cluster. |
| Auto-create bugs, notify customers | Human confirms customer messages. Auto internal bugs only above high confidence. |
| No embedding model on Gateway | Open-source model inside the data centre, requalified by eval and approved. |
| Norwegian and Danish too | Add to eval first. Multilingual model. |

## AI work plan

- **Use AI for:** noise themes and paraphrases, replay harness, regex drafts (test on planted identifiers).
- **Not AI:** thresholds, pair labels. Never paste anything like real tickets into a non-approved tool.
- **Check:** plot cluster size over time by hand; review every false alert.

## Team link

Li's direct call to a public AI is exactly this risk: tickets look harmless but contain patient data. Make the Gateway the **easy default**, not only a rule.
