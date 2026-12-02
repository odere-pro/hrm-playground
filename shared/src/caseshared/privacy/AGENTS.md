# AGENTS.md: privacy

This folder re-exports `regkit_privacy` from the `pii-guard` plugin. It holds no PII logic. Decision: `docs/adr/0004`.

Public names: `mask`, `find_pii`, `MaskResult`, `is_valid_pnr`, `luhn_ok`, `with_check_digit`, `fenced`, `fence_text`.

## Rules

- **One implementation:** change masking, personnummer checks or fences in `regkit-claude-marketplace/plugins/pii-guard/src/regkit_privacy/`. Do not add logic here.
- **Keep the import paths:** callers use `caseshared.privacy`, `caseshared.privacy.mask` and `caseshared.privacy.fence`.
- **Values never leave the mask:** callers get masked text, kinds and counts.
- **Names come from `regkit_privacy/names.txt`,** a synthetic list in the plugin.
- **Tests build PII at runtime** or carry the `pii-scan: synthetic` marker.

## Files

- `__init__.py`: the public names, re-exported from `regkit_privacy`.
- `mask.py`, `fence.py`: re-exports for the old module paths.
- `test_reexport.py`: each public name is the `regkit_privacy` object.

## Check

`make test-fast ARGS="-k reexport"`. The plugin tests the logic: `make check` in `regkit-claude-marketplace`.
