# AgenticOS — Distributed CI/CD & Artifact Architecture

**Document Identifier**: AOS-DOC-BUILD-REV3  
**Revision**: Revision 3.1 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 14, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Change Summary**: Revision 3.1 technical remediation incorporating Devin audit findings (§7): reclassifying SLSA Level 3 as a Target Security Level, isolating key custody to `agenticos-signer`, and correcting placeholder container digests.

---

## 1. Build Philosophy & TKT Precedent

AgenticOS adopts the containerized build philosophy proven in our in-house TKT kernel workflow:
1. **Hermetic Containerized Builders**: All compilation, image assembly, and package generation occur inside versioned, reproducible OCI container images (`agenticos-builder:vX.Y.Z`).
2. **Offloaded CI Compilation**: Developers and AI agents delegate heavy compilation tasks (kernel builds, EROFS image generation, Clang PGO passes) to external CI runners (GitHub Actions, GitLab CI, or self-hosted build nodes).
3. **Independent Artifact Publication**: Build outputs are published to external, publicly accessible registries (GitHub Releases, OCI Registries, static HTTP mirrors) rather than remaining trapped inside ephemeral CI runner logs.

---

## 2. Distributed CI/CD Pipeline Architecture

```
+-----------------------------------------------------------------------------------+
|                        AgenticOS Build Pipeline Architecture                      |
|                                                                                   |
|  +-----------------------------------------------------------------------------+  |
|  |                  Stage 1: Versioned Builder Containers                      |  |
|  |  - ghcr.io/agenticos/builder-x86_64:v1.0 (Ubuntu 26.04 + Clang 19 + uv)     |  |
|  |  - ghcr.io/agenticos/builder-arm64:v1.0  (Cross-compilation toolchain)      |  |
|  +-------------------------------------+---------------------------------------+  |
|                                        |                                          |
|  +-------------------------------------v---------------------------------------+  |
|  |                  Stage 2: Modular Pipeline Targets                          |  |
|  |  - Linux Kernel & UKI Builder   --> produce agenticos-core.efi                 |  |
|  |  - EROFS RootFS Builder         --> produce rootfs-gen-N.erofs                 |  |
|  |  - AOS-PKG & Wheel Builder      --> produce AOS-PY & AOS-NATIVE packages      |  |
|  +-------------------------------------+---------------------------------------+  |
|                                        |                                          |
|  +-------------------------------------v---------------------------------------+  |
|  |                  Stage 3: Isolated Signing Service (agenticos-signer)      |  |
|  |  - Verifies build provenance & checksums outside worker/coordinator domain   |  |
|  |  - Applies Authenticode PE signatures to UKI & in-toto provenance statements  |  |
|  +-------------------------------------+---------------------------------------+  |
|                                        |                                          |
|  +-------------------------------------v---------------------------------------+  |
|  |                  Stage 4: Consumer & Agent Access                           |  |
|  |  - AI Agents (Gemini, Codex, Devin): Download, inspect manifests & reproduce   |  |
|  |  - End Users & Conventional Linux Distros: Download packages & images         |  |
|  +-----------------------------------------------------------------------------+  |
+-----------------------------------------------------------------------------------+
```

---

## 3. Signing Isolation & Target SLSA Level 3 Provenance

### 3.1 Isolated Signing Boundary
- **Signing Authority (`agenticos-signer`)**: Signing keys are stored exclusively inside a dedicated, physically isolated signing service. Build workers and the Build Coordinator have **zero write access** to signing keys.
- **Verification Gate**: `agenticos-signer` receives completed intermediate artifacts, independently re-runs verification checks, and applies signatures *only after* provenance validation passes.

### 3.2 Target Security Levels
- **SLSA Level 3**: Reclassified as a **Target Security Level**. Full SLSA L3 compliance requires a hardened, dedicated build platform. Hosted/ephemeral CI runners are classified as **SLSA Level 2 Target** until dedicated signing and isolated build workers are deployed.

---

## 4. Layered Testing Strategy

```openui-lang
root = Card([header, testTable, followUps])
header = CardHeader("AgenticOS 10-Layer Testing Strategy", "Verification pipeline from static analysis to hardware integration")
testTable = Table([
  Col("Layer ID & Level", ["L1: Static Analysis", "L2: Package Validation", "L3: RootFS Integrity", "L4: UKI Boot Validation", "L5: QEMU Headless VM", "L6: Integration Testing", "L7: Hardware Probing", "L8: Rollback & Recovery", "L9: Reproducibility", "L10: Security Audit"]),
  Col("Testing Focus & Mechanism", ["Ruff, Pyright, Clang-Tidy, ShellCheck", "AOS-PKG dependency resolution & signature checks", "EROFS image mount verification & dm-verity hashes", "EFI stub execution & initramfs boot handoff", "Automated QEMU serial lifecycle boot test (test-headless.sh)", "Service IPC & Echo-AI C ABI communication", "agenticos-hardwared sysfs probing on real/virtual HW", "Generation switching & atomic rollback simulation", "Bit-for-bit reproducible build verification", "Seccomp BPF & WASI p2 Wasmtime sandbox fuzzing"]),
  Col("Execution Environment", ["Hosted CI", "Hosted CI", "Hosted CI", "Hosted CI (QEMU)", "Hosted CI (QEMU)", "Hosted CI (QEMU)", "Self-Hosted / Physical HW", "Hosted CI (QEMU)", "Hosted CI", "Hosted CI"])
])
followUps = FollowUpBlock([
  FollowUpItem("Review Engineering Infrastructure Contracts", @ToAssistant("Proceed to review docs/infrastructure/ENGINEERING_INFRASTRUCTURE_CONTRACTS.md.")),
  FollowUpItem("Review Architecture Decision Register", @ToAssistant("Proceed to review docs/ARCHITECTURE_DECISIONS.md."))
])
```
