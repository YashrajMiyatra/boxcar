"""
Cgroup v2 Freezer Subsystem for Boxcar.
Models container pause/resume state (`cgroup.freeze`), renders sysfs cgroup paths
and write values ("1"/"0"), and exports OCI Runtime Spec freezer metadata.
"""

from __future__ import annotations
from typing import Any, Dict


class CgroupFreezerSpec:
    """Validates and serializes cgroup v2 freezer configuration for Boxcar containers."""

    def __init__(self, frozen: bool = False, cgroup_name: str = "boxcar") -> None:
        if not cgroup_name or any(ch.isspace() for ch in cgroup_name):
            raise ValueError(f"cgroup_name must be non-empty without whitespace, got '{cgroup_name}'")
        if cgroup_name.startswith("/") or cgroup_name.endswith("/"):
            raise ValueError(f"cgroup_name must not start or end with '/', got '{cgroup_name}'")
        if ".." in cgroup_name.split("/") or "" in cgroup_name.split("/"):
            raise ValueError(f"Invalid path segments in cgroup_name '{cgroup_name}'")
        self.frozen = bool(frozen)
        self.cgroup_name = cgroup_name

    def freeze(self) -> None:
        """Mark the container cgroup as frozen (paused)."""
        self.frozen = True

    def thaw(self) -> None:
        """Mark the container cgroup as thawed (running)."""
        self.frozen = False

    def toggle(self) -> bool:
        """Flip the freezer state and return the updated frozen boolean."""
        self.frozen = not self.frozen
        return self.frozen

    def render_value(self) -> str:
        """Render the cgroup.freeze control file value ('1' for frozen, '0' for thawed)."""
        return "1" if self.frozen else "0"

    def render_cgroup_path(self, base: str = "/sys/fs/cgroup") -> str:
        """Render the target cgroup v2 cgroup.freeze control file path."""
        clean_base = base.rstrip("/") or "/sys/fs/cgroup"
        return f"{clean_base}/{self.cgroup_name}/cgroup.freeze"

    def to_oci(self) -> Dict[str, Any]:
        """Serialize freezer configuration into an OCI-compatible linux metadata dict."""
        return {
            "linux": {
                "cgroupsPath": f"/{self.cgroup_name}",
                "freezer": {
                    "frozen": self.frozen,
                    "cgroupFreezeValue": self.render_value(),
                },
            }
        }
