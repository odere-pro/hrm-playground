# 3. Company and technology

Everything here is **[Brief]**. These are fixed facts, not choices.

## The company: Acme Corp (fictional)

- Builds software, digital services and AI products for large healthcare customers: hospitals, primary care, regions.
- Regulated industry. Strict rules on integration, information security and compliance:
  - GDPR: EU data protection law
  - MDR: EU Medical Device Regulation
  - EU AI Act
  - PDL: Swedish Patient Data Act
- Many customers struggle with documentation and administration.
- **Many staff are sceptical of digital change.**

## IN-01: the innovation team

Tests new ideas quickly. Hands promising ones to a product team, **or stops them early**.

## Technical landscape

| Part | What it is | Limit for you |
|---|---|---|
| EHR (electronic health record) | FHIR R4 REST API: patients, referrals, observations, notes. Sends HL7 v2 messages for lab results. | Product teams build on it. IN-01 prototypes usually **do not touch production data**. |
| Acme AI Gateway | Language models in Acme's Swedish data centre, for approved teams | Inference only. No training on customer data. Every call logged. **The only approved route for patient data to reach an AI model.** |
| AI coding assistant | One enterprise assistant approved for company code | Other AI tools: only public or synthetic material. |
| Toolchain | Git, pull requests with **at least one reviewer**, CI with automated tests | Customer release goes through **QA/RA** (quality assurance / regulatory affairs). |

FHIR and HL7 v2 are health data exchange standards.
