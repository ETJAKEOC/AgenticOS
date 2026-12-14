# AgenticOS — Boot Architecture Specification

**Document Identifier**: AOS-DOC-BOOT-REV3  
**Revision**: Revision 3.2 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 14, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Change Summary**: Revision 3.2 final architecture corrections incorporating PID 1 Option A (`execve()` handoff model), systemd-boot EFI variable boot counting (`tries-left=3`), hardware watchdog coordination, NVRAM write failure fallback, and complete Secure Boot dm-verity trust chain.

---

## 1. Overview & Architectural Invariants

AgenticOS boots as a **Python-native, UKI-centric, immutable Linux operating environment**.

### Core Boot Invariants:
1. **Self-Contained Stage 0 Core** [`UPSTREAM-SUPPORTED`]: System boot and emergency recovery are 100% self-contained in the UKI binary (`agenticos-core.efi`) and do not depend on external package repositories, operational rootfs integrity, or network connectivity.
2. **Authenticated Root-of-Trust** [`UPSTREAM-SUPPORTED`]: The dm-verity root hash is embedded directly into the signed `.cmdline` section of the UKI PE executable, binding kernel, initramfs, and rootfs verification to the UEFI Secure Boot signature.
3. **Clean Process Ownership Handoff** [`PROPOSED`]: Early boot initialization is executed by `agenticos-boot-stub` (a minimal static C/Rust binary). After verifying rootfs and mounting OverlayFS, `agenticos-boot-stub` uses `execve()` to replace itself cleanly with `agenticos-sysd` as permanent PID 1.

---

## 2. Process Ownership & PID 1 Handoff (Option A Selection)

AgenticOS formally adopts **Option A (Native Bootstrap Execve Replacement Model)** for process ownership:

```
[ Stage 0: agenticos-boot-stub (PID 1) ]
  ├── 1. Mounts /proc, /sys, /dev
  ├── 2. Reads & verifies dm-verity root hash from signed .cmdline
  ├── 3. Mounts EROFS ro rootfs to /sysroot & OverlayFS upper layer
  ├── 4. Executes pivot_root()
  └── 5. Calls execve("/usr/bin/agenticos-sysd", ...)
            │
            ▼ (Clean Execve Process Replacement)
[ Stage 1: agenticos-sysd (Permanent PID 1) ]
  ├── Inherits PID 1 and handles all POSIX signals (SIGCHLD, SIGTERM)
  ├── Arms 60-second hardware watchdog (/dev/watchdog)
  ├── Launches system services & verifies readiness
  └── Sends sd_notify readiness signal & resets EFI tries counter
```

### Rationale for Option A Selection:
- **Clean Process Hierarchy**: Eliminates dual-supervisor complexity. Stage 0 memory is completely reclaimed by the kernel after `execve()`.
- **Standard Linux Practice**: Aligns with established Linux initramfs handoff semantics (dracut / systemd handoff).
- **Crash Recovery**: If `agenticos-sysd` crashes during boot before readiness confirmation, the hardware watchdog fires at 60s, resetting the machine and triggering automatic boot-counter rollback.

---

## 3. Secure Boot & dm-verity End-to-End Trust Chain

$$\text{UEFI Key (PK/KEK/db)} \longrightarrow \text{Secure Boot PE Signature} \longrightarrow \text{agenticos-core.efi} \longrightarrow \text{Signed .cmdline (dm-verity Root Hash)} \longrightarrow \text{dm-verity Driver} \longrightarrow \text{EROFS RootFS} \longrightarrow \text{Stage 1 Activation}$$

```
+-----------------------------------------------------------------------------------+
|                        Secure Boot & dm-verity Trust Chain                        |
|                                                                                   |
|  1. Hardware / UEFI Firmware (PK / KEK / db Keyring)                              |
|     │                                                                             |
|     ▼ (Verifies PE Authenticode Signature)                                        |
|  2. agenticos-core.efi (Signed Unified Kernel Image)                              |
|     ├── .stub   (systemd-stub / EFI stub code)                                   |
|     ├── .linux  (Linux kernel vmlinuz)                                           |
|     ├── .initrd (Embedded initramfs + agenticos-boot-stub)                        |
|     └── .cmdline (HARDCODED & SIGNED Command Line + dm-verity Root Hash)          |
|     │                                                                             |
|     ▼ (Kernel dm-verity driver mounts ro rootfs using signed root hash)          |
|  3. dm-verity Verified Block Device (/dev/mapper/rootfs)                          |
|     │                                                                             |
|     ▼ (Mounts read-only EROFS image)                                              |
|  4. Immutable EROFS Root Filesystem (/usr, /lib, /bin)                            |
|     │                                                                             |
|     ▼ (Executes pivot_root and Stage 1 activation via execve)                     |
|  5. Stage 1 Activation (agenticos-sysd as PID 1)                                  |
+-----------------------------------------------------------------------------------+
```

### Attack Vector Countermeasures:
1. **UKI Substitution**: Blocked by UEFI Secure Boot signature check. Unsigned or modified UKI binaries fail firmware verification.
2. **Command-Line Override**: Blocked by embedding `.cmdline` directly inside the signed UKI PE executable. External command line overrides are forbidden in UKI production builds.
3. **RootFS Image Tampering**: Blocked by dm-verity kernel driver. Any altered block on disk violates the Merkle tree hash comparison against the authenticated root hash, returning I/O error (`EIO`).
4. **Root Hash Spoofing**: Blocked because the root hash is embedded inside the signed `.cmdline` section of the UKI PE binary. Replacing the hash on disk requires re-signing the UKI with the private UEFI signing key.

---

## 4. Boot Selection, Watchdog, & Generation Rollback Protocol

```
1. UEFI Firmware / Boot Manager (systemd-boot)
   ├── Reads EFI Variable `AgenticOSBootTries` (default: 3)
   ├── If `AgenticOSBootTries > 0`: Selects `agenticos-core-gen-N.efi` (Active Generation)
   └── If `AgenticOSBootTries == 0`: Falls back to `agenticos-core-gen-N-1.efi` (Previous Generation)

2. Stage 0 UKI Execution
   ├── Decrements `AgenticOSBootTries` counter (e.g. 3 -> 2) in EFI NVRAM via efivarfs
   └── Boots Linux Kernel + initramfs (agenticos-boot-stub)

3. Stage 1 Service Handoff & Watchdog Timer
   ├── agenticos-boot-stub mounts rootfs, executes pivot_root, calls execve() -> agenticos-sysd
   ├── Hardware Watchdog (/dev/watchdog) armed for 60 seconds
   └── Stage 1 initialization begins

4. Readiness Confirmation (Success Path)
   ├── agenticos-sysd verifies critical services and sends readiness signal (sd_notify)
   ├── Hardware Watchdog disarmed / petted by watchdog daemon
   └── EFI Variable `AgenticOSBootTries` reset back to 3 (Successful Boot Confirmed!)

5. Failed Boot & Fallback Detection (Failure Paths)
   ├── Path 5a (Software Timeout): If 60s passes without readiness confirmation, sysd issues reboot
   └── Path 5b (Hardware Watchdog Reset): If system hangs, Hardware Watchdog fires at 60s, triggering hard reset
   └── On Next Reboot: systemd-boot sees `AgenticOSBootTries == 2` (or 0) and boots `gen-N-1.efi`!

6. NVRAM Write Failure Fallback (Corrupted / Read-Only EFI NVRAM)
   └── If EFI NVRAM writes fail (e.g. broken SPI flash), system falls back to a file-based boot counter on the ESP (/EFI/agenticos/boot_counter.json) or read-only failsafe boot mode.
```
