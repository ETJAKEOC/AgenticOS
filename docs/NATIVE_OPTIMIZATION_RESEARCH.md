# Native Optimization Research

**Finding date:** 2026-12-12. This is a source-based research report, not a kernel build or benchmark.

## Capability distinctions

| Mechanism | Analysis and execution | Distribution point | Scope |
|---|---|---|---|
| Conventional ThinLTO | Clang emits summary-bearing bitcode; linker thin-link merges summaries; backends optimize modules in parallel, ordinarily on the linking host | None required; parallel local backends | Compatible LLVM native program; kernel only where Kbuild/config supports it |
| LLVM DTLTO | LLD creates per-module backend jobs; a distributor receives a JSON description, schedules jobs, and returns native objects before final link | LLD distributor callback during link | LLD/Clang combinations and supported object formats/options |
| Linux Kbuild distributed ThinLTO | Linux v7.3 Kconfig defines experimental `CONFIG_LTO_CLANG_THIN_DIST`; help describes separate thin-link/index generation and explicit backend invocations yielding `.thinlto-native.o` | Kbuild's explicit build stages | Linux kernel build only; release and architecture/config dependent |
| External distributed compile | A compiler wrapper/service distributes ordinary frontend or object compilation tasks | Compiler invocation or build scheduler | Tool-specific; does not automatically distribute ThinLTO's indexed backends |

## Linux v7.3 source finding

The pinned [v7.3 Kconfig entry](https://github.com/torvalds/linux/blob/v7.3/arch/Kconfig#L3554-L3586) marks the option experimental and gates it on Clang LTO capability and architecture ThinLTO support. This is direct source evidence of option presence and stated design, not proof of a successful build or a list of all working configurations.

The Kconfig source alone does not settle module handling, supported architecture/configuration combinations, backend parallelism controls, debug/objtool interactions, cache compatibility, or reproducibility. Those require audit of the exact v7.3 scripts/config and a controlled build matrix. Do not generalize support from a later kernel's `master` branch.

Integration work for AgenticOS would need to preserve Kbuild's dependency graph and command lines; transfer bitcode, summary indexes, compiler inputs and outputs; match Clang/LLD versions and target flags; handle retries/cancellation; and make backend outputs available to objtool and final linking. Whether this is simpler than adapting LLVM DTLTO is open.

## DTLTO findings and limits

LLVM's [DTLTO documentation](https://llvm.org/docs/DTLTO.html) describes a distributor process consuming a JSON job description containing shared command arguments and per-job inputs/outputs. LLD waits for the distributor and consumes native outputs. The docs require matching Clang and LLD versions and identify platform/code-generation limitations. This interface is not the same as Kbuild's experimental mode.

ThinLTO without a distributor already parallelizes backends locally; remote scheduling adds artifact transfer, worker/toolchain matching, failure handling, and cache concerns. Distributed mode can be slower when network/storage overhead exceeds parallelism gains. Performance is a hypothesis until measured.

## Other optimization techniques

- **PGO/AutoFDO:** requires representative workloads/profiles and deliberate profile collection/merge/use. Profile bias, hardware affinity, mismatch, and instrumentation overhead must be controlled.
- **Polly:** applies to suitable analyzable loop regions and data-access patterns. It is not generally applicable to arbitrary kernel or system code.
- **BOLT:** post-link optimization for supported binaries with representative profiles. It is not a whole-kernel or UKI-container optimizer.
- **ISA-specific builds:** require target capability metadata, safe baseline/fallback, dispatch policy, and per-target verification.
- **LTO:** measure compile and link time, memory, binary size, runtime behavior, debugability, and compatibility per component.

## Source list

- [Linux v7.3 arch/Kconfig](https://github.com/torvalds/linux/blob/v7.3/arch/Kconfig#L3554-L3586)
- [Linux Clang/LLVM build guide](https://www.kernel.org/doc/html/latest/kbuild/llvm.html)
- [Clang ThinLTO](https://clang.llvm.org/docs/ThinLTO.html)
- [LLVM DTLTO](https://llvm.org/docs/DTLTO.html)
- [Clang PGO](https://clang.llvm.org/docs/UsersManual.html#profile-guided-optimization)
- [Polly](https://polly.llvm.org/)
- [BOLT in LLVM](https://github.com/llvm/llvm-project/tree/main/bolt)

## Next verification

Pin the exact Linux v7.3 commit/tag and LLVM release used for review. Audit Kbuild scripts and config constraints, select one supported architecture/configuration, then build and inspect generated backend tasks without dispatching remote work. Any performance benchmark requires separate authorization.
