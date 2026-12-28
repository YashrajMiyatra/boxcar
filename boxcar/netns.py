"""
Network Namespace Subsystem for Boxcar.
Manages container network namespace isolation (CLONE_NEWNET), shared netns paths,
loopback device configuration, MTU settings, and OCI Runtime Spec linux.namespaces serialization.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional


class NetworkNamespaceSpec:
    """Manages container Linux Network Namespace (CLONE_NEWNET) configuration and OCI export."""

    def __init__(
        self,
        host_net: bool = False,
        namespace_path: Optional[str] = None,
        enable_loopback: bool = True,
        mtu: int = 1500,
    ) -> None:
        if host_net and namespace_path is not None:
            raise ValueError("Cannot specify namespace_path when host_net is enabled")
        if namespace_path is not None and not namespace_path.startswith("/"):
            raise ValueError(f"Network namespace_path must be an absolute path, got '{namespace_path}'")
        if mtu <= 0:
            raise ValueError(f"MTU must be positive, got {mtu}")

        self.host_net = bool(host_net)
        self.namespace_path = namespace_path
        self.enable_loopback = bool(enable_loopback)
        self.mtu = int(mtu)

    def to_oci(self) -> Optional[Dict[str, Any]]:
        """Serializes network namespace configuration for OCI linux.namespaces, or None for host networking."""
        if self.host_net:
            return None
        ns: Dict[str, Any] = {"type": "network"}
        if self.namespace_path is not None:
            ns["path"] = self.namespace_path
        return ns

    def render_unshare_flags(self) -> List[str]:
        """Builds unshare CLI flags matching this network namespace configuration."""
        if self.host_net or self.namespace_path is not None:
            return []
        return ["--net"]
