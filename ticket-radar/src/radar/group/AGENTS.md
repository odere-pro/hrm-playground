# AGENTS.md: group

**Job:** group signed tickets by signature key inside a release window.

- **Requirements:** T-M5.
- **Key:** `Signature.key`, for example `lab_result/view/missing_or_empty`.
- **Rule:** a ticket outside each release window goes under `none`. Count it (S3).
- **Rule:** code groups. Embeddings only suggest merges to a person (Should T-S4).
- **Check:** the three brief tickets give two groups.

Public names: none yet.

Planned: group.

Planned modules: `group/grouping.py` (T-M5) and `group/test_grouping.py`.
