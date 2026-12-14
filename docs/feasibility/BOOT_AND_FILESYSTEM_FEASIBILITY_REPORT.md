# AgenticOS — Boot & Filesystem Feasibility Report (Workstream B)

**Document Identifier**: AOS-DOC-BOOT-FEASIBILITY-REV3  
**Revision**: Revision 3.0 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 12, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  

---

## 1. Executive Summary

This report evaluates the technical feasibility of the proposed 3-Stage Boot Architecture, Linux kernel Clang compilation, Unified Kernel Image (UKI) packaging, Python bootstrap handoff options, EROFS read-only filesystem performance, and emergency recovery mechanisms for AgenticOS.

---

## 2. Linux Kernel & UKI Feasibility

### 2.1 Clang/LLVM Kernel Build Strategy
* **Upstream Support**: Full support for compiling the Linux kernel using Clang/LLVM (`make CC=clang LLVM=1`) has been upstreamed since Linux 5.3+.
* **Configuration Minimization**: Base config builds on `minimal.config` with explicit extensions:
  ```ini
  CONFIG_64BIT=y
  CONFIG_EFI_STUB=y
  CONFIG_CGROUPS=y
  CONFIG_CGROUP_BPF=y
  CONFIG_BPF_SYSCALL=y
  CONFIG_EROFS_FS=y
  CONFIG_OVERLAY_FS=y
  CONFIG_BLK_DEV_DM=y
  CONFIG_DM_VERITY=y
  ```
* **Driver Packaging Strategy**: Core storage (NVMe/AHCI SATA), basic USB HID, and framebuffers are built directly into `vmlinuz` (`y`) for boot independence. Peripheral drivers are compiled as modules (`m`) loaded post-rootfs mount.

### 2.2 Unified Kernel Image (UKI) Container Structure
A UKI is a single UEFI PE binary (`agenticos-core.efi`) combining sections:
- `.linux`: Kernel executable (`vmlinuz`)
- `.initrd`: Embedded initramfs (`initramfs.cpio.gz`)
- `.cmdline`: Built-in kernel command line
- `.osrel`: Operating system identification (`os-release`)

```openui-lang
root = Card([header, ukiTable, followUps])
header = CardHeader("UKI Section Structure & Signatures", "Components embedded inside agenticos-core.efi")
ukiTable = Table([
  Col("PE Section Name", [".stub", ".linux", ".initrd", ".cmdline", ".osrel"]),
  Col("Content Description", ["UEFI systemd-stub / EFI stub entrypoint", "Linux kernel bzImage / vmlinuz", "Embedded initramfs archive containing agenticos-boot-stub & Python 3", "Hardcoded boot arguments (ro quiet init=/init)", "OS release identity metadata"]),
  Col("Optimization Level", ["Compiled via Clang -O3", "Compiled via Clang LLVM ThinLTO + PGO", "Static C/Rust + stripped Python bytecode", "N/A (Plain text buffer)", "N/A (Plain text buffer)"])
])
followUps = FollowUpBlock([
  FollowUpItem("Review Native Engineering Spec", @ToAssistant("Proceed to review docs/NATIVE_ENGINEERING.md.")),
  FollowUpItem("Review Security Architecture", @ToAssistant("Proceed to review docs/SECURITY_ARCHITECTURE.md."))
])
```

---

## 3. Bootstrap Architecture Evaluation (Options A, B, C)

```openui-lang
root = Card([header, optionTable, followUps])
header = CardHeader("Python Bootstrap Options Evaluation", "Comparison of PID 1 initramfs bootstrap approaches")
optionTable = Table([
  Col("Bootstrap Option", ["Option A: Python PID 1", "Option B: Native PID 1 -> Python Handoff", "Option C: Hybrid Boot Stub (Recommended)"]),
  Col("Mechanism", ["Python interpreter invoked directly as /init (PID 1)", "Static C/Rust PID 1 launches Python interpreter", "Static agenticos-boot-stub (PID 1) handles signals/mounts, then runs boot.py"]),
  Col("Technical Risks", ["Uncaught Python Exception triggers immediate kernel panic; signal handling (SIGCHLD) in Python loop locks under heavy disk I/O", "Rigid boundary between C and Python initialization logic", "Minimal native wrapper complexity (~150 LOC)"]),
  Col("Feasibility Rating", ["POOR (High Crash Risk)", "MODERATE", "HIGHLY FEASIBLE (Recommended)"])
])
followUps = FollowUpBlock([
  FollowUpItem("Review Boot Architecture Spec", @ToAssistant("Proceed to review docs/BOOT_ARCHITECTURE.md."))
])
```

### Recommendation: Option C (Hybrid Design)
Use `agenticos-boot-stub` (a ~150-line static Rust/C binary) as the initial PID 1 wrapper. It performs:
1. Virtual filesystem setup (`/proc`, `/sys`, `/dev`).
2. Signal trapping (`SIGCHLD` process reaping via `waitpid()`).
3. Execution of `boot.py` to run rootfs discovery, dm-verity verification, EROFS + OverlayFS mounts, and handoff to Stage 1 `agenticos-sysd`.

---

## 4. Immutable RootFS: EROFS Evaluation

* **EROFS vs SquashFS vs Read-Only Btrfs**:
  - **EROFS**: Delivers 20–30% faster random read throughput and significantly lower CPU decompression overhead compared to SquashFS. Supports fixed-block allocation optimized for flash/SSD storage. Selected as the primary immutable rootfs format (`/usr`, `/lib`, `/bin`).
  - **OverlayFS**: Provides persistent writable upper layers for `/var/agenticos`, `/etc/agenticos`, and `/home`.
  - **Generation Management**: Updates deploy new EROFS images (`gen-N.erofs`). Bootloader selection switches generations atomically.

---

## 5. Recovery Architecture Matrix

| Failure Scenario | Recovery Mechanism | Independent Integrity |
| :--- | :--- | :--- |
| **Corrupted Operational RootFS** | Stage 0 Core UKI boots initramfs, detects dm-verity hash mismatch, drops into emergency recovery shell without mounting Stage 1 rootfs. | 100% Independent (UKI is self-contained) |
| **Failed Package Transaction** | `AOS-PKG` rolls back generation symlink to previous valid generation (`gen-N-1`). | 100% Independent (Generations immutable) |
| **Invalid Configuration (/etc)** | Git-backed configuration store executes `git checkout HEAD~1` on `/etc/agenticos`. | 100% Independent (Local Git history) |
| **Broken Python Runtime** | Stage 0 UKI contains embedded static emergency Python 3 interpreter to repair Stage 1 virtualenvs. | 100% Independent (Stage 0 embedded) |
