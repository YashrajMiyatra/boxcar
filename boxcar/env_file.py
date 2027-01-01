"""
Container `.env` file parser and OCI environment serializer for Boxcar.
Supports comments, optional `export ` prefixes, quoted values, and validation.
"""

from __future__ import annotations
from pathlib import Path
import re
from typing import Dict, List, Mapping


_ENV_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class EnvFileLoader:
    """Parses container .env files and serializes OCI process.env arrays."""

    def __init__(self, strict_keys: bool = True) -> None:
        self.strict_keys = bool(strict_keys)

    def parse(self, content: str) -> Dict[str, str]:
        """Parse .env text into an ordered dictionary of environment variables."""
        env: Dict[str, str] = {}
        for lineno, raw_line in enumerate(content.splitlines(), start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[7:].lstrip()
            if "=" not in line:
                raise ValueError(f"Line {lineno} missing '=' separator: '{raw_line}'")
            key, val = line.split("=", 1)
            key = key.strip()
            if self.strict_keys and not _ENV_KEY_RE.fullmatch(key):
                raise ValueError(f"Invalid environment variable name '{key}' on line {lineno}")
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            env[key] = val
        return env

    def load(self, path: str | Path) -> Dict[str, str]:
        """Read and parse a .env file from disk."""
        text = Path(path).read_text(encoding="utf-8")
        return self.parse(text)

    @staticmethod
    def merge(base: Mapping[str, str], overrides: Mapping[str, str]) -> Dict[str, str]:
        """Merge base environment with override variables."""
        merged = dict(base)
        merged.update(overrides)
        return merged

    @staticmethod
    def render_env_list(mapping: Mapping[str, str]) -> List[str]:
        """Serialize mapping to OCI process.env list ['KEY=VAL', ...]."""
        return [f"{k}={v}" for k, v in mapping.items()]
