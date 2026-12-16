"""
Time Namespace Subsystem for Boxcar.
Manages per-container CLOCK_MONOTONIC and CLOCK_BOOTTIME nanosecond offsets
complying with Linux CLONE_NEWTIME (/proc/self/timens_offsets) and OCI Runtime Spec timeOffsets.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, Optional


_NSEC_PER_SEC = 1_000_000_000


@dataclass(frozen=True)
class ClockOffset:
    """Represents a clock offset split into integer seconds and signed sub-second nanoseconds."""

    secs: int = 0
    nanosecs: int = 0

    def __post_init__(self) -> None:
        if not (-_NSEC_PER_SEC < self.nanosecs < _NSEC_PER_SEC):
            raise ValueError(f"nanosecs must be strictly within (-1e9, 1e9), got {self.nanosecs}")

    def to_oci_dict(self) -> Dict[str, int]:
        return {"secs": self.secs, "nanosecs": self.nanosecs}

    def format_proc_line(self, clock_name: str) -> str:
        return f"{clock_name} {self.secs} {self.nanosecs}"


class TimeNamespaceSpec:
    """Manages container Linux Time Namespace (CLONE_NEWTIME) clock offsets and OCI serialization."""

    def __init__(
        self,
        monotonic: Optional[ClockOffset] = None,
        boottime: Optional[ClockOffset] = None,
        namespace_path: Optional[str] = None,
    ) -> None:
        self.monotonic = monotonic or ClockOffset()
        self.boottime = boottime or ClockOffset()
        self.namespace_path = namespace_path

    def render_timens_offsets(self) -> str:
        """Formats /proc/<pid>/timens_offsets lines for monotonic and boottime clocks."""
        return "\n".join([
            self.monotonic.format_proc_line("monotonic"),
            self.boottime.format_proc_line("boottime"),
        ]) + "\n"

    def to_oci(self) -> Dict[str, Any]:
        """Serializes Time Namespace configuration to OCI Runtime Spec linux.namespaces and timeOffsets."""
        ns: Dict[str, Any] = {"type": "time"}
        if self.namespace_path is not None:
            ns["path"] = self.namespace_path
        return {
            "namespace": ns,
            "timeOffsets": {
                "monotonic": self.monotonic.to_oci_dict(),
                "boottime": self.boottime.to_oci_dict(),
            },
        }
