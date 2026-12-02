# AGENTS.md: audit

Writes content-free audit lines that the region can follow up (PDL, HSLF-FS 2016:40).

Public names: `AuditEvent`, `AuditWriter`, `ref_hash`, `audit_key`.

## Rules

- **No free text:** every string field matches a code-only pattern; unknown fields are refused.
- **Patient links are keyed hashes:** `ref_hash` with `AUDIT_HMAC_KEY` from the environment.
- **Add a field; never loosen the pattern.**

## Files

- `audit.py` + `test_audit.py`.

## Check

`make test-fast ARGS="-k audit"`; `GDPR-05` and `PDL-02` in `make regcheck`.
