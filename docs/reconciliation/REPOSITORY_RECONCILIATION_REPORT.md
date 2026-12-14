# AgenticOS — Repository & Architecture Reconciliation Report (Workstream A)

**Document Identifier**: AOS-DOC-RECONCILIATION-REPORT-REV3  
**Revision**: Revision 3.0 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 12, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Base Main Commit**: `7cf8c64` (`merge: reconcile GitHub Dependabot updates with foundation bootstrap docs`)  

---

## 1. Executive Summary

This report performs a comprehensive audit across all repository documentation, decision records, research manifests, and governance files to resolve contradictions, align licensing, refine project identity, and define strict operational boundaries between **AgenticOS Core**, **AgenticOS Foundation**, **AgenticOS Environment**, and the **AgenticOS Build Fabric**.

---

## 2. Inconsistency Audits & Corrections

### 2.1 Licensing Alignment
* **Inconsistency Identified**: The root repository [`LICENSE`](../../LICENSE) contains GNU AGPLv3 (`AGPL-3.0-or-later`), and [`docs/governance/LICENSE_STATUS.md`](../governance/LICENSE_STATUS.md) confirms AGPLv3 selection. However, legacy wording in `docs/ARCHITECTURE_DECISIONS.md` and draft files contained ambiguous references to "licensing undecided" or "Apache-2.0".
* **Corrected Resolution**: Reconciled all documentation files to state consistently: **Project License: GNU AGPLv3 (`AGPL-3.0-or-later`) as officially selected by the project operator.** All original code, specifications, and scripts are released under AGPLv3.

### 2.2 Project Identity & Scope Alignment
* **Inconsistency Identified**: Early draft descriptions occasionally overemphasized "running an LLM near bare-metal", obscuring the broader system and ecosystem goals.
* **Corrected Resolution**: Aligned all documentation with the official Product Identity: **AgenticOS is a Python-native, Linux-kernel-based operating environment and ecosystem for building, distributing, deploying, and operating reproducible, immutable, AI-capable computing environments.**

### 2.3 Explicit Boundary Definitions

```
+-----------------------------------------------------------------------------------+
|                            AgenticOS System Boundaries                            |
|                                                                                   |
|  +-----------------------------------------------------------------------------+  |
|  |             AgenticOS Build Fabric (Distributed Infrastructure)             |  |
|  |  - Containerized TKT Builder Environments (ghcr.io/agenticos/builder:v1)     |  |
|  |  - Build Coordinator, Worker Discovery & Hardware Capability Reporting        |  |
|  |  - Independent Artifact Publishing (GitHub Releases / OCI Registries)        |  |
|  |  - SLSA Provenance Attestations & SHA-256 Manifest Verification               |  |
|  +-----------------------------------------------------------------------------+  |
|                                         ^                                         |
|                                         | Artifact Distribution                   |
|  +--------------------------------------v--------------------------------------+  |
|  |              AgenticOS Core (Stage 0 — Boot & Recovery)                     |  |
|  |  - Linux Kernel (vmlinuz) + UEFI Unified Kernel Image (agenticos-core.efi)   |  |
|  |  - Embedded Initramfs with agenticos-boot-stub + static Python 3 runtime     |  |
|  |  - Hardware discovery, dm-verity rootfs verification, EROFS mount, recovery |  |
|  +--------------------------------------+--------------------------------------+  |
|                                         |                                         |
|                                    Pivot Root                                     |
|  +--------------------------------------v--------------------------------------+  |
|  |            AgenticOS Foundation (Stage 1 — Immutable RootFS)                |  |
|  |  - Immutable EROFS Root Filesystem (/usr, /lib, /bin)                        |  |
|  |  - OverlayFS Writable Upper Layer (/var/agenticos, /etc/agenticos, /home)    |  |
|  |  - AOS-PKG Package & Generation Management (Content-Addressed Store)         |  |
|  |  - Python System Services (agenticos-sysd) & Policy Enforcement Gateways     |  |
|  +--------------------------------------+--------------------------------------+  |
|                                         |                                         |
|                                  Userland Handoff                                 |
|  +--------------------------------------v--------------------------------------+  |
|  |            AgenticOS Environment (Stage 2 — Operational Userland)           |  |
|  |  - Minimal Text CLI (aos-cli, inspired by Hermes CLI; Voice Out-of-Scope)     |  |
|  |  - Ecosystem Skills (~/.AI-skills) & Agent Workspaces                        |  |
|  |  - Echo-AI C++ Native Core (libecho_core.so & echo_host daemon)                |  |
|  |  - Hardware Knowledge Graph (HKG) & Autonomous Optimization Lab (benchd)    |  |
|  +-----------------------------------------------------------------------------+  |
+-----------------------------------------------------------------------------------+
```

---

## 3. Governance & Repository Protection Recommendations

1. **`main` Branch Protection Rules**:
   - Require pull request reviews before merging (minimum 1 review).
   - Require status checks to pass before merging (`repository-validation.yml` CI workflow).
   - Enforce linear history / squash merges to keep commit logs clean.
   - Restrict force pushes and branch deletions on `main`.
2. **Pull Request Workflow**:
   - All proposed architecture changes and features must be submitted via topic branches (e.g. `architecture/phase-2-reconciliation`).
   - PRs must include validation outputs (`tools/validation/validate_repository.py`).
