"""
Boxcar: Lightweight Linux Container Runtime and OCI Image Puller.
"""

__version__ = "1.0.0"

from .registry import DockerRegistryClient
from .storage import ImageStore
from .runtime import ContainerRunner
from .health import HealthCheckConfig, HealthCheckRunner, HealthStatus
from .network import NetworkManager, NetworkConfig, VethPair
from .mount import VolumeMount, VolumeManager
from .lifecycle import LifecycleManager
from .cpu import CPUBandwidthQuota
from .memory import MemoryLimitSpec
from .env import EnvironmentInjector
from .oom import OOMScoreAdjustSpec
from .security import ReadOnlyRootfsSpec
from .seccomp import SeccompFilterSpec
from .capabilities import LinuxCapabilitiesSpec
from .sysctl import SysctlSpec
from .pids import PIDLimitSpec
from .userns import UserNamespaceSpec, IDMapping
from .apparmor import AppArmorProfileSpec, AppArmorRule
from .devices import DeviceCgroupSpec, DeviceRule
from .rlimits import RlimitsSpec, RlimitEntry
from .blkio import BlkioCgroupSpec, BlkioThrottleDevice
from .hugetlb import HugetlbCgroupSpec, HugepageLimitEntry
from .cpuset import CpusetCgroupSpec, parse_cpu_range, format_cpu_range
from .uts import UTSNamespaceSpec, validate_hostname
from .ipc import IPCNamespaceSpec, parse_shm_size
from .timens import TimeNamespaceSpec, ClockOffset
from .pidns import PIDNamespaceSpec
from .netns import NetworkNamespaceSpec
from .rootfs_prop import RootfsPropagationSpec, VALID_PROPAGATION_MODES
from .mount_opts import MountOptionsSpec
from .overlay import OverlayMountSpec
from .tmpfs import TmpfsMountSpec
from .freezer import CgroupFreezerSpec
from .swap import SwapCgroupSpec
from .env_file import EnvFileLoader

__all__ = [
    "DockerRegistryClient",
    "ImageStore",
    "ContainerRunner",
    "HealthCheckConfig",
    "HealthCheckRunner",
    "HealthStatus",
    "NetworkManager",
    "NetworkConfig",
    "VethPair",
    "VolumeMount",
    "VolumeManager",
    "LifecycleManager",
    "CPUBandwidthQuota",
    "MemoryLimitSpec",
    "EnvironmentInjector",
    "OOMScoreAdjustSpec",
    "ReadOnlyRootfsSpec",
    "SeccompFilterSpec",
    "LinuxCapabilitiesSpec",
    "SysctlSpec",
    "PIDLimitSpec",
    "UserNamespaceSpec",
    "IDMapping",
    "AppArmorProfileSpec",
    "AppArmorRule",
    "DeviceCgroupSpec",
    "DeviceRule",
    "RlimitsSpec",
    "RlimitEntry",
    "BlkioCgroupSpec",
    "BlkioThrottleDevice",
    "HugetlbCgroupSpec",
    "HugepageLimitEntry",
    "CpusetCgroupSpec",
    "parse_cpu_range",
    "format_cpu_range",
    "UTSNamespaceSpec",
    "validate_hostname",
    "IPCNamespaceSpec",
    "parse_shm_size",
    "TimeNamespaceSpec",
    "ClockOffset",
    "PIDNamespaceSpec",
    "NetworkNamespaceSpec",
    "RootfsPropagationSpec",
    "VALID_PROPAGATION_MODES",
    "MountOptionsSpec",
    "OverlayMountSpec",
    "TmpfsMountSpec",
    "CgroupFreezerSpec",
    "SwapCgroupSpec",
    "EnvFileLoader",
]
