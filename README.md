# AgenticOS

**Repository:** [ETJAKEOC/AgenticOS](https://github.com/ETJAKEOC/AgenticOS)
**Project state:** Pre-alpha; architecture and engineering foundation
**Architecture decisions:** Proposed unless explicitly marked otherwise
**Implementation authorization:** Documentation, research, governance, and foundational CI only

AgenticOS is a proposed AI-native, hardware-aware Linux operating environment and software ecosystem. Its deterministic system functions and security controls must remain useful without AI inference. This repository is the intended portable source of truth for architecture, research, governance, build infrastructure, and later implementation planning.

> No Linux distribution, kernel changes, boot image, package manager, build coordinator, or optimization engine is implemented or authorized by this foundation work.

## Architecture at a glance

The current proposal separates three stages:

1. **Core:** Linux kernel, UEFI UKI, embedded initramfs, minimal bootstrap, hardware discovery, root verification/mount, and recovery handoff.
2. **Foundation:** candidate immutable EROFS root, Python runtime, native utilities, package and generation management, persistent state, and services.
3. **Environment:** applications, agents, skills, hardware intelligence, developer tooling, and optional inference providers.

EROFS is a candidate whose suitability and performance require measurement. A UKI packages previously built components; compiler optimizations apply to those components, not to the UKI container.

## Start here

- [Architecture specification](docs/AGENTICOS_ARCHITECTURE_SPEC.md)
- [Decision register](docs/ARCHITECTURE_DECISIONS.md)
- [Roadmap](docs/DEVELOPMENT_ROADMAP.md)
- [Open questions](docs/OPEN_QUESTIONS.md)
- [Research and evidence register](docs/RESEARCH_REGISTER.md)
- [Repository governance](CONTRIBUTING.md)
- [Agent guidance](AGENTS.md)

Detailed specifications cover [boot](docs/BOOT_ARCHITECTURE.md), [build and artifacts](docs/BUILD_AND_ARTIFACT_ARCHITECTURE.md), [native engineering](docs/NATIVE_ENGINEERING.md), [distributed builds](docs/DISTRIBUTED_BUILD_FABRIC.md), [packages](docs/PACKAGE_ECOSYSTEM.md), [references](docs/REFERENCE_LIBRARY_PLAN.md), and [security](docs/SECURITY_ARCHITECTURE.md). [Revision history](docs/REVISION_HISTORY.md) records how source architecture work was consolidated.

## Repository layout

- `.agents/`: concise agent context and collaboration contracts.
- `.github/`: read-only CI validation, issue templates, and contribution templates.
- `.REF/`: local-only, ignored, read-only research checkouts. Never commit its contents.
- `build/`: versioned environment descriptions and schema proposals; no build outputs.
- `docs/`: canonical specifications, research, governance, and decisions.
- `tools/validation/`: dependency-free repository checks.
- `tests/infrastructure/`: tests for validation utilities.
- `artifacts/`: documentation for future output storage; generated artifacts are excluded.

## Validate locally

Requires Python 3.11+ and Git. Ruby is used only for YAML syntax parsing when available.

```sh
python3 tools/validation/validate_manifests.py
python3 tools/validation/validate_repository.py
python3 -m unittest discover -s tests/infrastructure
```

These checks validate repository documents and metadata only. They do not build or boot an operating system, verify upstream claims beyond cited sources, prove artifact provenance, or measure performance.

## License

Project licensing is **undecided and requires operator approval**. No project license grant is made by this repository bootstrap. Reference projects retain their own licenses and notices; see the [reference plan](docs/REFERENCE_LIBRARY_PLAN.md).
