# AgenticOS Phase 2 — Revision 3 Architecture Remediation Changelog

**Document Identifier**: AOS-DOC-PHASE2-CHANGELOG-REV3  
**Revision**: Revision 3.2 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 14, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Base Commit**: `7cf8c64` | **Revision 2 Commit**: `29b4315`  

---

## 1. Executive Summary

This changelog records the targeted architectural corrections performed during **Phase 2 Revision 3**. It addresses the operator's review feedback on Revision 2, resolving process ownership handoffs, boot attempt counting, watchdog behavior, Secure Boot trust chains, evidence classification, and governance alignment.

---

## 2. Itemized Change Rationale & Evidence Log

### Change 1: PID 1 Ownership and Stage 1 Handoff (Option A Selection)
* **Previous State**: Ambiguous handoff where `agenticos-boot-stub` was described as both permanent supervisor and temporary init.
* **Revision 3 Correction**: Evaluated Option A (`execve()` replacement) vs Option B (permanent supervisor fork). Formally selected **Option A (Native Bootstrap Execve Replacement Model)** as the proposed architecture: `agenticos-boot-stub` performs early boot, verifies rootfs, mounts OverlayFS, executes `pivot_root`, and calls `execve("/usr/bin/agenticos-sysd", ...)` to replace itself cleanly with `agenticos-sysd` as permanent PID 1.
* **Evidence & Rationale**: Option A provides clean POSIX process ownership, frees Stage 0 memory after handoff, eliminates dual supervision friction, and matches standard Linux practice (dracut/systemd handoff).
* **Affected Document**: [`docs/BOOT_ARCHITECTURE.md`](../BOOT_ARCHITECTURE.md).

---

### Change 2: Reconciled Boot Selection, Watchdog, and Generation Rollback
* **Previous State**: Loosely asserted that watchdog resets automatically decrement boot counters.
* **Revision 3 Correction**: Defined explicit 6-step coordination protocol:
  1. Boot manager (`systemd-boot`) reads EFI variable `AgenticOSBootTries` (default: 3).
  2. Stage 0 UKI decrements `AgenticOSBootTries` in EFI NVRAM via `efivarfs`.
  3. Stage 1 service manager arms 60-second hardware watchdog (`/dev/watchdog`).
  4. Upon successful initialization, Stage 1 sends `sd_notify` readiness signal, disarms watchdog, and resets `AgenticOSBootTries` back to 3.
  5. Failed boot detection: software timeout or hardware watchdog reset causes reboot. On next boot, `systemd-boot` sees `AgenticOSBootTries == 2` (or 0) and boots `gen-N-1.efi`.
  6. NVRAM write failure fallback: File-based boot counter on ESP (`/EFI/agenticos/boot_counter.json`).
* **Evidence & Rationale**: Reconciles software readiness timeouts with hardware watchdog resets.
* **Affected Document**: [`docs/BOOT_ARCHITECTURE.md`](../BOOT_ARCHITECTURE.md).

---

### Change 3: Secure Boot & dm-verity End-to-End Trust Chain
* **Previous State**: dm-verity root hash storage and authentication were underspecified.
* **Revision 3 Correction**: Formally specified the complete trust chain:
  $$\text{UEFI Key} \longrightarrow \text{Secure Boot PE Signature} \longrightarrow \text{agenticos-core.efi} \longrightarrow \text{Signed .cmdline (dm-verity Root Hash)} \longrightarrow \text{dm-verity Driver} \longrightarrow \text{EROFS RootFS} \longrightarrow \text{Stage 1 Activation}$$
  - Detailed threat analysis for UKI substitution, command-line override, rootfs image tampering, and root hash spoofing.
  - Specified key custody: Signing keys live in isolated `agenticos-signer` service outside worker/coordinator domain.
* **Evidence & Rationale**: Authenticates the dm-verity root hash via the UEFI Secure Boot signature on the UKI PE binary.
* **Affected Document**: [`docs/BOOT_ARCHITECTURE.md`](../BOOT_ARCHITECTURE.md), [`docs/SECURITY_ARCHITECTURE.md`](../SECURITY_ARCHITECTURE.md).

---

### Change 4: Standardized 7-Tier Evidence Taxonomy
* **Previous State**: Inconsistent evidence labeling across documents.
* **Revision 3 Correction**: Reclassified all major technical statements under 7 strict evidence tiers:
  1. `UPSTREAM-SUPPORTED` (Directly supported by upstream code/docs)
  2. `INDEPENDENTLY-VERIFIED` (Verified by independent audit)
  3. `EXPERIMENTALLY-DEMONSTRATED` (Empirically measured on host)
  4. `PROPOSED` (Architectural proposal awaiting validation)
  5. `UNVERIFIED` (Plausible claim needing measurement)
  6. `DEFERRED` (Postponed to future phases)
  7. `REJECTED` (Explicitly discarded choice)
* **Evidence & Rationale**: Eliminates confusion between theoretical capabilities and empirically demonstrated features.
* **Affected Document**: All canonical specifications in `docs/`.

---

### Change 5: Licensing & Governance Alignment
* **Previous State**: Minor residual references to licensing uncertainty in legacy draft files.
* **Revision 3 Correction**: Re-confirmed **GNU AGPLv3 (`AGPL-3.0-or-later`)** as the official project license across all documentation files and header blocks.
* **Evidence & Rationale**: Matches operator decision and root [`LICENSE`](../../LICENSE) file.
* **Affected Document**: [`docs/governance/LICENSE_STATUS.md`](../governance/LICENSE_STATUS.md), [`docs/ARCHITECTURE_DECISIONS.md`](../ARCHITECTURE_DECISIONS.md).
