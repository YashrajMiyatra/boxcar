"""
HugeTLB Cgroup Subsystem for Boxcar.
Manages HugePage memory allocation limits for Linux containers complying with
OCI Runtime Spec linux.resources.hugepageLimits and cgroup v2 hugetlb.<size>.max.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


VALID_HUGEPAGE_SIZES = {"64KB", "1MB", "2MB", "16MB", "32MB", "64MB", "256MB", "512MB", "1GB", "2GB", "16GB"}


@dataclass
class HugepageLimitEntry:
    page_size: str
    limit: int  # bytes

    def __post_init__(self) -> None:
        self.page_size = self.page_size.upper()
        if self.page_size not in VALID_HUGEPAGE_SIZES:
            raise ValueError(f"Unsupported hugepage size '{self.page_size}'")
        if self.limit < 0:
            raise ValueError("Hugepage limit in bytes must be non-negative")

    def cgroup_v2_filename(self) -> str:
        return f"hugetlb.{self.page_size}.max"

    def to_oci(self) -> Dict[str, Any]:
        return {
            "pageSize": self.page_size,
            "limit": self.limit,
        }


class HugetlbCgroupSpec:
    """Manages container HugeTLB page limits across page sizes."""

    def __init__(self) -> None:
        self.limits: Dict[str, HugepageLimitEntry] = {}

    def set_limit(self, page_size: str, limit_bytes: int) -> None:
        entry = HugepageLimitEntry(page_size, limit_bytes)
        self.limits[entry.page_size] = entry

    def get_limit(self, page_size: str) -> Optional[int]:
        entry = self.limits.get(page_size.upper())
        return entry.limit if entry is not None else None

    def remove_limit(self, page_size: str) -> bool:
        key = page_size.upper()
        if key in self.limits:
            del self.limits[key]
            return True
        return False

    def to_cgroup_v2_files(self) -> Dict[str, str]:
        """Returns mapping of cgroup v2 `hugetlb.<size>.max` filenames to byte limit strings."""
        return {
            entry.cgroup_v2_filename(): str(entry.limit)
            for entry in sorted(self.limits.values(), key=lambda e: e.page_size)
        }

    def to_oci(self) -> List[Dict[str, Any]]:
        """Serializes rules to OCI Runtime Spec linux.resources.hugepageLimits array."""
        return [
            entry.to_oci()
            for entry in sorted(self.limits.values(), key=lambda e: e.page_size)
        ]

    @classmethod
    def from_oci(cls, oci_list: List[Dict[str, Any]]) -> HugetlbCgroupSpec:
        spec = cls()
        for item in oci_list:
            spec.set_limit(item["pageSize"], int(item["limit"]))
        return spec
