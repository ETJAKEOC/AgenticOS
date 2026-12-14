# AgenticOS Phase 2 — Revision 4 Final Architecture Changelog

**Document Identifier**: AOS-DOC-PHASE2-CHANGELOG-REV4  
**Revision**: Revision 4.0 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 14, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Base Commit**: `7cf8c64` | **Revision 3 Commit**: `2a5de45`  

---

## 1. Executive Summary

This changelog records the targeted architectural corrections performed during **Phase 2 Revision 4**. It reconciles the independent audits by **Codex** (`DOCS/C/AOS_INDEPENDENT_AUDIT_2026-12-12.md`) and **Devin** (`AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md`), correcting initramfs root transition mechanics (`switch_root`), systemd-boot filename-encoded attempt counters (`+N`), 60s hardware watchdog coordination, dm-verity device-mapper table construction, isolated key custody (`agenticos-signer`), and 7-tier evidence taxonomy alignment.

---

## 2. Itemized Revision 4 Technical Correction Log

### Correction 1: Initramfs Root Handoff (`switch_root` vs `pivot_root`)
* **Original Claim**: Proposed `pivot_root` on initramfs during Stage 0 boot.
* **Upstream Technical Fact**: Under Linux kernel rules, `pivot_root(2)` is **not supported on `tmpfs`/`ramfs` initramfs** and returns `EINVAL`.
* **Revision 4 Correction**: Replaced `pivot_root` with **`switch_root`** (`util-linux` / Busybox `switch_root`). `agenticos-boot-stub` executes Stage 0 setup, mounts rootfs to `/sysroot`, and calls `switch_root("/sysroot", "/usr/bin/agenticos-sysd")`. `switch_root` unlinks initramfs files, mounts `/sysroot` to `/`, `chroot`s, and calls `execve()` to replace `agenticos-boot-stub` with `agenticos-sysd` as permanent PID 1.
* **Failure Fallback**: If `execve()` fails, `switch_root` / `agenticos-boot-stub` catches `errno`, logs `FATAL: execve(/usr/bin/agenticos-sysd) failed` to `/dev/console`, and drops into the Stage 0 emergency recovery shell (`/bin/sh`).
* **Classification**: `UPSTREAM-SUPPORTED` (Linux `switch_root` semantics) / `PROPOSED` (AgenticOS handoff contract).
* **Affected Files**: [`docs/BOOT_ARCHITECTURE.md`](../BOOT_ARCHITECTURE.md), [`docs/AGENTICOS_ARCHITECTURE_SPEC.md`](../AGENTICOS_ARCHITECTURE_SPEC.md).

---

### Correction 2: Boot Selection, Attempt Counting & Watchdog Protocol
* **Original Claim**: Asserted a custom `AgenticOSBootTries` EFI variable protocol.
* **Upstream Technical Fact**: Upstream `systemd-boot` implements boot attempt counting via **filename-encoded attempt counters** (BLS Type #1 / Type #2 entries, e.g. `agenticos-gen-N+3.efi` where `+3` is remaining tries).
* **Revision 4 Correction**: Formally specified the upstream `systemd-boot` filename counter protocol:
  1. `systemd-boot` selects entry `agenticos-gen-N+3.efi`.
  2. On boot execution, `systemd-boot` renames entry file to decrement try budget (`+3` $\rightarrow$ `+2`).
  3. `agenticos-sysd` arms 60-second hardware watchdog (`/dev/watchdog`).
  4. Upon successful initialization, `agenticos-sysd` / `systemd-bless-boot.service` renames entry file to remove `+N` suffix, marking generation **GOOD**.
  5. Failed boot: software timeout or 60s hardware watchdog reset causes reboot. On next boot, `systemd-boot` skips entries with `+0` tries, automatically falling back to `agenticos-gen-N-1.efi`.
  6. NVRAM write failure fallback: File-based boot counter on ESP (`/EFI/agenticos/loader/entries/`).
* **Classification**: `UPSTREAM-SUPPORTED` (`systemd-boot` filename counter) / `PROPOSED` (AgenticOS watchdog integration).
* **Affected Files**: [`docs/BOOT_ARCHITECTURE.md`](../BOOT_ARCHITECTURE.md), [`docs/DEVELOPMENT_ROADMAP.md`](../DEVELOPMENT_ROADMAP.md).

---

### Correction 3: Authenticated dm-verity Table Construction
* **Original Claim**: Asserted dm-verity verification without specifying table construction or parameters.
* **Revision 4 Correction**: Specified explicit device-mapper verity table construction:
  ```text
  0 <num_sectors> verity 1 /dev/disk/by-label/AOS-ROOT /dev/disk/by-label/AOS-HASH 4096 4096 <num_blocks> 1 sha256 <root_hash> <salt>
  ```
  - Root hash string is read from signed `.cmdline` section of `agenticos-core.efi` UKI PE binary.
  - Verification failure (corrupted disk block) returns `EIO`, triggering immediate fallback to Stage 0 emergency shell.
* **Classification**: `UPSTREAM-SUPPORTED` (Linux `dm-verity` driver).
* **Affected Files**: [`docs/BOOT_ARCHITECTURE.md`](../BOOT_ARCHITECTURE.md), [`docs/SECURITY_ARCHITECTURE.md`](../SECURITY_ARCHITECTURE.md).

---

### Correction 4: Signing Isolation & Target SLSA Level 3
* **Original Claim**: Claimed SLSA Level 3 compliance as an established property of build manifests.
* **Revision 4 Correction**: Reclassified SLSA Level 3 as a **Target Security Level**. Isolated signing key custody to a dedicated `agenticos-signer` service operating outside build worker and coordinator environments.
* **Classification**: `PROPOSED TARGET` (SLSA L3 target) / `UPSTREAM-SUPPORTED` (in-toto v1.0 attestation format).
* **Affected Files**: [`docs/BUILD_AND_ARTIFACT_ARCHITECTURE.md`](../BUILD_AND_ARTIFACT_ARCHITECTURE.md), [`docs/infrastructure/ENGINEERING_INFRASTRUCTURE_CONTRACTS.md`](../infrastructure/ENGINEERING_INFRASTRUCTURE_CONTRACTS.md).

---

### Correction 5: Builder Identity Placeholder
* **Original Claim**: `builder-x86_64.env.json` used empty-string hash `sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
* **Revision 4 Correction**: Replaced empty string hash with explicit placeholder `"digest": "sha256:PLACEHOLDER_AWAITING_BUILDER_IMAGE_BUILD"`.
* **Classification**: `PROPOSED PLACEHOLDER`.
* **Affected Files**: [`build/environments/builder-x86_64.env.json`](../../build/environments/builder-x86_64.env.json).
