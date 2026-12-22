# Regulation map for ticket radar

**[Design]** Not legal advice. Dates checked 2026-12-02 from secondary sources (law firms, agencies). **Confirm with QA/RA and the Official Journal before a pilot.** The general list is in [01-shared/4-regulation](01-shared/4-regulation.md).

## First question

|  | Ticket radar |
| --- | --- |
| Medical purpose? | **No.** Internal operations tool |
| Becomes medical when | Never by itself. But it can detect a fault in a product that **is** a device |
| Patient data in flow | **By accident** (pasted into tickets) |
| Who is the user | Acme staff (support, developers) |
| Acme's role | Controller for its own support data; processor for pasted patient data |

## Map

`●` applies directly · `◐` applies, limited or indirect · `○` does not apply now · `!` applies only if scope changes

| Rule | Status / date | Radar | What it means for the design | Prototype shows |
| --- | --- | :-: | --- | --- |
| GDPR Art 5, 6, 9 (basis, purpose, minimum; health data) | In force | ◐ | Minimiser before the model; one purpose per flow | PII masked before every call; test proves it |
| GDPR Art 25, 32 (by design, security) | In force | ● | Local model or Gateway; least data; encrypted transport | Loopback-only guard; no text in logs |
| GDPR Art 28 (processor contract) | In force | ◐ | Gateway and model provider under DPA; data stays in EU | Gateway port; config refuses cloud model names |
| GDPR Art 35 (DPIA) | Before real data | ◐ | DPIA before any pilot with real data | Named as a release gate |
| OSL (secrecy, public care) | In force | ◐ | Prompts and logs are confidential | `include_content=False` on traces |
| MDR 2017/745, Rule 11 | In force | ◐ | Keep the intended purpose administrative. Radar: feed vigilance (Art 87) if the EHR is a device | Intended purpose in README; safety flag in alerts |
| EU AI Act Art 4 (AI literacy) | Since 2 Feb 2025 | ● | Train users; say what the tool can't do | "AI draft - verify" label; limits page |
| NIS2 / Cybersäkerhetslagen 2025:1506 | In force since **15 Jan 2026** | ● | Supplier risk; incident reporting. Radar is an **early incident signal** | Alert → human → incident process |
| IEC 62304 (device software lifecycle) | Standard | ◐ | LLM = SOUP; version prompts and models. Radar: change control of the EHR | Prompt files `@vN`, model pinned per run |
| ISO 14971 (risk) | Standard | ◐ | Hazard → control → test | Hazard table with a test per control |
| OWASP LLM Top 10 | Practice | ● | Untrusted text; no tools; checked output | Injection cases in eval |

## Hazards of the ticket radar (ISO 14971 style)

| Hazard | Control | Test |
|---|---|---|
| Missed safety incident | Safety keyword flag; QA/RA sees safety clusters at once | Eval: safety incidents detected |
| Patient data leaks to a model or store | Scrubber first; gateway refuses unmasked text | Planted identifiers: 100% masked |
| Noise → alerts ignored | Precision target; human confirms | Eval: alert precision, false alerts per day |

## Sources

[Gibson Dunn: AI Act Omnibus](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/) · [Pure Global: Annex I 2028](https://www.pureglobal.com/news/eu-ai-act-omnibus-high-risk-dates-2028) · [EUR-Lex: EHDS 2025/327](https://eur-lex.europa.eu/eli/reg/2025/327/oj/eng) · [European Commission: EHDS](https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en) · [Energimyndigheten: Cybersecurity Act in force](https://www.energimyndigheten.se/en/news/2026/new-cybersecurity-act-enters-into-force-in-sweden/) · [CMS: NIS2 in Swedish law](https://cms.law/en/swe/legal-updates/nis2-to-be-implemented-into-swedish-law-by-the-new-cybersecurity-act)
