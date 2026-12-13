# Open Questions

These are unresolved. Recommendations remain proposals.

## Boot and recovery

1. What minimum operations must the Core perform with no operational root, network, or package manager?
2. Which UEFI trust/signing chain, key ownership, revocation, and update/recovery model is acceptable?
3. Is the UKI self-contained or may it locate a separately verified root image? How is root identity bound?
4. What supports the bootstrap runtime and PID 1 guarantees? What is the smallest auditable recovery surface?
5. Which hardware/firmware targets are in the first compatibility envelope?

## Filesystem and state

6. Does EROFS meet required update, compression, random-read, memory, and recovery needs against alternatives on target workloads?
7. Where do mutable state and secrets live? How are backup, migration, rollback, and corruption recovery handled?
8. What is the atomic generation-switch mechanism and how is rollback tested?

## Packages and Python

9. What artifact formats and transaction rules belong to AOS-CORE, AOS-PY, AOS-NATIVE, and AOS-IMAGE?
10. What roles do pip, uv, wheels, isolated application environments, and OS dependency resolution each own?
11. How are native ABI, libc, Python ABI, CPU ISA baseline, and optional accelerators represented?

## Native and distributed builds

12. Which exact Linux release/config/architecture exposes Kbuild distributed ThinLTO, and what does that mode actually distribute?
13. What compiler/linker versions, intermediate files, worker protocols, and failure semantics are required?
14. Where does DTLTO add value over Kbuild mode or ordinary parallel ThinLTO?
15. Which profiles are representative, portable, licensed, and tied to a hardware/CPU baseline?
16. Which components have workloads and tool support appropriate for Polly or BOLT?
17. What cache key prevents incompatible cross-worker/compiler/target reuse?

## Security and operations

18. What deterministic policy language, principal identities, approval UX, logging, and revocation apply?
19. Which isolation primitives and kernel features are required, and what is the fallback on older kernels?
20. How are source, builder identity, provenance, signatures, test results, and transparency evidence verified?
21. What operations remain safe when local inference and remote services are unavailable?

## Governance and licensing

22. Which project license and contribution policy match intended redistribution and ecosystem goals?
23. Which reference projects are documentation-only, useful source references, or possible dependencies after license review?
24. Which milestone, targets, and resource limits will the operator authorize first?
