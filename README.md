<div align="center">

# 📦 Boxcar

### Lightweight Linux Container Runtime & OCI Image Puller from Scratch

[![CI](https://github.com/YashrajMiyatra/boxcar/actions/workflows/ci.yml/badge.svg)](https://github.com/YashrajMiyatra/boxcar/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Dependencies](https://img.shields.io/badge/dependencies-zero-success.svg)](https://github.com)
[![Tests](https://img.shields.io/badge/tests-93%20passing-3fb950.svg)](tests/)

*A minimalist container engine inspired by `runc` and Docker, built from first principles using pure Python.*

📖 **[Read the Step-by-Step Guide: How to Build Boxcar from Scratch →](GUIDE.md)**

</div>

---

## 💡 What is Boxcar?

Ever wondered what `docker pull` and `docker run` actually do under the hood?

**Boxcar** implements an OCI container runtime and Docker Hub registry client with **zero external dependencies**:

```mermaid
flowchart LR
    CLI["boxcar pull / run"] --> Registry["Docker Registry v2 Client"]
    Registry --> RootFS["Layered RootFS Unpacker"]
    RootFS --> Sandbox["Cgroups v2 + Seccomp + Capabilities + Rlimits"]
    Sandbox --> Exec["chroot + setsid + execve"]
```

### Core Capabilities
- **OCI & Docker Registry v2 Client**: Exchanges bearer tokens with `auth.docker.io`, parses manifests, and extracts `.tar.gz` layer blobs into root filesystems.
- **Process Sandboxing & Isolation**: Enforces `setsid`, `chroot`, clean environment injection, Linux namespaces (`UserNamespaceSpec`, `UTSNamespaceSpec`, `IPCNamespaceSpec`, `TimeNamespaceSpec`, `PIDNamespaceSpec`, `NetworkNamespaceSpec`), `RootfsPropagationSpec`, `LinuxCapabilitiesSpec`, `SeccompFilterSpec`, and `AppArmorProfileSpec`.
- **Cgroups v2 & POSIX Resource Controllers**: `CPUBandwidthQuota`, `MemoryLimitSpec`, `PIDLimitSpec`, `DeviceCgroupSpec`, `BlkioCgroupSpec` (`io.max`), `HugetlbCgroupSpec` (`hugetlb.<size>.max`), `RlimitsSpec`, and `OOMScoreAdjustSpec`.
- **Container Lifecycle & Healthchecks**: `HealthCheckRunner`, `LifecycleManager`, `VolumeManager`, and `NetworkManager` (`VethPair`).

---

## 🚀 Quickstart

### 1. Pull an Image from Docker Hub
```bash
python3 -m boxcar.cli pull alpine
```

### 2. List Local Images
```bash
python3 -m boxcar.cli images
```

```text
REPOSITORY                TAG          IMAGE ID        SIZE
-----------------------------------------------------------------
alpine                    latest       43c626077c68    7.8 MB
```

### 3. Run Commands in Isolation
```bash
python3 -m boxcar.cli run -m 64 alpine /bin/echo "Hello from Boxcar container!"
```

Pass custom environment variables with `-e / --env`:
```bash
python3 -m boxcar.cli run -e APP_ENV=production -m 64 alpine /bin/sh -c "echo \$APP_ENV"
```

---

## 🧪 Testing

Run the automated test suite (**93 unit tests passing**):

```bash
python3 -m unittest discover -s tests -v
```

---

## 📜 License

MIT License. See [LICENSE](LICENSE) for details.
