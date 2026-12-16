"""
IPC Namespace Subsystem for Boxcar.
Manages System V IPC / POSIX message queue isolation, /dev/shm tmpfs sizing,
and OCI Runtime Specification linux.namespaces (ipc) entries.
"""

from __future__ import annotations
import re
from typing import Any, Dict, Optional, Union


_SIZE_UNITS = {
    "": 1,
    "b": 1,
    "k": 1024,
    "kb": 1024,
    "kib": 1024,
    "m": 1024**2,
    "mb": 1024**2,
    "mib": 1024**2,
    "g": 1024**3,
    "gb": 1024**3,
    "gib": 1024**3,
}
_SIZE_RE = re.compile(r"^\s*(\d+)\s*([a-zA-Z]*)\s*$")
_VALID_IPC_MODES = frozenset({"private", "shareable", "host", "path"})


def parse_shm_size(size: Union[int, str]) -> int:
    """Parses a /dev/shm size specification (e.g., 67108864 or '64m') into bytes."""
    if isinstance(size, bool):
        raise ValueError(f"Invalid shm_size: {size}")
    if isinstance(size, int):
        if size < 0:
            raise ValueError(f"shm_size must be non-negative, got {size}")
        return size
    match = _SIZE_RE.fullmatch(str(size))
    if not match:
        raise ValueError(f"Invalid shm_size format: '{size}'")
    num = int(match.group(1))
    unit = match.group(2).lower()
    if unit not in _SIZE_UNITS:
        raise ValueError(f"Unsupported shm_size unit '{unit}' in '{size}'")
    return num * _SIZE_UNITS[unit]


class IPCNamespaceSpec:
    """Manages IPC namespace mode, /dev/shm mount configuration, and fs.mqueue sysctls."""

    def __init__(
        self,
        mode: str = "private",
        shm_size: Union[int, str] = "64m",
        msg_max: Optional[int] = None,
        msgsize_max: Optional[int] = None,
        queues_max: Optional[int] = None,
        namespace_path: Optional[str] = None,
    ) -> None:
        if mode not in _VALID_IPC_MODES:
            raise ValueError(f"IPC mode must be one of {sorted(_VALID_IPC_MODES)}, got '{mode}'")
        if mode == "path" and not namespace_path:
            raise ValueError("namespace_path is required when mode is 'path'")
        for name, val in (("msg_max", msg_max), ("msgsize_max", msgsize_max), ("queues_max", queues_max)):
            if val is not None and val <= 0:
                raise ValueError(f"{name} must be positive, got {val}")

        self.mode = mode
        self.shm_size_bytes = parse_shm_size(shm_size)
        self.msg_max = msg_max
        self.msgsize_max = msgsize_max
        self.queues_max = queues_max
        self.namespace_path = namespace_path

    def to_shm_mount(self) -> Optional[Dict[str, Any]]:
        """Builds the OCI tmpfs mount spec for /dev/shm when isolated."""
        if self.mode == "host":
            return None
        return {
            "destination": "/dev/shm",
            "type": "tmpfs",
            "source": "shm",
            "options": [
                "nosuid",
                "noexec",
                "nodev",
                "mode=1777",
                f"size={self.shm_size_bytes}",
            ],
        }

    def to_sysctls(self) -> Dict[str, str]:
        """Serializes configured POSIX message queue kernel parameters."""
        sysctls: Dict[str, str] = {}
        if self.msg_max is not None:
            sysctls["fs.mqueue.msg_max"] = str(self.msg_max)
        if self.msgsize_max is not None:
            sysctls["fs.mqueue.msgsize_max"] = str(self.msgsize_max)
        if self.queues_max is not None:
            sysctls["fs.mqueue.queues_max"] = str(self.queues_max)
        return sysctls

    def to_oci(self) -> Dict[str, Any]:
        """Serializes IPC configuration to OCI Runtime Spec fields."""
        namespace: Optional[Dict[str, Any]]
        if self.mode == "host":
            namespace = None
        elif self.mode == "path":
            namespace = {"type": "ipc", "path": self.namespace_path}
        else:
            namespace = {"type": "ipc"}

        return {
            "mode": self.mode,
            "namespace": namespace,
            "shm_mount": self.to_shm_mount(),
            "sysctls": self.to_sysctls(),
        }
