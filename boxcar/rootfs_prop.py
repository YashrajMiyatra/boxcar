"""
Rootfs Propagation Subsystem for Boxcar.
Manages OCI Runtime Spec linux.rootfsPropagation mount propagation policies
(rprivate, private, rslave, slave, rshared, shared) and CLI mount flags.
"""

from __future__ import annotations
from typing import Any, Dict


VALID_PROPAGATION_MODES = frozenset({"rprivate", "private", "rslave", "slave", "rshared", "shared"})


class RootfsPropagationSpec:
    """Manages container rootfs mount propagation mode and OCI export."""

    def __init__(self, mode: str = "rprivate") -> None:
        normalized = mode.strip().lower()
        if normalized not in VALID_PROPAGATION_MODES:
            raise ValueError(
                f"Invalid rootfs propagation mode '{mode}', expected one of {sorted(VALID_PROPAGATION_MODES)}"
            )
        self.mode = normalized

    def render_mount_flag(self) -> str:
        """Returns the corresponding Linux mount(8) propagation flag."""
        return f"--make-{self.mode}"

    def to_oci(self) -> Dict[str, Any]:
        """Serializes rootfs propagation into OCI Runtime Spec linux.rootfsPropagation."""
        return {"linux": {"rootfsPropagation": self.mode}}
