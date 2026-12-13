# Distributed Build Fabric

**Status: PROPOSED.** No coordinator, worker agent, cache, or remote executor is implemented.

## Components

- **Coordinator:** validates declared build requests and dependency graph, schedules work, tracks lifecycle.
- **Workers:** disposable, versioned environments with declared capabilities; no implicit trust from host identity alone.
- **Transport:** authenticated task metadata and content-addressed input/output transfer.
- **Cache:** immutable entries keyed by all semantic inputs, toolchain, target, environment, configuration, and profiles.
- **Artifact store:** retains outputs, digests, attestations, validation, and source association outside the worker.
- **Verifier:** checks artifact digest, signer/attestation, required tests, and compatibility claims.

Build tasks must declare inputs and outputs, resource requirements, network policy, retry/idempotency behavior, and cancellation semantics. A worker must not silently change source or toolchain state. Build secrets, when eventually required, must be scoped, short-lived, and excluded from output logs/artifacts.

## ThinLTO task placement

Distributed build fabric can schedule independent compiler tasks. Linux Kbuild distributed ThinLTO and LLVM DTLTO expose different backend work units and interfaces. A future coordinator would need adapters that preserve exact compiler/linker command lines, transfer bitcode/index/profile inputs and native outputs, report task failure, and coordinate final linking. This is research only; no generic “remote compiler” compatibility is assumed.

## Phased evaluation

Begin with a local worker and durable manifest; compare hosted and self-hosted workers; test cache correctness and clean rebuilds; then evaluate remote scheduling. Measure transfer cost, queue time, cache hit rate, failure recovery, and reproducibility before scaling.
