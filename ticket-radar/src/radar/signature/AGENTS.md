# AGENTS.md: signature

**Job:** get one closed-list `Signature` per ticket through the gateway.

- **Requirements:** T-M4, T-M7.
- **Prompt:** `prompts/signature@v1.md`. Change the file name when the prompt changes.
- **Enums:** `radar.contracts` (`ObjectKind`, `Action`, `Symptom`), version v1 from `spec/3-design.md`.
- **Gateway:** role `classify`. Fence the ticket with `caseshared.privacy.fence.fenced(text, "untrusted_ticket")`.
- **Rule:** cache by ticket hash. The same text never calls the model twice.
- **Rule:** the ticket text never sets priority or team.
- **Degraded:** a degraded gateway result goes to the keyword path in `detect` (T-M11).
- **Known misses:** "Receptutskrift" read as referral; "wrong reference range" read as missing (`spec/8-evidence.md`).

Public names: `PROMPT_VERSION`, `PROMPT_PATH`, `GATEWAY_ROLE`, `FENCE_TAG`.

Planned: sign_ticket (T-M4).

Planned modules: `signature/classify.py` (T-M4, T-M7) and `signature/test_classify.py`. The prompt is `signature/prompts/signature@v1.md`.
