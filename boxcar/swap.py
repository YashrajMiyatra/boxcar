"""
Cgroup v2 Swap & OOM Control Subsystem for Boxcar.
Parses human-readable swap limits (`memory.swap.max`), validates `swappiness`
and `disable_oom_killer`, and exports OCI Runtime Spec memory/swap settings.
"""

from __future__ import annotations
import re
from typing import Any, Dict, Optional


_BYTE_LIMIT_RE = re.compile(r"^(\d+)([kmgKMG]?)$")
_UNITS = {"": 1, "k": 1024, "m": 1024 ** 2, "g": 1024 ** 3}


def parse_swap_limit(limit: Optional[str]) -> Optional[int]:
    """Parse a swap limit string ('128m', '1g', 'max', '-1') into bytes, or None for unlimited."""
    if limit is None:
        return None
    raw = str(limit).strip().lower()
    if raw in ("max", "-1"):
        return None
    match = _BYTE_LIMIT_RE.fullmatch(raw)
    if not match:
        raise ValueError(f"Invalid swap_limit '{limit}'")
    qty, unit = int(match.group(1)), match.group(2)
    return qty * _UNITS[unit]


class SwapCgroupSpec:
    """Validates and serializes cgroup v2 swap limits and swappiness for Boxcar."""

    def __init__(
        self,
        swap_limit: Optional[str] = "128m",
        swappiness: int = 60,
        disable_oom_killer: bool = False,
    ) -> None:
        self.swap_bytes = parse_swap_limit(swap_limit)
        if not isinstance(swappiness, int) or not (0 <= swappiness <= 100):
            raise ValueError(f"swappiness must be an int in [0, 100], got {swappiness}")
        self.swappiness = swappiness
        self.disable_oom_killer = bool(disable_oom_killer)

    def render_cgroup_files(self) -> Dict[str, str]:
        """Render cgroup control file values for memory.swap.max and swappiness."""
        return {
            "memory.swap.max": "max" if self.swap_bytes is None else str(self.swap_bytes),
            "memory.swappiness": str(self.swappiness),
            "memory.oom_control": "1" if self.disable_oom_killer else "0",
        }

    def to_oci(self) -> Dict[str, Any]:
        """Serialize swap configuration into an OCI linux.resources.memory snippet."""
        return {
            "linux": {
                "resources": {
                    "memory": {
                        "swap": -1 if self.swap_bytes is None else self.swap_bytes,
                        "swappiness": self.swappiness,
                        "disableOOMKiller": self.disable_oom_killer,
                    }
                }
            }
        }
