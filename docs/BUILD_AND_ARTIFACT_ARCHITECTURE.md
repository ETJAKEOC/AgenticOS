# Build and Artifact Architecture

**Status: PROPOSED.** This design supports future artifacts; it does not build or publish them.

## Goals

Build inputs and toolchains should be declared and versioned. Workers are disposable. Artifacts, digests, attestations, and validation results must remain retrievable independently of a CI worker. Hosted CI, self-hosted hosts, containers, and a future coordinator are interchangeable execution surfaces where practical.

## Pipeline stages

1. Resolve source revisions and declared inputs.
2. Select a versioned build environment and configuration.
3. Build in an isolated worker with explicit network/input policy.
4. Test and classify results, including target and workload.
5. Compute SHA-256 digests and create signed provenance/attestation.
6. Publish immutable artifacts and associated evidence to separately selected storage.
7. Verify retrieval, digest, signature, and provenance independently.

The initial workflow validates repository files only. It has read-only permissions and does not publish artifacts.

## Artifact record

The proposed [manifest schema](../build/schemas/artifact-manifest.schema.json) is a discovery/index record, not a replacement for signed provenance. Prefer an in-toto Statement and SLSA provenance predicate for authenticated build claims. Keep digest records for each artifact; include source revision, resolved inputs, builder identity, toolchain, configuration, optimization profile, timestamps, and validation references in provenance.

A digest proves byte identity relative to the recorded value. It does not prove who built the artifact or that the build was trustworthy. A signature authenticates a signer under a key policy; it does not prove reproducibility.

## Storage and CI portability

GitHub Actions may host early lightweight checks. The durable artifact interface should be storage-neutral (for example, OCI-compatible registries or immutable object storage) and independently retrievable. GitHub Releases are one candidate, not an architectural guarantee.

Signing identity, key custody, retention, privacy, reproducibility policy, and public/private distribution remain open.
