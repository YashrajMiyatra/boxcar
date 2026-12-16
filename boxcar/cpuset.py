"""
Cpuset Cgroup Subsystem for Boxcar.
Manages CPU core pinning and NUMA memory node allocation for Linux containers
complying with OCI Runtime Spec linux.resources.cpu (cpus/mems) and cgroup v2 cpuset.*.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional, Set


def parse_cpu_range(spec: str) -> List[int]:
    """Parses Linux cpuset range syntax (e.g. '0-3,6,8-9') into sorted unique IDs."""
    if not spec or not spec.strip():
        raise ValueError("Cpuset specification cannot be empty")
    ids: Set[int] = set()
    for part in spec.split(","):
        token = part.strip()
        if not token:
            raise ValueError(f"Empty token in cpuset spec: '{spec}'")
        if "-" in token:
            bounds = token.split("-")
            if len(bounds) != 2:
                raise ValueError(f"Invalid range '{token}' in cpuset spec")
            start, end = int(bounds[0]), int(bounds[1])
            if start < 0 or end < start:
                raise ValueError(f"Invalid range bounds '{token}' in cpuset spec")
            ids.update(range(start, end + 1))
        else:
            val = int(token)
            if val < 0:
                raise ValueError(f"CPU/node ID must be non-negative, got {val}")
            ids.add(val)
    return sorted(ids)


def format_cpu_range(ids: List[int]) -> str:
    """Compresses sorted integer IDs into canonical Linux cpuset range string."""
    if not ids:
        return ""
    sorted_ids = sorted(set(ids))
    ranges: List[str] = []
    start = prev = sorted_ids[0]
    for val in sorted_ids[1:]:
        if val == prev + 1:
            prev = val
        else:
            ranges.append(str(start) if start == prev else f"{start}-{prev}")
            start = prev = val
    ranges.append(str(start) if start == prev else f"{start}-{prev}")
    return ",".join(ranges)


class CpusetCgroupSpec:
    """Manages container CPU affinity and NUMA memory node pinning."""

    def __init__(self, cpus: Optional[str] = None, mems: Optional[str] = None) -> None:
        self.cpu_ids: List[int] = parse_cpu_range(cpus) if cpus is not None else []
        self.mem_ids: List[int] = parse_cpu_range(mems) if mems is not None else []

    def set_cpus(self, cpus: str) -> None:
        self.cpu_ids = parse_cpu_range(cpus)

    def set_mems(self, mems: str) -> None:
        self.mem_ids = parse_cpu_range(mems)

    def to_cgroup_v2_files(self) -> Dict[str, str]:
        """Generates cgroup v2 `cpuset.cpus` and `cpuset.mems` file payloads."""
        files: Dict[str, str] = {}
        if self.cpu_ids:
            files["cpuset.cpus"] = format_cpu_range(self.cpu_ids)
        if self.mem_ids:
            files["cpuset.mems"] = format_cpu_range(self.mem_ids)
        return files

    def to_oci(self) -> Dict[str, Any]:
        """Serializes affinity fields for OCI Runtime Spec linux.resources.cpu."""
        oci: Dict[str, Any] = {}
        if self.cpu_ids:
            oci["cpus"] = format_cpu_range(self.cpu_ids)
        if self.mem_ids:
            oci["mems"] = format_cpu_range(self.mem_ids)
        return oci
