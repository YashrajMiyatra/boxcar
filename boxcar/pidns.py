"""
PID Namespace Subsystem for Boxcar.
Manages container process ID isolation (CLONE_NEWPID), /proc mount isolation,
shared PID namespace paths, and OCI Runtime Spec linux.namespaces (pid) serialization.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional


class PIDNamespaceSpec:
    """Manages PID namespace isolation and OCI Runtime Spec linux.namespaces serialization."""

    def __init__(
        self,
        host_pid: bool = False,
        namespace_path: Optional[str] = None,
        reap_children: bool = True,
        init_command: Optional[List[str]] = None,
    ) -> None:
        if host_pid and namespace_path is not None:
            raise ValueError("Cannot specify namespace_path when host_pid is enabled")
        if namespace_path is not None and not namespace_path.startswith("/"):
            raise ValueError(f"PID namespace_path must be an absolute path, got '{namespace_path}'")
        if init_command is not None and (
            not init_command or any(not isinstance(arg, str) or not arg for arg in init_command)
        ):
            raise ValueError("init_command must be a non-empty list of non-empty strings")

        self.host_pid = bool(host_pid)
        self.namespace_path = namespace_path
        self.reap_children = bool(reap_children)
        self.init_command = list(init_command) if init_command is not None else None

    def to_oci(self) -> Optional[Dict[str, Any]]:
        """Serializes PID namespace configuration for OCI linux.namespaces, or None for host PID mode."""
        if self.host_pid:
            return None
        ns: Dict[str, Any] = {"type": "pid"}
        if self.namespace_path is not None:
            ns["path"] = self.namespace_path
        return ns

    def render_unshare_flags(self) -> List[str]:
        """Builds unshare CLI flags matching this PID namespace configuration."""
        if self.host_pid or self.namespace_path is not None:
            return []
        flags = ["--pid", "--fork"]
        if self.reap_children:
            flags.append("--mount-proc")
        return flags
