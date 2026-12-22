# AGENTS.md: signature

**Job:** get one closed-list `Signature` per ticket through the gateway.

- **Requirements:** T-M4, T-M7.
- **Prompt:** `prompts/signature@v1.md`. Change the file name when the prompt changes.
- **Enums:** `radar.contracts` (`ObjectKind`, `Action`, `Symptom`), version v1 from `spec/3-design.md`.
- **Gateway:** role `classify`. Fence the ticket with `caseshared.privacy.fence.fenced(text, "untrusted_ticket")`.
- **Cache:** the key holds the prompt version, the enum version, the model and the text hash (S20). Store the signature only, and never a failed call.
- **Stop:** 3 time-outs or model errors in a row end the model calls of the replay (S19).
- **Rule:** the ticket text never sets priority or team.
- **Degraded:** a degraded gateway result goes to the keyword path in `detect` (T-M11).
- **Known misses:** "Receptutskrift" read as referral; "wrong reference range" read as missing (`spec/8-evidence.md`). `signature@v1` holds both as examples. `signature@v2` removes them (S24).
- **Rule:** no prompt example is also an eval case or a stream text.

Public names: `PROMPT_VERSION`, `PROMPT_PATH`, `GATEWAY_ROLE`, `FENCE_TAG`.

Planned: sign_ticket (T-M4).

Planned modules: `signature/classify.py` (T-M4, T-M7) and `signature/test_classify.py`. The prompt is `signature/prompts/signature@v1.md`.
