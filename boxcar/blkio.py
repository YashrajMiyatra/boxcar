"""
Block I/O Cgroup Subsystem for Boxcar.
Manages container block device I/O scheduling weights and read/write BPS/IOPS throttling
complying with OCI Runtime Spec linux.resources.blockIO and cgroup v2 io.* controllers.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class BlkioThrottleDevice:
    major: int
    minor: int
    rate: int  # bytes/sec or IO ops/sec

    def __post_init__(self) -> None:
        if self.major < 0 or self.minor < 0:
            raise ValueError("Device major and minor numbers must be non-negative")
        if self.rate <= 0:
            raise ValueError("Throttle rate must be strictly positive")

    def to_oci(self) -> Dict[str, int]:
        return {
            "major": self.major,
            "minor": self.minor,
            "rate": self.rate,
        }


class BlkioCgroupSpec:
    """Manages container block I/O cgroup weights and device throttling rules."""

    def __init__(self, weight: Optional[int] = None) -> None:
        if weight is not None and not (10 <= weight <= 1000):
            raise ValueError(f"Block I/O weight must be in [10, 1000], got {weight}")
        self.weight: Optional[int] = weight
        self.throttle_read_bps: List[BlkioThrottleDevice] = []
        self.throttle_write_bps: List[BlkioThrottleDevice] = []
        self.throttle_read_iops: List[BlkioThrottleDevice] = []
        self.throttle_write_iops: List[BlkioThrottleDevice] = []

    def add_read_bps_limit(self, major: int, minor: int, rate: int) -> None:
        self.throttle_read_bps.append(BlkioThrottleDevice(major, minor, rate))

    def add_write_bps_limit(self, major: int, minor: int, rate: int) -> None:
        self.throttle_write_bps.append(BlkioThrottleDevice(major, minor, rate))

    def add_read_iops_limit(self, major: int, minor: int, rate: int) -> None:
        self.throttle_read_iops.append(BlkioThrottleDevice(major, minor, rate))

    def add_write_iops_limit(self, major: int, minor: int, rate: int) -> None:
        self.throttle_write_iops.append(BlkioThrottleDevice(major, minor, rate))

    def to_cgroup_v2_io_max(self) -> List[str]:
        """Generates Linux cgroup v2 `io.max` lines grouped by major:minor."""
        by_dev: Dict[str, Dict[str, int]] = {}
        mapping = [
            ("rbps", self.throttle_read_bps),
            ("wbps", self.throttle_write_bps),
            ("riops", self.throttle_read_iops),
            ("wiops", self.throttle_write_iops),
        ]
        for key, items in mapping:
            for item in items:
                dev = f"{item.major}:{item.minor}"
                by_dev.setdefault(dev, {})[key] = item.rate

        lines: List[str] = []
        for dev, limits in sorted(by_dev.items()):
            parts = [f"{k}={limits[k]}" for k in ("rbps", "wbps", "riops", "wiops") if k in limits]
            lines.append(f"{dev} {' '.join(parts)}")
        return lines

    def to_oci(self) -> Dict[str, Any]:
        """Serializes rules to OCI Runtime Spec linux.resources.blockIO structure."""
        oci: Dict[str, Any] = {}
        if self.weight is not None:
            oci["weight"] = self.weight
        if self.throttle_read_bps:
            oci["throttleReadBpsDevice"] = [d.to_oci() for d in self.throttle_read_bps]
        if self.throttle_write_bps:
            oci["throttleWriteBpsDevice"] = [d.to_oci() for d in self.throttle_write_bps]
        if self.throttle_read_iops:
            oci["throttleReadIOPSDevice"] = [d.to_oci() for d in self.throttle_read_iops]
        if self.throttle_write_iops:
            oci["throttleWriteIOPSDevice"] = [d.to_oci() for d in self.throttle_write_iops]
        return oci
