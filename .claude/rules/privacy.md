---
paths:
  - "**/*"
---

# Privacy

- Synthetic data only. PII-shaped strings live in `*/data/synthetic/` or `*/tests/fixtures/`.
- Mask with `caseshared.privacy.mask` before any model call; the gateway refuses unmasked text.
- Never log, print or trace referral, ticket or prompt text. Audit lines are `AuditEvent` only.
- Never read `.env` or `~/Git/.env`.
