# Development Roadmap

This roadmap stages repository and research readiness. Completion does not authorize operating-system implementation.

## Phase 0 — Repository foundation

- Establish project governance and portable documentation.
- Consolidate architecture and decision records.
- Catalog references without importing third-party source.
- Add narrow, read-only CI and dependency-free validation.
- Keep project licensing deferred.

**Gate:** review repo status, documentation links, manifest validation, and CI scope.

## Phase 1 — Research foundation

- Evaluate Core boot/recovery, UKI trust/update, EROFS versus alternatives, persistence, and recovery.
- Define Python runtime and application/package responsibilities.
- Research Linux Kbuild ThinLTO, LLVM DTLTO, conventional ThinLTO, PGO, Polly, BOLT, and target-specific builds.
- Assess isolation, authorization, provenance, and artifact standards.
- Record primary sources, version, constraints, and unanswered questions.

**Gate:** independent review of evidence and unresolved risks; operator chooses which design questions to decide.

## Phase 2 — CI and artifact foundation

- Keep documentation/manifest validation fast and separate from future heavyweight builders.
- Define toolchain/environment manifests and an artifact provenance strategy.
- Establish reusable workflow permissions and runner-neutral contracts.
- Add build and publication workflows only under later scoped authorization.

**Gate:** review schemas and security model. No OS artifacts in this phase.

## Phase 3 — Engineering readiness review

- Reconcile docs and decision statuses.
- Verify the scope and actual results of CI.
- Prioritize research tasks by dependencies and risk.
- Present a concrete architecture review package to the operator.

**Gate:** operator approval is required before implementation planning becomes an authorized implementation task.

## Future implementation planning (not authorized)

Potential later work may evaluate read-only target hardware discovery, bootstrap prototypes, image construction, package mechanisms, native build pipelines, and distributed workers. Each requires approved architecture and separate written scope, acceptance criteria, target, and safety limits.

## Dependency order

Research source and target constraints → decision review → operator approval → separately authorized implementation → independent review → operator-controlled merge/release.
