# Regulation map per use case

**[Design]** Not legal advice. Dates checked 2026-12-02 from secondary sources (law firms, agencies). **Confirm with QA/RA and the Official Journal before a pilot.** The general list is in [01-shared/4-regulation](01-shared/4-regulation.md).

## First question per use case

| | Referral check | Ticket radar |
|---|---|---|
| Medical purpose? | **No, if** it only lists missing elements against the clinic's documented checklist | **No.** Internal operations tool |
| Becomes medical when | It suggests tests, diagnoses or urgency | Never by itself. But it can detect a fault in a product that **is** a device |
| Patient data in flow | **Yes, by design** (referral text + record) | **By accident** (pasted into tickets) |
| Who is the user | Clinician (GP) | Acme staff (support, developers) |
| Acme's role | Manufacturer + processor for the region | Controller for its own support data; processor for pasted patient data |

## Map

`●` applies directly · `◐` applies, limited or indirect · `○` does not apply now · `!` applies only if scope changes

| Rule | Status / date | Referral | Radar | What it means for the design | Prototype shows |
|---|---|:-:|:-:|---|---|
| GDPR Art 5, 6, 9 (basis, purpose, minimum; health data) | In force | ● | ◐ | Minimiser before the model; one purpose per flow | PII masked before every call; test proves it |
| GDPR Art 22 (automated decisions) | In force | ● | ○ | The GP decides; "send anyway" always works | Never blocks; dismiss button |
| GDPR Art 25, 32 (by design, security) | In force | ● | ● | Local model or Gateway; least data; encrypted transport | Loopback-only guard; no text in logs |
| GDPR Art 28 (processor contract) | In force | ● | ◐ | Gateway and model provider under DPA; data stays in EU | Gateway port; config refuses cloud model names |
| GDPR Art 35 (DPIA) | Before real data | ● | ◐ | DPIA before any pilot with real data | Named as a release gate |
| PDL 2008:355 (care relationship, access log) | In force | ● | ○ | Read as the user, never wider; log every read | Audit line per check (user, patient ref hash) |
| HSLF-FS 2016:40 (log follow-up) | In force | ● | ○ | Audit lines the region can follow up | Audit JSONL with fixed fields |
| OSL (secrecy, public care) | In force | ● | ◐ | Prompts and logs are confidential | `include_content=False` on traces |
| MDR 2017/745, Rule 11 | In force | ! | ◐ | Keep the intended purpose administrative. Radar: feed vigilance (Art 87) if the EHR is a device | Intended purpose in README; safety flag in alerts |
| EU AI Act Art 4 (AI literacy) | Since 2 Feb 2025 | ● | ● | Train users; say what the tool can't do | "AI draft - verify" label; limits page |
| EU AI Act Art 50 (transparency) | From 2 Aug 2026 | ◐ | ○ | Say when content comes from AI | Every AI finding marked `source: ai` |
| EU AI Act high-risk, Annex I (device AI) | **2 Aug 2028** (moved by Digital Omnibus, Reg. 2026/1744) | ! | ○ | Only if it becomes a device: risk mgmt, logging, oversight, accuracy | Eval, logs, human decides: ready if scope grows |
| EU AI Act high-risk, Annex III | **2 Dec 2027** | ○ | ○ | Neither use case is in Annex III | – |
| EHDS Reg. 2025/327 (EHR systems) | In force; most EHR duties **2029** (group 1), **2031** (group 2: lab results, images, discharge) | ◐ | ○ | A feature inside an EHR must not break its logging and interoperability | FHIR in, AuditEvent shape out |
| NIS2 / Cybersäkerhetslagen 2025:1506 | In force since **15 Jan 2026** | ◐ | ● | Supplier risk; incident reporting. Radar is an **early incident signal** | Alert → human → incident process |
| IEC 62304 (device software lifecycle) | Standard | ! | ◐ | LLM = SOUP; version prompts and models. Radar: change control of the EHR | Prompt files `@vN`, model pinned per run |
| ISO 14971 (risk) | Standard | ◐ | ◐ | Hazard → control → test | Hazard table with a test per control |
| IEC 62366-1 (usability) | Standard | ● | ○ | Automation bias is a use error | Evidence shown; "No findings" ≠ "approved" |
| OWASP LLM Top 10 | Practice | ● | ● | Untrusted text; no tools; checked output | Injection cases in eval |

## Hazards per use case (ISO 14971 style)

| Use case | Hazard | Control | Test |
|---|---|---|---|
| Referral | Missed gap → referral returned, care delayed | Recall target; rules for structured data | Eval recall per element |
| Referral | False alarm → GP ignores the tool | False-alarm target; few findings | Eval false alarms per complete referral |
| Referral | Invented evidence | Quote must be in the text | Unit test + eval quote validity before/after |
| Referral | Injection marks referral complete | Rules decide, not the model | Injection cases |
| Radar | Missed safety incident | Safety keyword flag; QA/RA sees safety clusters at once | Eval: safety incidents detected |
| Radar | Patient data leaks to a model or store | Scrubber first; gateway refuses unmasked text | Planted identifiers: 100% masked |
| Radar | Noise → alerts ignored | Precision target; human confirms | Eval: alert precision, false alerts per day |

## Sources

[Gibson Dunn: AI Act Omnibus](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/) · [Pure Global: Annex I 2028](https://www.pureglobal.com/news/eu-ai-act-omnibus-high-risk-dates-2028) · [EUR-Lex: EHDS 2025/327](https://eur-lex.europa.eu/eli/reg/2025/327/oj/eng) · [European Commission: EHDS](https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en) · [Energimyndigheten: Cybersecurity Act in force](https://www.energimyndigheten.se/en/news/2026/new-cybersecurity-act-enters-into-force-in-sweden/) · [CMS: NIS2 in Swedish law](https://cms.law/en/swe/legal-updates/nis2-to-be-implemented-into-swedish-law-by-the-new-cybersecurity-act)
