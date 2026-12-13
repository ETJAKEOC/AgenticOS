# Boot Architecture

**Status: PROPOSED.** This document describes a candidate architecture, not a boot implementation or operator-approved design.

## Candidate stages

- **Stage 0 — Core:** Linux kernel in a UEFI UKI with an embedded initramfs, minimal bootstrap/runtime, hardware discovery, root identification and verification, recovery, and handoff.
- **Stage 1 — Foundation:** Candidate immutable operational root with controlled persistent state, services, and package/generation management.
- **Stage 2 — Environment:** applications, agent services, development tools, hardware intelligence, and optional AI providers.

The Core must boot and offer useful recovery when the operational root or its package manager is unavailable.

## UKI boundary

A UKI is a packaging container for components such as the kernel, initramfs, command line, and optional metadata. Those components are built and optimized before assembly and signing. LTO, PGO, Polly, BOLT, or ISA flags do not optimize the PE/UKI container as a whole.

## Boot questions to resolve

- EFI stub/systemd-stub choice and version policy.
- Secure Boot key ownership, signing, revocation, and recovery key handling.
- Whether root is embedded, colocated, or external; root identity and integrity binding.
- Initramfs size, included drivers/utilities/runtime, and update coupling.
- PID 1 supervision and failure semantics.
- EROFS compatibility and measured tradeoffs against alternatives.
- Persistent writable data, secrets, logs, and rollback behavior.
- Recovery console, diagnostics, repair media, and downgrade constraints.

## Required evidence before implementation

Document the target hardware/firmware matrix; test boot, corrupted/missing root, failed update, rollback, and recovery; measure image size, boot time, memory, I/O, and update behavior. Do not assert zero-downtime rollback or performance benefits without measurements.
