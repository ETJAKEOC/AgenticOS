# Package Ecosystem

**Status: PROPOSED taxonomy.** Package formats and transaction mechanisms remain undecided.

| Class | Intended contents | Lifecycle questions |
|---|---|---|
| **AOS-CORE** | Kernel, UKI, initramfs, boot and recovery components | Boot slot selection, signing, rollback, compatibility |
| **AOS-PY** | Python applications, libraries, skills, developer tools | Wheel/interpreter compatibility, application isolation, data migration |
| **AOS-NATIVE** | Native executables, shared libraries, system dependencies | ABI, libc, CPU ISA, dependency closure, signing |
| **AOS-IMAGE** | Complete filesystem generations and bootable images | Image identity, update transport, verification, activation, recovery |

AOS-PKG may provide a unified discovery/interface while delegating to distinct transaction and installation mechanisms. That is a proposal, not a shared database or atomic transaction assumption.

## Python responsibilities

- `pip` installs Python distributions into an explicitly selected Python environment; it is not an OS package manager.
- `uv` is a candidate Python project/environment/package workflow tool; exact project policy must be researched and versioned.
- Isolated app environments can reduce dependency interference but do not replace native OS libraries, kernel drivers, trust policy, or system update/rollback.
- Native wheels still have ABI, platform, and CPU-feature compatibility constraints.
- The OS layer owns system files and lifecycle; Python tools must not silently mutate the immutable base or bypass policy.

## Open design requirements

Define dependency resolution, signing, reproducibility, install locations, user/system scope, conflict handling, migrations, removal, offline operation, downgrade, and recovery separately for each artifact class before implementation.
