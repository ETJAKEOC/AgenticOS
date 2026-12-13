# AgenticOS Architecture Specification

**Status: PROPOSED.** No architecture in this document is operator-approved or implementation-authorized unless its decision record explicitly says so.

## Identity and objective

AgenticOS is a proposed AI-native, hardware-aware Linux operating environment and software ecosystem. It should combine a self-contained boot/recovery environment, reproducible operational userspace, Python application ecosystem, LLVM-oriented native engineering, distributed artifact production, empirical hardware/workload understanding, and governed AI-assisted orchestration.

AI is optional to deterministic operation. It may propose changes, explain evidence, and help plan experiments; it does not grant authority or substitute for measurement.

## System stages

### Stage 0 — Core

Candidate contents: Linux kernel, UEFI UKI, embedded initramfs, minimal Python-capable bootstrap, native low-level initialization/process supervision, hardware discovery, root verification and mount, emergency recovery, and handoff.

The Core must remain independently bootable and provide recovery if the operational root or package mechanisms fail. Exact components, trust anchors, update model, and minimum recovery capabilities remain open.

### Stage 1 — Foundation

Candidate contents: immutable EROFS root, Python runtime, native utilities/libraries, package and generation management, persistent-state handling, services, and configuration management. EROFS is a candidate requiring compatibility and performance evaluation. Immutability, rollback, and persistence semantics need a coherent design.

### Stage 2 — Environment

Candidate contents: applications, agents/orchestration, skills and knowledge, hardware intelligence, developer tooling, optional inference providers, and workload optimization.

AI inference is not required for boot, recovery, policy enforcement, or core system management.

## Package and build model

AOS-PKG is a proposed unified user-facing interface across distinct artifact lifecycles: AOS-CORE, AOS-PY, AOS-NATIVE, and AOS-IMAGE. The interface does not imply a common transaction model. Python installers, isolated app environments, OS packages, native ABI dependencies, and full images must have explicit responsibilities.

Build environments are versioned and disposable. Artifacts and evidence outlive workers. Build inputs, toolchains, configuration, optimization profiles, digests, signatures, and validation results must be discoverable. GitHub Actions is an initial CI surface, not a permanent architecture dependency.

## Native optimization

Clang/LLVM is the engineering direction. Candidate techniques include LTO, distributed ThinLTO, PGO, Polly, BOLT, and architecture-specific builds. Applicability is component-specific and evidence-driven. Build and optimize kernel/native components before UKI assembly; do not claim to optimize the UKI container itself.

## Adaptive intelligence

The long-term system should observe hardware, software, workloads, behavior, performance, limits, and failures; retain provenance; form hypotheses; run controlled experiments; validate outcomes; and preserve institutional memory. Predictions are not measurements. Knowledge moved across hardware is a hypothesis until target validation.

## Cross-cutting invariants

- Core operation and authorization remain deterministic without LLMs or network services.
- Agents propose; a deterministic, auditable authorization mechanism controls action.
- Recovery must remain available when the main root or package subsystem fails.
- Performance and reliability claims require measurements on named hardware/workloads.
- Trust, update, rollback, and artifact provenance are designed before privileged implementation.
- Architecture approval and implementation authorization are separate gates.

## Canonical detailed specifications

See [boot](BOOT_ARCHITECTURE.md), [build/artifact](BUILD_AND_ARTIFACT_ARCHITECTURE.md), [native engineering](NATIVE_ENGINEERING.md), [distributed fabric](DISTRIBUTED_BUILD_FABRIC.md), [package ecosystem](PACKAGE_ECOSYSTEM.md), and [security](SECURITY_ARCHITECTURE.md). Statuses and unresolved dependencies are in [decisions](ARCHITECTURE_DECISIONS.md), [roadmap](DEVELOPMENT_ROADMAP.md), and [open questions](OPEN_QUESTIONS.md).
