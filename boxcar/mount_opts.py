"""
Mount Options Validator for Boxcar.
Validates OCI / Linux VFS mount options (ro/rw, nosuid, nodev, noexec, atime policies, bind/rbind),
detects conflicting flags, and serializes clean OCI mounts[].options lists.
"""

from __future__ import annotations
from typing import Iterable, List


_ACCESS_MODES = frozenset({"ro", "rw"})
_ATIME_MODES = frozenset({"atime", "noatime", "relatime", "strictatime"})
_SUPPORTED_FLAGS = _ACCESS_MODES | _ATIME_MODES | frozenset({"nosuid", "suid", "nodev", "dev", "noexec", "exec", "bind", "rbind", "rprivate", "private"})


class MountOptionsSpec:
    """Normalizes and validates Linux container mount options for OCI spec generation."""

    def __init__(self, options: Iterable[str] = ("nosuid", "noexec", "nodev", "ro")) -> None:
        normalized: List[str] = []
        seen = set()
        for raw in options:
            opt = raw.strip().lower()
            if opt not in _SUPPORTED_FLAGS:
                raise ValueError(f"Unsupported mount option: '{raw}'")
            if opt not in seen:
                seen.add(opt)
                normalized.append(opt)

        if "ro" in seen and "rw" in seen:
            raise ValueError("Conflicting mount access modes: 'ro' and 'rw'")
        atime_selected = seen & _ATIME_MODES
        if len(atime_selected) > 1:
            raise ValueError(f"Conflicting atime options: {sorted(atime_selected)}")
        for neg, pos in (("nosuid", "suid"), ("nodev", "dev"), ("noexec", "exec")):
            if neg in seen and pos in seen:
                raise ValueError(f"Conflicting mount options: '{neg}' and '{pos}'")

        self.options = normalized

    def to_oci(self) -> List[str]:
        """Returns OCI-compatible mounts[].options list."""
        return list(self.options)
