# AgenticOS — Boot Architecture Specification

**Document Identifier**: AOS-DOC-BOOT-REV4  
**Revision**: Revision 4.0 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 14, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Change Summary**: Revision 4.0 final architecture corrections incorporating Linux initramfs `switch_root` root transitions, `systemd-boot` filename-encoded attempt counters (`+N`), 60s hardware watchdog coordination, explicit dm-verity device-mapper table construction, and complete Secure Boot trust chains.

---

## 1. Overview & Architectural Invariants

AgenticOS boots as a **Python-native, UKI-centric, immutable Linux operating environment**.

### Core Boot Invariants:
1. **Self-Contained Stage 0 Core** [`UPSTREAM-SUPPORTED`]: System boot and emergency recovery are 100% self-contained in the UKI binary (`agenticos-core.efi`) and do not depend on external package repositories, operational rootfs integrity, or network connectivity.
2. **Authenticated Root-of-Trust** [`UPSTREAM-SUPPORTED`]: The dm-verity root hash is embedded directly into the signed `.cmdline` section of the UKI PE executable, binding kernel, initramfs, and rootfs verification to the UEFI Secure Boot signature.
3. **Clean Process Ownership Handoff via `switch_root`** [`UPSTREAM-SUPPORTED` / `PROPOSED`]: Early boot initialization is executed by `agenticos-boot-stub` (a minimal static C/Rust binary). After verifying rootfs and mounting OverlayFS, `agenticos-boot-stub` uses `switch_root` to replace itself cleanly with `agenticos-sysd` as permanent PID 1.

---

## 2. Process Ownership & Root Transition (`switch_root`)

AgenticOS formally adopts **Option A (Native Bootstrap Execve Replacement Model via `switch_root`)**:

```
[ Stage 0: agenticos-boot-stub (PID 1 in initramfs) ]
  ├── 1. Mounts /proc, /sys, /dev
  ├── 2. Reads & verifies dm-verity root hash from signed .cmdline
  ├── 3. Constructs dm-verity table & mounts EROFS ro rootfs to /sysroot
  ├── 4. Mounts OverlayFS upper layer (/dev/disk/by-label/AOS-STATE)
  └── 5. Calls switch_root("/sysroot", "/usr/bin/agenticos-sysd")
            │  (Unlinks initramfs files, mounts /sysroot to /, chroots, calls execve)
            ▼
[ Stage 1: agenticos-sysd (Permanent PID 1) ]
  ├── Inherits PID 1 and handles all POSIX signals (SIGCHLD, SIGTERM)
  ├── Arms 60-second hardware watchdog (/dev/watchdog)
  ├── Launches system services & verifies readiness
  └── Sends sd_notify readiness signal & systemd-bless-boot removes +N try suffix
```

### Upstream `switch_root` Technical Justification:
- Under Linux kernel rules, `pivot_root(2)` is **not supported on `tmpfs`/`ramfs` initramfs** and returns `EINVAL`. `switch_root` is the mandatory upstream Linux initramfs transition mechanism.
- `switch_root` recursively unlinks initramfs contents to free RAM, moves `/sysroot` to `/`, `chroot`s to `/`, and calls `execve("/usr/bin/agenticos-sysd", ...)` to replace `agenticos-boot-stub` with `agenticos-sysd` as permanent PID 1.
- **Failure Fallback**: If `execve()` fails, `switch_root` logs `FATAL: execve(/usr/bin/agenticos-sysd) failed` to `/dev/console` and drops into the Stage 0 emergency recovery shell (`/bin/sh`).

---

## 3. Secure Boot & dm-verity End-to-End Trust Chain

$$\text{UEFI Key (PK/KEK/db)} \longrightarrow \text{Secure Boot PE Signature} \longrightarrow \text{agenticos-core.efi} \longrightarrow \text{Signed .cmdline (dm-verity Root Hash)} \longrightarrow \text{dm-verity Target Activation} \longrightarrow \text{EROFS RootFS} \longrightarrow \text{Stage 1 Activation}$$

### Explicit dm-verity Table Parameters [`UPSTREAM-SUPPORTED`]:
`boot.py` / `agenticos-boot-stub` reads the authenticated dm-verity root hash string from the signed `.cmdline` section and constructs the kernel device-mapper table via `veritysetup` / kernel `DM_DEV_CREATE` ioctl:
```text
0 <num_sectors> verity 1 /dev/disk/by-label/AOS-ROOT /dev/disk/by-label/AOS-HASH 4096 4096 <num_blocks> 1 sha256 <root_hash> <salt>
```
Mounts `/dev/mapper/rootfs` as read-only EROFS. Verification failure (corrupted block) returns `EIO`, triggering fallback to Stage 0 emergency recovery shell.

---

## 4. Boot Selection, Watchdog, & Generation Rollback Protocol

```
1. UEFI Firmware / Boot Manager (systemd-boot)
   ├── Inspects BLS Type #1 entries on ESP: `agenticos-gen-N+3.efi` (+3 tries remaining)
   ├── Renames entry file to `agenticos-gen-N+2.efi` (Decrements attempt counter on entry)
   └── Executes `agenticos-gen-N+2.efi`

2. Stage 0 UKI Execution
   └── Boots Linux Kernel + initramfs (agenticos-boot-stub)

3. Stage 1 Service Handoff & Watchdog Timer
   ├── agenticos-boot-stub mounts rootfs, executes switch_root -> agenticos-sysd (PID 1)
   ├── Hardware Watchdog (/dev/watchdog) armed for 60 seconds
   └── Stage 1 initialization begins

4. Readiness Confirmation (Success Path)
   ├── agenticos-sysd verifies critical services and sends readiness signal (sd_notify)
   ├── Hardware Watchdog disarmed / petted by watchdog daemon
   └── systemd-bless-boot renames entry to `agenticos-gen-N.efi` (Marked GOOD!)

5. Failed Boot & Fallback Detection (Failure Paths)
   ├── Path 5a (Software Timeout): If 60s passes without readiness confirmation, sysd issues reboot
   └── Path 5b (Hardware Watchdog Reset): If system hangs, Hardware Watchdog fires at 60s, triggering hard reset
   └── On Next Reboot: systemd-boot skips entries with `+0` tries, booting `gen-N-1.efi`!

6. NVRAM Write Failure Fallback (Corrupted / Read-Only EFI NVRAM)
   └── File-based boot counter on ESP (/EFI/agenticos/loader/entries/).
```
