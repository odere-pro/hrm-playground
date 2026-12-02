"""Re-export of `regkit_privacy.mask`. Callers import `caseshared.privacy.mask`."""

from regkit_privacy.mask import MaskResult, find_pii, mask

__all__ = ["MaskResult", "find_pii", "mask"]
