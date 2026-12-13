# Reference Library Plan

A local `.REF/` directory may be used as a read-only, ignored research quarantine. It is not the curated AgenticOS reference library and its contents must never be committed. This plan keeps the portable catalog in [RESEARCH_REGISTER.md](RESEARCH_REGISTER.md). No submodules are added in this bootstrap.

## Initial documentation-first catalog

The machine-readable [reference manifest](research/reference-library-manifest.json) records official URLs, purpose, lessons, cautions, intended role, and license-review status for references across: Nix/NixOS, Guix, Fedora CoreOS, Buildroot, Yocto; Linux, UKI/systemd-stub, EROFS, OverlayFS, dracut; LLVM, Clang, LLD, Kbuild, PGO, Polly, BOLT; Python packaging, pip, uv; bubblewrap, seccomp, namespaces, WASI/Wasmtime; GitHub Actions, GitLab CI, OCI, reproducible builds, and SLSA/in-toto.

## Submodule gate

Consider a pinned submodule only when a source checkout materially improves a reproducible workflow or focused code review. Before addition, record:
- official upstream and exact commit;
- repository size and update cadence;
- license, notices, and redistribution implications;
- why docs/links or a small standalone fixture are insufficient;
- CI/agent workflow that consumes it;
- update and removal process.

Submodules remain research inputs, never production dependencies. Do not modify upstream content. Do not clone large projects into the normal CI path.
