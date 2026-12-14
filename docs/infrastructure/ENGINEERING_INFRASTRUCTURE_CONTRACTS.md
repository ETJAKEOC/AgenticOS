# AgenticOS — Engineering Infrastructure Contracts & Schemas (Workstream D)

**Document Identifier**: AOS-DOC-CONTRACTS-REV3  
**Revision**: Revision 3.0 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 12, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  

---

## 1. Executive Summary

This document establishes the machine-readable contract schemas for build environments, toolchain baselines, artifact manifests, and SLSA Level 3 build provenance attestations governing AgenticOS artifact production.

---

## 2. Infrastructure Schema Hierarchy

```
build/
├── environments/
│   ├── README.md
│   └── builder-x86_64.env.json        # Containerized build environment spec
├── manifests/
│   ├── README.md
│   └── toolchain-baseline.json        # Baseline compiler & linker flags
└── schemas/
    ├── README.md
    └── artifact-manifest.schema.json  # JSON Schema Draft 2020-12 for build output manifests
```

---

## 3. Artifact Manifest Schema Specification

The artifact manifest schema ([`build/schemas/artifact-manifest.schema.json`](../../build/schemas/artifact-manifest.schema.json)) conforms to JSON Schema Draft 2020-12.

### Required Top-Level Contract Fields:
1. `manifestVersion`: Integer (must be `1`).
2. `artifact`: Object containing `name`, `type` (`AOS-CORE`, `AOS-PY`, `AOS-NATIVE`, `AOS-IMAGE`), `version`, `targetTriple`.
3. `source`: Object containing `gitCommit` (40-char or 64-char hex SHA), `gitBranch`, `repositoryUrl`.
4. `buildEnvironment`: Object specifying `environmentId`, `containerImage`, `toolchain` versions.
5. `configuration`: Object specifying build flags (`cflags`, `ldflags`, `ltoMode`, `pgoStatus`).
6. `digest`: Object requiring `sha256` matching `^[a-fA-F0-9]{64}$`.
7. `validation`: Object detailing automated test results, QEMU boot test status, and SLSA provenance attestation link.

---

## 4. SLSA Provenance & In-Toto Attestations

AgenticOS adopts the **SLSA (Supply-chain Levels for Software Artifacts) Level 3** provenance specification:
* **Attestation Statement**: Formatted using the `in-toto` attestation specification (`https://in-toto.io/Statement/v1`).
* **Predicate Type**: `https://slsa.dev/provenance/v1`.
* **Verification Guarantee**: Every published binary (`agenticos-core.efi`, `rootfs-gen-N.erofs`, `libecho_core.so`) must be cryptographically bound to its builder container digest, git commit SHA, and build task graph, enabling AI agents and end users to verify supply-chain integrity before deployment.
