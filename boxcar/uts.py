"""
UTS Namespace Subsystem for Boxcar.
Manages container hostname and NIS domainname isolation complying with
OCI Runtime Specification hostname and linux.namespaces (uts) entries.
"""

from __future__ import annotations
import re
from typing import Any, Dict, Optional


_HOSTNAME_LABEL_RE = re.compile(r"^[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?$")


def validate_hostname(hostname: str) -> str:
    """Validates an RFC 1123 container hostname (1..64 chars)."""
    if not hostname or len(hostname) > 64:
        raise ValueError(f"Hostname length must be in [1, 64], got '{hostname}'")
    for label in hostname.split("."):
        if not _HOSTNAME_LABEL_RE.fullmatch(label):
            raise ValueError(f"Invalid hostname label '{label}' in '{hostname}'")
    return hostname


class UTSNamespaceSpec:
    """Manages UTS namespace hostname/domainname configuration and OCI export."""

    def __init__(self, hostname: str = "boxcar-container", domainname: Optional[str] = None) -> None:
        self.hostname = validate_hostname(hostname)
        self.domainname = validate_hostname(domainname) if domainname is not None else None

    def set_hostname(self, hostname: str) -> None:
        self.hostname = validate_hostname(hostname)

    def render_etc_hosts(self) -> str:
        """Generates minimal container /etc/hosts content mapping localhost and hostname."""
        fqdn = f"{self.hostname}.{self.domainname} {self.hostname}" if self.domainname else self.hostname
        return f"127.0.0.1\tlocalhost\n127.0.1.1\t{fqdn}\n::1\tlocalhost ip6-localhost ip6-loopback\n"

    def to_oci(self) -> Dict[str, Any]:
        """Serializes UTS configuration to OCI Runtime Spec fields."""
        oci: Dict[str, Any] = {
            "hostname": self.hostname,
            "namespace": {"type": "uts"},
        }
        if self.domainname is not None:
            oci["domainname"] = self.domainname
        return oci
