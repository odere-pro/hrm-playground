"""caseshared.privacy: a thin re-export of `regkit_privacy`, the one PII implementation.

The `mask` function lives at `caseshared.privacy.mask.mask`; the submodule of the same name keeps that path.
"""

from regkit_privacy.fence import fence_text, fenced
from regkit_privacy.mask import MaskResult, find_pii
from regkit_privacy.pnr import is_valid_pnr, luhn_ok, with_check_digit

__all__ = ["MaskResult", "fence_text", "fenced", "find_pii", "is_valid_pnr", "luhn_ok", "with_check_digit"]
