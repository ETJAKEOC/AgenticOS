# Security Architecture

**Status: PROPOSED.** This is a threat-model outline, not a complete security review.

## Trust boundaries

- Firmware and boot trust chain → signed Core.
- Core and root-verification logic → operational root.
- Immutable base → mutable state and user data.
- Privileged deterministic services → unprivileged agents and applications.
- Build inputs and worker → produced artifact and attestation.
- Local system → remote inference, registries, and build services.

Every boundary requires explicit identity, authorization, integrity, failure behavior, and recovery.

## Authorization model

Agents may create proposals with scope, rationale, inputs, and expected effects. A deterministic policy component must validate authorization and resource limits before execution. High-impact actions require explicit human consent. AI output is never authorization. Audit records should capture requester, decision, scope, execution identity, result, and rollback path.

## Build and artifact trust

Use least-privilege CI permissions; pin or verify third-party actions; avoid secrets in documentation workflows; bind provenance to artifact digests; sign with controlled identities; verify signatures and attestations at consumption. Reproducibility checks and provenance answer different questions and neither alone proves software safety.

## Recovery and failure

Core recovery must not depend on the operational root, AOS-PKG, network, or LLM. Define behavior for missing/corrupt root, invalid signature, failed update, compromised credentials, worker compromise, and unavailable policy service. Rollback must be tested, not inferred from an immutable filesystem label.

## Before implementation

Create a threat model with assets, adversaries, capabilities, trust assumptions, abuse cases, controls, residual risks, and testable requirements. Select isolation primitives only after target-kernel capability and workload requirements are known. No privilege helper or sandbox is implemented here.
