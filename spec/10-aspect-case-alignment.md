# Aspect × case alignment

**[Design]** How each of the 13 aspects ([07-aspects](07-aspects.md)) shows up in the two picked cases. IDs point to each app's `spec/2-requirements.md`. "Proof" is how the prototype shows it in 3 h. "Gap" is what stays a claim.

## Referral check

| # | Aspect | How it shows up | Prototype does | Proof | Gap |
|---|---|---|---|---|---|
| 1 | Security | Free text from a GP is untrusted; patient data in flow | Gateway allowlist; model has no tools; injection case | R-M6, R-M12; eval tag `adversarial` | No login, no TLS (local) |
| 2 | Compliance | GDPR, PDL, AI Act, MDR scope, EHDS | `regulations.yaml`; intended purpose in README; audit line per check | `make regcheck APP=referral-check` | DPIA and QA/RA sign-off are paper |
| 3 | PII | Name, personnummer, address in referral | Mask before model; gateway refuses unmasked text | R-M4; planted PII test | Names only from a list |
| 4 | Frictionless | GP must not lose time | One command; never blocks send | R-M9; demo step 4 | Real EHR launch not built; `make demo` is planned, not built |
| 5 | Great UX | Evidence beside each finding; few findings | Web page: finding, quote, dismiss, send anyway | R-S1; demo | No real users tested |
| 6 | Simple use | One input, one list out | CLI + page; stable error codes | R-M8 | – |
| 7 | Evals | Per-element labels are objective | 20 cases × 5 runs, held out 5, rules-only baseline | R-M11; `eval/RESULTS.md`; kappa with a second label set | Synthetic text, one labeller |
| 8 | Observability | Latency, degraded rate, model + prompt version | Audit JSONL + OTel spans, no content | R-M10; `make cost` (tokens, cost, p50/p95) | No dashboard |
| 9 | Fallbacks | Gateway down must not block the GP | FallbackModel → rules-only card, labelled | R-M9; AI-off test | – |
| 10 | Model switch | Local now, Gateway later | `models.yaml` route switch | Run eval on 2 routes | Gateway is simulated |
| 11 | Model per use case | Extraction only | Ladder: local e4b → Mistral Small → gpt-oss-120b | Eval per model, cost per success | Small samples |
| 12 | Agents | None in the app (by design) | One bounded call per referral | ADR-001 | – |
| 13 | Prompts + guardrails | Negation, implied meaning, injection | `extract@v1.md`; fence; schema; quote check; rules decide | Quote validity before/after validator | – |

## Ticket radar

| # | Aspect | How it shows up | Prototype does | Proof | Gap |
|---|---|---|---|---|---|
| 1 | Security | Tickets are untrusted; injection asks for low priority | Scrub first; closed lists; model has no tools | T-M2, T-M7; eval tag `adversarial` | No ITSM auth |
| 2 | Compliance | GDPR (pasted data), NIS2 incident signal, MDR vigilance | `regulations.yaml`; safety flag → QA/RA; human confirms | `make regcheck APP=ticket-radar` | Incident process is described, not wired |
| 3 | PII | Patients pasted into tickets | Scrubber; gateway refuses unmasked text; no raw text stored | T-M2; 100% planted identifiers masked | Free-text names beyond the list |
| 4 | Frictionless | Triage lead reads one digest | Cached replay | Demo | `make demo` is planned, not built |
| 5 | Great UX | One alert per incident, with numbers | Alert shows count, baseline, examples, release, team | T-M9; demo | CLI only |
| 6 | Simple use | Confirm or dismiss | One command per action | T-M8 | – |
| 7 | Evals | Labelled pairs + injected incidents | 25 cases + 72 h stream; keyword baseline | T-M12; `eval/RESULTS.md` | 3 incidents is few |
| 8 | Observability | The product *is* observability for releases | Detection time, precision; audit per alert | T-M10 | – |
| 9 | Fallbacks | Model down: still detect | Keyword + product-area counts, same burst test | T-M11; AI-off test | Lower precision |
| 10 | Model switch | Classifier is cheap and replaceable | `models.yaml` route switch | Eval on 2 routes | – |
| 11 | Model per use case | Classification (small), titles (small), merge hints (embeddings) | Granite / Nemotron / local e4b compared | Eval per model, cost per 300 tickets | – |
| 12 | Agents | None in the app | One call per ticket, one per new cluster | ADR-001 | – |
| 13 | Prompts + guardrails | Closed signature lists; "Receptutskrift" trap | `signature@v1.md`; enum schema; code groups | Pair F1 before/after prompt fix | – |

## Verdict

| Aspect group | Shows best in | Why |
|---|---|---|
| UX, compliance, PII in clinical text, prompts + guardrails | **Referral** | A clinician, evidence quotes, the decision stays human, most regulations apply |
| Observability, fallbacks, model per use case, cost | **Radar** | Volume, statistics, a cheap classifier, the product is an operational signal |
| Evals | Both | Referral: per element. Radar: pairs and time-to-detect |
| Agents | Neither | By design: bounded calls. Say so in Part 3 |

Referral covers 10 of 13 aspects strongly and radar 9. Recommendation stays **referral check**, with the radar's "embeddings failed, signatures worked" finding as a backup story.
