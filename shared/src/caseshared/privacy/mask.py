"""Re-export of `devkit_privacy.mask`. Callers import `caseshared.privacy.mask`."""

from devkit_privacy.mask import MaskResult, find_pii, mask

__all__ = ["MaskResult", "find_pii", "mask"]
