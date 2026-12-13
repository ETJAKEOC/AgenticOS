# Native Engineering Research

**Status: PROPOSED research direction.** No optimization profile or technique is approved as a project-wide default.

## Pipeline boundary

Compile and optimize constituent native components first. The UKI is assembled and signed after the kernel and other contents are finalized. Compiler techniques apply to compatible source/object components, not the UKI container itself.

## Applicability matrix

| Technique | Candidate scope | What it does | Limits / evidence required |
|---|---|---|---|
| Clang/LLVM + LLD | Kernel, native tools, libraries, extensions | Compiler and linker toolchain direction | Per-component upstream support, configuration, and compiler-version compatibility |
| Conventional parallel ThinLTO | LLVM-compatible native programs and supported kernel configs | Summary-based whole-program analysis; parallel backend compilation | Needs bitcode and compatible linker/toolchain; measure memory, link time, output, runtime |
| Linux Kbuild `CONFIG_LTO_CLANG_THIN_DIST` | Linux kernel only, where source/config/toolchain permit | Experimental Kbuild mode exposes separate ThinLTO stages and native backend objects | Exact v7.3 support is verified at Kconfig; verify release-specific build rules, arch/config, modules, and tool integration before use |
| LLVM integrated DTLTO | LLD links for compatible ELF/COFF applications | Distributes ThinLTO backend jobs through a distributor callback during link | Separate LLVM feature; exact version support and distributor protocol required; not the Kbuild option |
| PGO / AutoFDO | Components with representative workload and profile support | Uses instrumentation or sampling profiles to guide optimization | Profiles can encode workload/CPU bias; validate profile provenance, mismatch, instrumentation overhead, and regression |
| Polly | LLVM IR containing analyzable affine loop regions | Polyhedral loop/data-locality transformations | Narrow applicability; test whether target code has suitable loops and actual win |
| BOLT | Supported linked native binaries with profile data | Post-link layout/optimization | Requires representative profiles and supported binary format/toolchain; not kernel-wide or UKI-container optimization |
| ISA-specific builds | Native artifacts with target capability policy | Specializes code for CPU features | Requires safe baseline/fallback, compatibility metadata, runtime dispatch/update strategy, and target testing |

## Native Engineering Pipeline gates

Record source/toolchain revisions, target triple, ABI/libc, CPU feature baseline, optimization flags, profile provenance, link mode, reproducible inputs, test results, and binary digest. Keep portable baseline artifacts unless a target-specific distribution policy is explicitly approved. Predictions from another machine are hypotheses.
