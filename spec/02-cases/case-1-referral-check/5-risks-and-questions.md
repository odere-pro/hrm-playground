# Risks and questions

All **[Design]**.

| Type | Risk | Control |
|---|---|---|
| Technical | Negation, implied meaning | Per-element status + quote + eval tags |
| Technical | Criteria differ and change | Versioned checklists, owned by clinics |
| Technical | Text and record disagree | Conflict finding |
| Human | Alert fatigue, more clicks | Few useful findings, one-click "add from record" |
| Human | Who owns checklist content? | Clinical governance with the region before pilot |
| Human | Check passes, referral is still returned | Clear purpose, advisory only, measure and report |
| Regulatory | Slides into suggesting tests or diagnoses | Locked purpose, classification review on change |

## If they change an assumption

| Change | Short answer |
|---|---|
| Must also suggest tests | Decision support: likely MDR IIa + AI Act high-risk. Clinical evaluation, risk file, post-market monitoring. Keep as a separate module. |
| Gateway takes 10 s | Check at draft-save, asynchronously. Show before signing. |
| Real patient data in pilot | DPIA, processor agreement, pseudonymisation review, log follow-up with region. |
| Model must run on-prem | Gateway interface isolates it. Rerun the eval to requalify. |

## AI work plan

- **Use AI for:** synthetic referrals and bundles (then edit the tricky ones by hand), code scaffold, draft checklists from public guidelines.
- **Not AI:** gold labels, thresholds, unreviewed merge rules. Otherwise the eval grades itself.
- **Check:** validate FHIR against R4. Read every label yourself.

## Team link

Anna owns FHIR adapter and merge review. Fatima owns the eval set as acceptance spec, **written before the prompt**.
