# AgenticOS — Architecture Decision Register (ADR)

**Document Identifier**: AOS-DOC-ADR-REV3  
**Revision**: Revision 3.0 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 12, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  

---

## Decision Status Legend
* **PROPOSED**: Decision drafted by engineering team, awaiting formal review.
* **REVIEWED**: Independent technical audit complete (Codex / Devin audits), feedback incorporated.
* **OPERATOR_APPROVED**: Formal sign-off by human operator on architectural principles and specs.
* **IMPLEMENTATION_AUTHORIZED**: Explicit, scoped permission granted by human operator to begin coding/execution for a specific milestone.
* **DEFERRED**: Decision postponed pending Milestone M0-A environment verification or Track B hardware access.
* **REJECTED**: Proposed design decision explicitly rejected due to license issues, resource constraints, or architectural flaws.
* **SUPERSEDED**: Replaced by a newer ADR.

---

## ADR Index

### ADR-0001: Three Cooperating Intelligence Domains Architecture
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Adopt **Three Cooperating Intelligence Domains**: Domain A (System Intelligence), Domain B (Cognitive Intelligence), Domain C (Optimization Intelligence). Domain A operates 100% deterministically without requiring an LLM or network connection.

### ADR-0002: Deterministic Policy & Authorization Control Plane
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Adopt `ironclaw`'s authority model and `cloudflare-os`'s Gatekeeper capability proxy pattern (`#assertResourceEnabled`): **Agents propose, deterministic policy disposes.**

### ADR-0003: SQLite FTS5 + Relational Schema + Git as Primary Knowledge Engine
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Adopt **SQLite 3 (WAL mode) + FTS5 full-text indexing + SHA-256 Artifact Files + Git versioning**. Omit JSON-LD and Graph DBs to keep RAM overhead $<64$ MB.

### ADR-0004: Exclusion of LLMs from Real-Time System Scheduling and Safety Loops
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Real-time thread placement and privilege enforcement are executed by deterministic C/Rust kernel proxies and eBPF programs. LLMs generate proposal hypotheses asynchronously only.

### ADR-0005: Platform Abstraction Layer (PAL) & Capability Probing
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Define `agenticos-pal` offering standardized C/gRPC APIs for hardware probing, CPU scaling, and thermal telemetry across Chromebook, generic x86-64, ARM64, and PS4 targets.

### ADR-0006: WASI p2 Wasmtime + Seccomp BPF Tool Execution Sandboxing
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Adopt dual-mode tool sandboxing in `agenticos-execd`: WASI p2 Wasmtime sandboxes for binary tools + Stage-2 Seccomp BPF filters for host subprocesses.

### ADR-0007: Adaptive Empirical Local/Remote Model Routing
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Local model inference remains an active architectural candidate to be benchmarked empirically per hardware target. Core system operation remains 100% deterministic without AI.

### ADR-0008: Capability-Based Adaptive Scheduling Fallback Ladder
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Implement a scheduling fallback ladder: Level 1 (Cgroups v2) $\rightarrow$ Level 2 (CPU Affinity) $\rightarrow$ Level 3 (eBPF `sched_ext`).

### ADR-0009: Strict No-Self-Overwrite Rule & Human Dual-Authorization
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Enforce the **No Self-Overwrite Rule** in deterministic kernel proxies. Agents can **never** modify `/boot`, rootfs, recovery partitions, or control plane binaries. Destructive operations require mandatory human dual-authorization.

### ADR-0010: In-House Foundation Reuse & Organon Decoupling
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Decision**: Reclassify `Organon` as a **candidate future deployment target (Layer 1 port)**. Initial development operates natively within existing Artix Linux userland using standard POSIX interfaces.

### ADR-0011: Rejection of AGPL-3.0 Licensed Code (`BrowserOS`)
* **Status**: **REJECTED (Code Use)**
* **Decision**: Reject all code from `BrowserOS` due to AGPL-3.0 copyleft restrictions. Adapt high-level concepts only in independent code.

### ADR-0012: Deferral of PS4 Track B to Post-M4
* **Status**: **DEFERRED TO TRACK B**
* **Decision**: Focus initial development strictly on Track A (Chromebook / Artix Linux MVP). Defer PS4 Track B implementation to post-Milestone M4.

### ADR-0013: 3-Stage UKI Boot Architecture & EROFS Immutable RootFS
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Context**: Evolving AgenticOS into a bootable, reproducible, immutable Linux operating environment.
* **Decision**: Adopt a **3-Stage Architecture**: Stage 0 (UEFI UKI `agenticos-core.efi` + minimal static `agenticos-boot-stub` + Python 3), Stage 1 (Immutable EROFS RootFS + OverlayFS writable upper layer), Stage 2 (Extensible Environment with `aos-cli`).

### ADR-0014: AOS-PKG Package Ecosystem & Four-Tier Taxonomy
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Context**: Need a unified package ecosystem usable both inside AgenticOS and on conventional Linux distributions.
* **Decision**: Establish **AOS-PKG** with four package categories: `AOS-CORE` (kernel/UKI), `AOS-PY` (Python apps/skills/virtualenvs), `AOS-NATIVE` (C/C++ binaries, `libecho_core.so`, WASM), and `AOS-IMAGE` (EROFS system generations).

### ADR-0015: Containerized TKT Build Philosophy & Independent Artifact Publishing
* **Status**: **REVIEWED — PROPOSED FOR OPERATOR_APPROVAL**
* **Context**: Need to offload heavy compilation tasks from local developer machines to external CI runners while allowing AI agents (Gemini, Codex, Devin) to inspect artifacts.
* **Decision**: Adopt containerized build environments (`agenticos-builder` OCI images) and publish independent artifacts to GitHub Releases / OCI Registries with signed SHA-256 `manifest.json` build provenance.
