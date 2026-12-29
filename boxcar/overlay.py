"""
OverlayFS Mount Subsystem for Boxcar.
Validates container OverlayFS lowerdir/upperdir/workdir paths, generates Linux
mount(8) options strings, and serializes OCI Runtime Spec mounts[] entries.
"""

from __future__ import annotations
from typing import Any, Dict, Iterable, List, Optional


class OverlayMountSpec:
    """Builds and validates Linux OverlayFS container mount specifications."""

    def __init__(
        self,
        lowerdirs: Iterable[str],
        target: str = "/",
        upperdir: Optional[str] = None,
        workdir: Optional[str] = None,
        read_only: bool = False,
    ) -> None:
        lowers = [d.strip() for d in lowerdirs]
        if not lowers or any(not d.startswith("/") for d in lowers):
            raise ValueError("lowerdirs must be a non-empty list of absolute paths")
        if not target or not target.startswith("/"):
            raise ValueError(f"target must be an absolute path, got '{target}'")
        if not read_only:
            if not upperdir or not upperdir.startswith("/"):
                raise ValueError("writable overlay requires an absolute upperdir path")
            if not workdir or not workdir.startswith("/"):
                raise ValueError("writable overlay requires an absolute workdir path")

        self.lowerdirs = lowers
        self.target = target
        self.upperdir = upperdir
        self.workdir = workdir
        self.read_only = bool(read_only)

    def render_options(self) -> List[str]:
        """Builds mount options list (`lowerdir=...`, optional `upperdir`/`workdir`)."""
        opts = [f"lowerdir={':'.join(self.lowerdirs)}"]
        if not self.read_only:
            opts.append(f"upperdir={self.upperdir}")
            opts.append(f"workdir={self.workdir}")
        else:
            opts.append("ro")
        return opts

    def to_oci(self) -> Dict[str, Any]:
        """Serializes the overlay mount into an OCI Runtime Spec mounts[] object."""
        return {
            "destination": self.target,
            "type": "overlay",
            "source": "overlay",
            "options": self.render_options(),
        }
