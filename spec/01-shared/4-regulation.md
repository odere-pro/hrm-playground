# 4. Regulation, in simple words

**[Brief]** names GDPR, MDR, EU AI Act and PDL. The rest is a **[Design]** baseline. It is not legal advice. **Confirm versions, dates and classification with QA/RA and legal before any real-data pilot.**

## First question, always

**Does the feature have a medical purpose** (diagnosis, treatment decisions, monitoring)?
If yes, MDR probably applies, and AI Act high-risk duties may follow. Cost, time and release path change. So: write the intended purpose first and keep it administrative where you can.

## Patient data

| Rule | Means | We do |
|---|---|---|
| GDPR 5, 6, 9 | Legal basis, limited purpose, minimum data. Health data is special. | Send only needed fields. No reuse. Name the basis per flow. |
| GDPR 22 | Limits on fully automated decisions | Human decides |
| GDPR 25, 32 | Privacy by design, security | Minimiser, encryption in transit and at rest, least privilege |
| GDPR 28 | Processor agreements | Gateway and model provider covered. Data stays in Sweden/EU. |
| GDPR 35 | DPIA (privacy impact assessment) | Before any real-data pilot |
| PDL 2008:355 | Access needs a care relationship. Access is logged. | Use the EHR access decision |
| HSLF-FS 2016:40 | Access logs exist and are followed up | Audit event per AI-assisted read |
| OSL | Secrecy in public care | Prompts and logs are confidential |
| ISO 25237 | Pseudonymisation | Replace identifiers where the task allows |

## Medical device and AI

| Rule | We do |
|---|---|
| MDR 2017/745, Annex VIII Rule 11 (usually class IIa or higher) | Intended purpose first |
| EU AI Act (high-risk if part of a regulated medical device) | Eval, logs, AI label, human oversight, monitoring |
| IEC 62304 (software lifecycle) | LLM is SOUP (third-party software). Version prompts and models. |
| ISO 14971 (risk) | Hazard + control + test per case |
| IEC 62366-1 (usability) | Automation bias is a use error. Design for checking. |
| ISO 13485 (quality system) | QA/RA gate |
| ISO/IEC 42001 (AI management) | AI inventory, roles, reviews |

## Security

| Rule | We do |
|---|---|
| ISO/IEC 27001 / 27701 | Access, supplier and incident control |
| NIS2, Swedish version | Gateway outage and data leak in the incident plan |
| OWASP ASVS | API baseline |
| OWASP Top 10 for LLM | Untrusted text, checked output, no model tools |

## Data standards

FHIR R4, FHIR AuditEvent and Provenance, HL7 v2 ORU^R01, SMART on FHIR / OAuth 2.0, IHE ATNA (audit). Codes: SNOMED CT, ICD-10-SE, LOINC (labs), ATC (medicines).
