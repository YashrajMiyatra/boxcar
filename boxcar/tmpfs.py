"""
Tmpfs Mount Subsystem for Boxcar.
Manages ephemeral in-memory tmpfs mounts, POSIX octal permissions (mode),
human-readable size limits, security options, and OCI Runtime Spec mounts[] export.
"""

from __future__ import annotations
import re
from typing import Any, Dict, List, Optional


_SIZE_RE = re.compile(r"^\d+[kmgKMG]?$")
_MODE_RE = re.compile(r"^0?[0-7]{3,4}$")


class TmpfsMountSpec:
    """Validates and serializes container tmpfs mounts for OCI Runtime Spec."""

    def __init__(
        self,
        destination: str = "/tmp",
        size_limit: Optional[str] = "64m",
        mode: str = "1777",
        nodev: bool = True,
        nosuid: bool = True,
        noexec: bool = False,
    ) -> None:
        if not destination or not destination.startswith("/"):
            raise ValueError(f"destination must be an absolute path, got '{destination}'")
        if size_limit is not None and not _SIZE_RE.fullmatch(size_limit):
            raise ValueError(f"Invalid tmpfs size_limit '{size_limit}'")
        if not _MODE_RE.fullmatch(mode):
            raise ValueError(f"Invalid octal mode '{mode}'")

        self.destination = destination
        self.size_limit = size_limit.lower() if size_limit is not None else None
        self.mode = mode
        self.nodev = bool(nodev)
        self.nosuid = bool(nosuid)
        self.noexec = bool(noexec)

    def render_options(self) -> List[str]:
        opts = ["rw"]
        if self.nodev:
            opts.append("nodev")
        if self.nosuid:
            opts.append("nosuid")
        if self.noexec:
            opts.append("noexec")
        if self.size_limit is not None:
            opts.append(f"size={self.size_limit}")
        opts.append(f"mode={self.mode}")
        return opts

    def to_oci(self) -> Dict[str, Any]:
        """Serializes the tmpfs mount into an OCI Runtime Spec mounts[] entry."""
        return {
            "destination": self.destination,
            "type": "tmpfs",
            "source": "tmpfs",
            "options": self.render_options(),
        }
