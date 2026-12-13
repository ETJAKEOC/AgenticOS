# Research and Evidence Register

**Access date for web checks:** 2026-12-12. Recheck mutable upstream documentation before a design decision or implementation.

## Verified primary-source facts

### Linux Kbuild distributed ThinLTO

- Linux v7.3 `arch/Kconfig` defines `CONFIG_LTO_CLANG_THIN_DIST`, labels it **EXPERIMENTAL**, and depends on `HAS_LTO_CLANG && ARCH_SUPPORTS_LTO_CLANG_THIN`. The config help describes a thin-link that produces index files followed by explicit ThinLTO backend compilation and native outputs with a `.thinlto-native.o` suffix. [Linux v7.3 arch/Kconfig](https://github.com/torvalds/linux/blob/v7.3/arch/Kconfig#L3554-L3586).
- Linux's generic Clang/LLVM build documentation describes tool selection and architecture support; it does not establish that every architecture/configuration supports this experimental mode. [Kernel LLVM build documentation](https://www.kernel.org/doc/html/latest/kbuild/llvm.html).
- **Not verified here:** every v7.3 backend rule, module handling, configuration exclusion, supported architecture combination, or successful build. These require a release-pinned source audit and controlled build before claims.

### LLVM ThinLTO and DTLTO

- Ordinary ThinLTO emits bitcode with summaries, merges summaries in a thin-link, then performs parallel backend optimization; a supported linker can run those backends locally. [Clang ThinLTO documentation](https://clang.llvm.org/docs/ThinLTO.html).
- LLVM DTLTO is a separate LLD integration that creates backend job descriptions for a distributor and waits for returned native objects. Matching Clang/LLD versions are required. The docs state platform and code-generation limitations; consult the current document for details. [LLVM DTLTO documentation](https://llvm.org/docs/DTLTO.html).
- Therefore kernel Kbuild distributed mode, LLD-integrated DTLTO, ordinary in-process ThinLTO, and external distributed compilation are separate mechanisms. “Distributed ThinLTO” alone does not name a compatible protocol.

### Optimization applicability

- Clang supports profile-guided optimization using generated or sampled profiles; profile collection and use are distinct build/runtime steps. [Clang User's Manual](https://clang.llvm.org/docs/UsersManual.html).
- Polly is an LLVM-IR optimizer for analyzable loop/data-locality transformations, not a universal optimization pass. [Polly](https://polly.llvm.org/).
- EROFS is an active Linux read-only filesystem project. Its project description is not comparative performance evidence for AgenticOS workloads. [EROFS project documentation](https://erofs.docs.kernel.org/en/latest/).

### Provenance standards

- in-toto statements bind subjects/digests to a typed predicate; SLSA provenance is an existing predicate for build claims. Adopt a standard predicate/envelope where possible instead of treating a custom JSON index as signed provenance. [in-toto Statement v1](https://github.com/in-toto/attestation/blob/main/spec/v1/statement.md), [SLSA provenance](https://slsa.dev/spec/v1.0/provenance).

## Research hypotheses and decisions still open

- Whether EROFS is suitable for target workloads and whether it improves any relevant metric.
- Whether distributed Kbuild ThinLTO reduces wall time after network, scheduling, and I/O costs.
- Whether DTLTO's interface fits the future build fabric better than invoking Kbuild's explicit jobs.
- Whether PGO, Polly, BOLT, or target-specific builds apply to each candidate component.
- Whether Python is suitable for any part of the minimum Core bootstrap.
- Whether the reference list should produce submodules, source archives, or documentation-only links.

## Source/version limitations

This is a source-based research snapshot, not a reproducible kernel source audit. The precise Kconfig claim is pinned to the v7.3 tag. Before implementing, inspect the release-specific build scripts and tests at the selected commit, compare toolchain versions, and record all config and architecture constraints.
