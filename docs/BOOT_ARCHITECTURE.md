# AgenticOS — Boot Architecture Specification

**Document Identifier**: AOS-DOC-BOOT-REV3  
**Revision**: Revision 3.1 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 14, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Change Summary**: Revision 3.1 technical remediation incorporating Devin audit findings (B1–B11 failure contracts): PID 1 stub wrapper handoff contract, dm-verity root-of-trust, OverlayFS upper layer fallback, boot-attempt tries counter (`tries-left=3`), and empirical benchmark gates for EROFS.

---

## 1. Overview & Architectural Invariants

AgenticOS boots as a **Python-native, UKI-centric, immutable Linux operating environment**.

### Core Boot Invariants:
1. **Self-Contained Stage 0 Core**: System boot and emergency recovery are 100% self-contained in the UKI binary (`agenticos-core.efi`) and do not depend on external package repositories, operational rootfs integrity, or network connectivity.
2. **Authenticated Root-of-Trust**: The dm-verity root hash is embedded directly into the signed `.cmdline` section of the UKI PE executable, binding kernel, initramfs, and rootfs verification to the UEFI Secure Boot signature.
3. **PID 1 Wrapper Permanence**: `agenticos-boot-stub` (a minimal static C/Rust binary) executes as PID 1 throughout system uptime, trapping kernel signals (`SIGCHLD`, `SIGTERM`), managing process reaping, and executing Python initialization scripts (`boot.py`) as child processes to prevent kernel panics on Python exceptions.

---

## 2. UKI Section Alignment & PE Structure

A Unified Kernel Image (UKI) is a single UEFI PE executable (`agenticos-core.efi`) packaging:
* `.stub`: `systemd-stub` / EFI stub entrypoint code.
* `.linux`: Linux kernel executable (`vmlinuz`).
* `.initrd`: Embedded initramfs archive containing static `agenticos-boot-stub` & static Python 3 runtime.
* `.cmdline`: **Signed kernel command line** containing built-in boot parameters and dm-verity root hash.
* `.osrel`: Operating system release identity metadata (`os-release`).

*Clarification*: UKI is a packaging container. Compiler LTO/PGO optimizations apply to constituent binaries (`vmlinuz`, native initramfs executables) *before* assembly into the `.efi` PE container.

---

## 3. Explicit Boot & Recovery Contracts

### Contract 1: PID 1 Handoff & Process Supervision
- `agenticos-boot-stub` executes as `/init` (PID 1).
- It mounts `/proc`, `/sys`, `/dev`, sets up non-blocking `signalfd` signal delivery, and executes `boot.py` via `fork()` + `waitpid()`.
- `agenticos-boot-stub` **remains permanent PID 1 supervisor** throughout uptime. If `boot.py` or Stage 1 `agenticos-sysd` crashes, the stub traps the failure, logs to serial console, and enters Stage 0 emergency recovery without triggering a kernel panic.

### Contract 2: dm-verity Root-of-Trust Binding
- The dm-verity root hash is embedded inside the signed `.cmdline` section of `agenticos-core.efi`.
- Because the entire PE binary is signed by the UEFI Secure Boot key, the dm-verity root hash is authenticated at UEFI boot time. An attacker who modifies the rootfs image or hash tree on disk cannot forge the signed `.cmdline` root hash.

### Contract 3: OverlayFS Upper-Layer Contract & Fallback
- The persistent upper directory lives on a dedicated storage partition (`/dev/disk/by-label/AOS-STATE`).
- EROFS read-only rootfs (`/usr`, `/lib`, `/bin`) acts as lower layer.
- If the upper layer is missing, damaged, or unmountable, `boot.py` automatically mounts an in-memory `tmpfs` upper layer, allowing Stage 0/1 to boot into a read-only recovery state.

### Contract 4: Boot Attempt Counter & Automatic Rollback
- Implements `systemd-boot` / EFI variable boot counting (`tries-left=3`).
- Stage 1 `agenticos-sysd` must issue a successful readiness heartbeat to `/sys/fs/cgroup/agenticos` within 60 seconds of boot.
- If Stage 1 fails or panics before heartbeat confirmation, the hardware watchdog or bootloader decrements `tries-left`. When `tries-left == 0`, the bootloader automatically rolls back to `gen-N-1.erofs`.

### Contract 5: EROFS Benchmark Gate
- Universal percentage performance claims are removed.
- Milestone M0-B / M2 establishes a benchmark gate comparing EROFS (LZ4 vs uncompressed), SquashFS, and ext4 on the target hardware under real IOPS workloads before finalizing ADR-0013.

---

## 4. Summary Boot Flow Diagram

```
[ UEFI Firmware ] ──(Verifies Secure Boot Signature)──> [ agenticos-core.efi ]
                                                               │
[ Stage 0 Core ]  <──(Executes .stub & vmlinuz)────────────────┘
       │
       ├──> agenticos-boot-stub (PID 1 Wrapper)
       │         │
       │         └──> forks boot.py (Verifies dm-verity root hash from signed .cmdline)
       │                   │
       │                   ├──> Mounts EROFS ro rootfs to /sysroot
       │                   ├──> Mounts OverlayFS upper layer (/dev/disk/by-label/AOS-STATE)
       │                   └──> Handoff to Stage 1 agenticos-sysd (60s heartbeat timer)
       │                                 │
       │                           [ Heartbeat OK ] ──> Reset tries-left = 3
       │                           [ Heartbeat Fail ] ──> Fallback to gen-N-1.erofs
```
