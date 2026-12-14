# Building a Linux Container Runtime & OCI Image Puller from Scratch

This guide explains how **Boxcar** implements Docker-style container isolation, OCI Runtime Spec configuration, and Docker Registry v2 image pulling using pure Python (`zero external dependencies`).

---

## Container Execution Architecture

```mermaid
flowchart LR
    A["CLI: boxcar pull alpine"] --> B["Docker Registry v2 Bearer Auth"]
    B --> C["Manifest Fetch + Gzip Layer Blobs (.tar.gz)"]
    C --> D["Layered RootFS Extraction"]
    D --> E["Isolation Specs (Namespaces, Cgroups v2, Seccomp, Capabilities)"]
    E --> F["preexec_fn: setsid + setrlimit + chroot + execve"]
```

---

## Step 1: Docker Registry v2 Client (`boxcar/registry.py`)

When you run `boxcar pull alpine`:
1. **`_get_auth_token()`** requests an anonymous pull bearer token from `https://auth.docker.io/token` scoped to `repository:library/alpine:pull`.
2. **`pull_image()`** fetches the OCI/Docker image manifest from `https://registry-1.docker.io/v2/...`, resolves layer digests (`.tar.gz` blobs), streams each compressed layer, and extracts them into the local image rootfs via `ImageStore` (`boxcar/storage.py`).

---

## Step 2: Process Isolation & Sandbox (`boxcar/runtime.py`)

Before `exec` replaces the child process in `ContainerRunner.run()`, `preexec_fn()` configures kernel boundaries:
- **`os.setsid()`**: creates a new session and process group so the container is detached from the host terminal.
- **`resource.setrlimit()`**: enforces address-space memory limits (`RLIMIT_AS`) and CPU runtime caps (`RLIMIT_CPU`).
- **`os.chroot(self.rootfs)`**: isolates filesystem visibility to the pulled image rootfs (when running with root / `CAP_SYS_CHROOT`).
- **Environment Sanitization**: resets `PATH`, `HOME`, `CONTAINER=boxcar`, and injects user `-e KEY=VAL` variables.

---

## Step 3: OCI Runtime Spec & Linux Kernel Subsystems

Boxcar models full Linux container security and cgroup v2 specifications in modular Python classes:

| Subsystem | Module | Kernel / OCI Target |
| :--- | :--- | :--- |
| **User Namespaces** | `boxcar/userns.py` | Rootless UID/GID mappings (`linux.uidMappings`, `gidMappings`) |
| **Linux Capabilities** | `boxcar/capabilities.py` | Bounding / permitted / effective capability sets (`CAP_NET_BIND_SERVICE`, etc.) |
| **Seccomp Syscalls** | `boxcar/seccomp.py` | Default-deny syscall allowlists (`linux.seccomp`) |
| **AppArmor MAC** | `boxcar/apparmor.py` | Profile rules & confinement modes (`process.apparmorProfile`) |
| **Resource Limits** | `boxcar/rlimits.py` | POSIX `RLIMIT_NOFILE`, `RLIMIT_NPROC`, `RLIMIT_CORE` (`process.rlimits`) |
| **CPU & Memory** | `boxcar/cpu.py`, `boxcar/memory.py`, `boxcar/oom.py` | Cgroup v2 `cpu.max`, `memory.max`, and OOM score adjustments |
| **PIDs, Devices & I/O** | `boxcar/pids.py`, `boxcar/devices.py`, `boxcar/blkio.py`, `boxcar/hugetlb.py` | Fork-bomb prevention (`pids.max`), device whitelisting, `io.max`, and `hugetlb.<size>.max` |
| **Networking & Mounts** | `boxcar/network.py`, `boxcar/mount.py`, `boxcar/sysctl.py` | Veth pair network setup, volume bind mounts, and kernel `sysctl` tuning |

---

## Try It Yourself

Run the full 77-test isolation & runtime suite locally:

```bash
python3 -m unittest discover -s tests -v
```
