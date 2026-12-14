# AgenticOS Phase 2 — Independent Systems Feasibility & Security Audit

**Document Identifier**: AOS-AUDIT-DEVIN-PHASE2
**Audit Date**: 2026-12-14
**Auditor**: Devin (independent systems/security review; read-only)
**Repository**: `ETJAKEOC/AgenticOS`, branch `architecture/phase-2-reconciliation`, commit `17e4d47`, base `7cf8c64`
**Scope**: Phase 2 reports, ADRs, manifests, schemas, and supporting documentation. No repository modification, build, boot, or privileged operation was performed.
**Evidence labels**: `[FACT]` = directly stated in repository documents; `[INFERENCE]` = derived from stated design; `[EXTERNAL]` = upstream Linux/UEFI/dm-verity/OverlayFS/LLVM/SLSA behavior relied upon; `[HYPOTHESIS]` = unverified assumption.

---

## 1. Executive Security and Reliability Verdict

**Verdict: NOT READY for architectural sign-off in its current form; the design is directionally sound but contains at least one Critical trust-binding gap, several High-severity recovery-contract gaps, and a set of Medium specification omissions that must be resolved before `OPERATOR_APPROVED` is meaningful.**

The repository contains two divergent generations of architecture documentation:

- `docs/` — a deliberately hedged, distilled set that correctly labels nearly everything PROPOSED and lists open questions.
- `DOCS/G/` — the Revision 3 "detailed" reports, which make materially stronger claims ("100% self-contained", "cryptographically verifiable", "zero-downtime rollback", "SLSA Level 3", "100% Independent" recovery) that the underlying specifications do not yet support.

The stronger claims are the ones an implementer will build against. Several are currently **unfalsifiable as written** because the contracts they depend on (verity-root binding, generation metadata location, PID 1 handoff semantics, upper-layer filesystem identity, artifact signing identities) are absent.

**Bottom line**: nothing here is proven infeasible. The boot chain is *technically coherent as a sketch* — UKI + initramfs + dm-verity + EROFS + OverlayFS is a proven pattern family (NixOS-style immutable roots, Fedora IoT/silverblue-style ostree generations, ChromeOS-style verified boot). But the Phase 2 documents describe the *shape* of the system without the *contracts* that make it recoverable or trustworthy. Signing off now would approve claims, not a design.

---

## 2. Boot-Chain Review (Area A)

### 2.1 Documented chain

`UEFI → agenticos-core.efi (systemd-stub/EFI stub) → vmlinuz → initramfs /init (agenticos-boot-stub, PID 1 wrapper) → boot.py → dm-verity verify → EROFS mount at /sysroot → OverlayFS on /var, /etc → pivot_root → Stage 1 agenticos-sysd → Stage 2` [FACT: DOCS/G/BOOT_ARCHITECTURE.md §3.1]

### 2.2 Transition-by-transition findings

| # | Transition | Assessment | Severity |
|---|-----------|------------|----------|
| B1 | UEFI → UKI | systemd-stub UKI is a mature, real format (.linux/.initrd/.cmdline/.osrel/.pcrsig sections). Signing the PE covers all sections. **However**: Secure Boot key ownership, enrollment, revocation, and shim-vs-custom-key strategy are explicitly open questions [FACT]. Until resolved, "firmware → signed Core" trust boundary is undefined. | High |
| B2 | UKI → kernel | `.cmdline` is embedded and signed *if* the whole PE is signed. But the docs support boot via GRUB2/systemd-boot chainload, iPXE/HTTPBoot, and QEMU `-kernel/-initrd`. **Any boot path that lets an external loader supply or override cmdline breaks the signed-cmdline guarantee** — e.g., a chainloaded UKI typically inherits the *loader's* command line, not `.cmdline`, and a network-booted image fetched over HTTPS inherits TLS-to-a-server trust, not signing trust. The docs do not restrict which cmdline sources are permitted per distribution mode. | Critical (unresolved trust ambiguity) |
| B3 | kernel → initramfs `/init` | Standard. `/init` must be PID 1. Feasible. | — |
| B4 | `/init` wrapper → boot.py | **Ambiguity with kernel-panic consequences.** The docs say the stub is "PID 1 wrapper" that "launches Python-native boot script (boot.py)" [FACT]. They never state whether boot.py `exec`s (becoming PID 1, destroying the reaping wrapper — reintroducing the exact Option-A failure mode the design rejected) or is forked as a child (leaving the stub as permanent PID 1 supervisor of all of Stage 1 — making Stage 1 *dependent* on a Stage 0 component for the entire uptime). Both readings are defensible; one is fatal to the stated rationale, the other contradicts "Stage 0 hands off and is done." Must be specified. | Critical |
| B5 | boot.py → storage | "discovers root partition (NVMe/SATA/USB/Network)" [FACT]. Static initramfs has no udev; enumeration must be hand-rolled over `/sys/block` plus driver coverage. Built-in drivers are listed only as "Core storage (NVMe/AHCI SATA), basic USB HID, framebuffer" [FACT: feasibility report §2.1]. USB *storage*, network boot NICs, and whatever filesystem hosts the persistent upper/work directories are not enumerated. If the upper filesystem driver is a module, boot dead-ends. | High |
| B6 | boot.py → dm-verity | "verifies dm-verity hash" [FACT]. dm-verity is a device-mapper target: it requires (a) kernel `CONFIG_BLK_DEV_DM`+`CONFIG_DM_VERITY` [present in proposed config], (b) userspace code issuing `DM_DEV_CREATE`/`DM_TABLE_LOAD` ioctls or linking libdevmapper inside the static initramfs, (c) a **hash tree + root hash stored somewhere the attacker cannot rewrite**. The docs never say where the verity root hash lives, how it is authenticated, or how it binds to the signed UKI. If the hash/metadata sits on the same writable disk as the rootfs, dm-verity detects *accidental* corruption but provides **zero protection against an attacker who can rewrite both image and metadata**. This is the single most important missing trust anchor in the entire design. | Critical |
| B7 | dm-verity → EROFS mount | EROFS-on-device-mapper-verity is a known-working combination [EXTERNAL]. Mount options, `ro` enforcement, and norecovery semantics unspecified but low-risk. | Low |
| B8 | EROFS → OverlayFS | The docs say boot.py "mounts OverlayFS writable layer to /sysroot/var and /sysroot/etc" [FACT]. Technically, overlaying *subdirectories* of the root is workable, but the design never states: (a) which block device backs the upper/work directories, (b) that upper must live **outside** the read-only lower (it cannot live inside `/var/agenticos` of the EROFS image itself — circular), (c) the upper filesystem type and its own integrity/journal story, (d) what happens when the upper filesystem is corrupt or missing. "Missing or damaged persistent OverlayFS upper layer" is listed as a failure mode in scope but has **no specified detection or recovery contract** in any document. | Critical |
| B9 | OverlayFS → pivot_root/switch_root | `pivot_root` requires the new root to be a mount point and the old root to be under it; standard practice is a merged overlay at `/` (or switch_root). The docs' "mount overlay onto /sysroot/var and /sysroot/etc, then pivot_root" implies either multiple nested overlays or an overlay-at-root they didn't describe. Feasible but underspecified; also `/proc`, `/sys`, `/dev` must be re-populated post-pivot — unmentioned. | Medium |
| B10 | Stage 0 → Stage 1 handoff | "Handoff to Stage 1 System Supervisor" / `agenticos-sysd` [FACT]. Never specified: exec vs. supervise relationship (see B4), whether Stage 1 is PID 1's child or replaces it, how Stage 0's emergency shell is reached if Stage 1 fails *after* handoff (is there a watchdog? a failsafe target? a boot-count/tries counter like Android bootloader or systemd-boot `tries-left`?), and how a failed Stage 1 boot returns to Stage 0 recovery rather than panic-looping. **No boot-attempt counter or automatic fallback-to-previous-generation mechanism is specified anywhere.** | Critical |
| B11 | Stage 1 → Stage 2 | Userland handoff; low architectural risk; out of audit depth. | — |

### 2.3 Internal inconsistencies found

- `docs/feasibility/BOOT_AND_FILESYSTEM_FEASIBILITY_REPORT.md` §5 claims recovery "100% Independent (UKI is self-contained)" for corrupted rootfs — true only if Stage 0 contains *all* drivers needed to reach the persistent store and a recovery shell. A UKI with only NVMe/AHCI/USB-HID built in cannot recover a system whose data disk is on USB storage, an SD reader, or a network mount without those drivers.
- The same report offers "static emergency Python 3 interpreter to repair Stage 1 virtualenvs" as the broken-Python-runtime recovery path. That reintroduces a large interpreted attack/failure surface into the recovery path — the same class of risk used to justify `agenticos-boot-stub` over Python PID 1.
- `DOCS/G/BUILD_AND_ARTIFACT_ARCHITECTURE.md` §4 gives `artifact_sha256` example `e3b0c44...b855` — that is the SHA-256 of the **empty string**, i.e., a placeholder presented inside a "machine-readable" example. Cosmetic, but symptomatic of documentation that has not been through technical review.
- `build/environments/builder-x86_64.env.json` likewise carries the empty-hash digest as the container image digest and invents a target triple `x86_64-agenticos-linux-erofs` that no toolchain defines. These are labeled `proposal-only`, which is honest, but they must not be mistaken for verified inputs to reproducibility claims.

### 2.4 Stage 0 independence assessment (Area A, required question)

**Can Stage 0 become dependent on a failed Stage 1 component?** Structurally no — Stage 0 is the UKI and does not execute Stage 1 code before verification. **But three reverse dependencies exist:**

1. **PID 1 permanence** (B4/B10): whichever process is PID 1 after handoff supervises forever. If `agenticos-boot-stub` remains PID 1, Stage 1's liveness is hostage to a 150-line Stage 0 binary; if boot.py/sysd becomes PID 1, the reaping guarantee the stub was created for is void.
2. **Upper-layer state**: Stage 0 recovery operations (selecting generations, repairing packages) will need to read/write the persistent upper filesystem whose health Stage 0 cannot verify (no spec for fsck/journal replay of the upper, no spec for a minimal read-only recovery view of generations that bypasses the possibly-corrupt upper).
3. **Generation metadata location**: "Updates deploy new EROFS image generations into `/var/agenticos/generations/gen-N.erofs`" [FACT]. If that path is on the overlay upper, then Stage 0 boot depends on the upper filesystem being mountable before it can even enumerate generations — and a corrupt upper may make *all* generations unbootable even though the EROFS images themselves are intact. Generation metadata and images should live on a separately verified store, or this must be explicitly resolved.

---

## 3. Failure-Mode Matrix (Area B)

Legend: **D**=detector, **H**=handler, **P**=state preserved, **B**=can boot, **R**=recoverable unassisted, **RB**=defined rollback. "—" = not specified in any reviewed document.

| # | Scenario | D | H | P | B | R | RB | Gap severity |
|---|----------|---|---|---|---|---|---|-----------|
| 1 | Corrupt EROFS image | dm-verity hash mismatch at boot.py verify step | emergency shell per feasibility report §5 | prior generations if metadata intact | Yes (Stage 0 UKI boots) | Only if generation-selection + alternate-image path exists — **unspecified** | "select gen-N-1" asserted; mechanism undefined | **Critical** — no defined path from emergency shell to a working generation |
| 2 | Missing/damaged OverlayFS upper | — | — | — | Possibly (if upper optional — undecided) | **No contract** | — | **Critical** |
| 3 | Invalid dm-verity metadata | table-load ioctl failure | — | — | — | — | — | **Critical** — undetectable-as-specified if hash source unauthenticated (B6) |
| 4 | Missing storage driver | mount/enum failure | — | initramfs only | No | Manual rebuild of UKI required | — | High — driver manifest per target undefined |
| 5 | Failed rootfs mount | boot.py exception → PID 1 dependent | kernel panic or emergency shell depending on B4 resolution | UKI | Stage 0 yes | — | — | High |
| 6 | Python bootstrap exception | — | — | — | **Kernel panic** (Python as PID 1 or child-of-PID-1 crash) | No automatic fallback specified | — | **Critical** — the design's own analysis says "Uncaught Python Exception triggers immediate kernel panic" then places boot-critical logic in Python anyway with no watchdog |
| 7 | Native PID 1 wrapper failure | — | — | — | Kernel panic (inherent to PID 1) | No | — | Inherent; mitigated only by keeping wrapper ~150 LOC and formally verifying it — **verification plan absent** |
| 8 | Power loss during package install | — | — | — | — | — | — | **Critical** — AOS-PKG transaction semantics explicitly "undecided" [FACT: PACKAGE_ECOSYSTEM.md] |
| 9 | Power loss during generation activation | — | — | — | — | — | "atomic" claimed for *bootloader entry switch*; ESP/bootloader-config writes are not atomic and no journal spec exists | **Critical** |
| 10 | Interrupted configuration update | git-based rollback claimed for `/etc/agenticos` | `git checkout` | git history | — | Partial: non-git-tracked files, DB state, package DB not covered | Config-only | High — conflates config rollback with system rollback |
| 11 | Failed system upgrade | — | — | — | — | — | "rollback simply selects gen-N-1" — but upper-layer state (package DB, migrated configs, logs) is **not** rolled back; new lower + stale upper = undefined composite state | **Critical** |
| 12 | Corrupt package database | — | — | — | — | — | — | High — no spec; CAS claim ("Content-Addressed Store") doesn't imply recoverable metadata |
| 13 | Unavailable network | n/a | n/a | n/a | Yes (core is offline) | Yes for core | — | OK for core; iPXE/HTTPBoot mode impossible by definition |
| 14 | Invalid boot configuration | — | — | — | — | — | — | High — no config validation, no tries-counter fallback, no "last-known-good" boot entry spec |
| 15 | Failed recovery attempt | — | — | — | — | — | — | **Critical** — no spec; no serial-console fallback guarantees, no second-stage recovery media path defined |

### Missing recovery contracts (explicit list)

1. **Boot-attempt counting / automatic rollback**: no `tries-left`-style mechanism (UEFI BootNext, systemd-boot entry tries, Android bootloader slot metadata) is specified. Without it, a bad generation that *mounts* but fails in Stage 1 will panic-loop forever; a generation that fails *verification* needs a defined path to the next candidate.
2. **Generation metadata store**: location, format, integrity protection, and enumeration procedure for `gen-N.erofs` images are unspecified.
3. **Upper-layer filesystem contract**: device, filesystem, fsck/replay policy, behavior on corruption, and whether Stage 0 recovery can bypass it.
4. **verity root-of-trust**: where the dm-verity root hash lives and what authenticates it.
5. **Package transaction semantics**: install/update/remove atomicity, interrupted-transaction detection, DB rebuild path.
6. **Definition of "rollback" per layer**: the documents use "rollback" for at least four different operations — package-generation symlink flip (feasibility §5), EROFS image generation switch (BOOT §3.2), git config revert (feasibility §5), and "full system recovery" (SECURITY_ARCHITECTURE.md) — without ever defining which state each covers or how they compose. **This is the conflation the audit brief asked to identify, and it is real.**

---

## 4. Trust-Boundary Analysis (Area C)

### 4.1 Boundary inventory vs. specification status

| Boundary | Claimed control | Specified mechanism | Gap |
|----------|----------------|--------------------|-----|
| Firmware → signed Core | Signed UKI | PE/Authenticode signature | Key ownership/enrollment/revocation = open question; shim vs. custom PK; no anti-rollback counter spec |
| Core → rootfs integrity | dm-verity | kernel dm-verity | **Root hash provenance unauthenticated/unspecified (Critical)** |
| UKI cmdline integrity | Signed `.cmdline` | section inside signed PE | Only holds on direct-UEFI path; chainload/iPXE paths unspecified |
| Build worker → artifact | "content-addressed", "no implicit trust" | SHA-256 CAS, manifest digests | **Integrity ≠ correctness**: a compromised worker returning malicious backend objects produces a correctly-hashed malicious artifact. No verification/rebuild-before-sign step specified. Coordinator that signs is the single point of trust failure. |
| Coordinator → publication | SLSA L3 provenance claim | in-toto/SLSA predicate "adopted" | L3 requires a hardened build platform definition; self-hosted/ephemeral worker isolation unspecified. The manifest schema itself labels the artifact manifest "non-authenticating" and makes `signature` and `provenance` **optional** fields — the checked-in contract does not require what the Rev3 docs claim. |
| Artifact → OS consumption | "verify signatures and attestations at consumption" | — | No verifier spec: which keys, which keyring ships in Stage 0, rotation, offline verification |
| Secrets | "scoped, short-lived, excluded from logs" | one sentence | No secret store, injection, or worker-secret-isolation design |
| AI agent → system | "Agents propose; deterministic policy disposes"; No Self-Overwrite | policy plane + dual-auth | Policy plane lives in Stage 1 (mutable overlay!). A compromised Stage 1 could rewrite `/etc/agenticos` policy state that survives generation rollback. No spec for policy-state integrity anchoring to the immutable lower. |

### 4.2 Can the Build Fabric publish a malicious artifact the OS trusts?

**Yes, under the current documentation.** The chain `worker output → coordinator link → signed UKI/EROFS → Stage 0 verifies only dm-verity (image self-consistency), not provenance` means: if the coordinator's signing key is reachable by the build pipeline, or if a compromised worker's output is linked and signed without independent verification, the OS will boot it — dm-verity will happily verify a malicious image because the verity hash is *generated at build time from that same image*. dm-verity protects against post-build modification; it does not authenticate build-time intent. The only thing standing between a malicious build and a trusted boot is (a) signature on the UKI and (b) whatever verifies provenance at consumption — and (b) is unspecified while (a)'s key management is an open question.

**Minimum trust assumptions that must be documented before sign-off:**

1. UKI signing key custody, enrollment path, revocation, and anti-rollback strategy.
2. dm-verity root hash storage and authentication binding to the signed UKI.
3. Which component signs AOS-IMAGE/AOS-CORE artifacts, where that key lives, and whether build workers can ever reach it (required answer: never — signing must be a separate, hardened step).
4. Whether backend ThinLTO/object outputs are treated as untrusted and verified (reproducible rebuild, deterministic re-link + compare, or trusted-worker attestation) before signing.
5. The verifier that Stage 0 (or AOS-PKG) runs on downloaded artifacts: keyring location, signature format, attestation requirement, offline behavior.
6. Coordinator compromise model: what a malicious coordinator can cause (it can lie about manifests and ordering; it cannot forge signatures if keys are isolated — state this explicitly).

---

## 5. Distributed Build Fabric Threat Model (Area D)

### 5.1 What the docs get right

- Explicitly warns against assuming "remote compiler" compatibility; requires adapters preserving command lines, toolchain version matching, failure/retry semantics [FACT: docs/DISTRIBUTED_BUILD_FABRIC.md, NATIVE_OPTIMIZATION_RESEARCH.md].
- Cache keyed on "all semantic inputs, toolchain, target, environment, configuration, profiles" — correct instinct.
- Workers disposable; coordinator reassigns incomplete jobs; CAS preserves finished work [FACT: research report §4].

### 5.2 What is missing or wrong

1. **No remote-execution protocol exists or is specified.** Kbuild `CONFIG_LTO_CLANG_THIN_DIST` produces *local* Makefile invocations of `clang` backend jobs emitting `.thinlto-native.o` [EXTERNAL + FACT: research register]. LLVM DTLTO uses an LLD distributor callback consuming a JSON job description [EXTERNAL]. Neither is a network protocol; a coordinator must implement task serialization, staging of bitcode+indexes+response files, output collection, and final-link orchestration. The docs acknowledge adapters are needed but do not specify the task contract (inputs, outputs, exit semantics, partial-failure, idempotency, cancellation) that DISTRIBUTED_BUILD_FABRIC.md itself demands for "build tasks" generically.
2. **Toolchain equivalence is stronger than stated.** "Strict match: Clang/LLVM major.minor" [FACT] understates it: ThinLTO bitcode embeds producer version; LLD/plugin versions, libc/sysroot, target CPU features, and even file paths in debug info affect outputs. Reproducibility across heterogeneous workers (EPYC vs. Celeron vs. CI VM) is plausible for *correctness* only if the toolchain container is bit-identical — which the env manifest gestures at via image digest but does not enforce (placeholder digest, see §2.3).
3. **Untrusted-output problem unaddressed** (§4.2). A backend job returning a malicious `.o` is indistinguishable from a correct one by hash.
4. **Cache poisoning**: CAS prevents *accidental* cross-contamination only if the key canonicalization is specified (sorted inputs, normalized paths, full flag vector, profile hashes). Not specified.
5. **Coordinator compromise**: coordinator sees all source and can reorder/fabricate task results; if it also triggers signing, game over. Signing must be outside coordinator trust domain — unstated.
6. **Worker identity/registration**: "no implicit trust from host identity alone" is asserted; no enrollment, attestation, or capability-proof mechanism is specified.
7. **SLSA L3 overclaim**: L3 requires hardened build platforms preventing tampering *during* the build. Disposable OCI containers on shared/self-hosted workers do not automatically satisfy this; the claim needs a per-platform SLSA level assessment, not a blanket L3.

### 5.3 What must be specified before implementation

- Task ABI for both Kbuild THIN_DIST and DTLTO paths (or an explicit decision to support only one).
- Worker enrollment/attestation and result-verification policy.
- Signing-service isolation boundary.
- Cache-key canonicalization spec.
- Failure semantics: retry limits, poison-task detection, partial graph rebuild, cancellation propagation.
- Reproducibility acceptance test (two independent worker sets → bit-identical artifact) as an exit criterion.

---

## 6. EROFS and Generation Management (Area E)

Findings in §3 rows 8–11 and §2.2 B8–B10 apply. Additional points:

- **EROFS selection is asserted, not evidenced.** "20–30% faster random read" vs SquashFS is repeated as fact [FACT: feasibility §4, REV3 change report] with no benchmark on target hardware — the canonical `docs/` correctly labels EROFS "a candidate requiring compatibility and performance evaluation," but DOCS/G hardens it into a decision (ADR-0013). On a Celeron N3060-class target with decompression on the boot path, the CPU cost of LZ4/LZMA may dominate any I/O gain; this is measurable and currently unmeasured.
- **OverlayFS upper on flash**: EROFS is chosen partly for "fixed-size output block allocation optimized for flash/SSD" — but the *writable* upper (ext4/btrfs/xfs — unspecified) takes all the write amplification. No wear-leveling, `sync`/`data=` mode, or fsync-policy spec for package DB and git config store.
- **Rollback conflation** (detailed in §3): package rollback ≠ config rollback ≠ app rollback ≠ boot-generation rollback ≠ full recovery. The architecture needs a state-layer matrix: for each layer, what is versioned, where the version pointer lives, what authenticates it, and what a rollback does to the other layers. Currently only the boot-generation layer has even a sketch.
- **Configuration migration**: no forward/backward migration contract for `/etc/agenticos` across generation switches.
- **dm-verity + OverlayFS interaction**: file deletion/copy-up semantics under overlay on verity-verified lower are fine technically, but whiteouts and opaque dirs must survive generation rollback — unspecified.

---

## 7. Artifact Integrity and Provenance Assessment

- Checked-in `artifact-manifest.schema.json` is honest: "non-authenticating artifact discovery record," optional signature/provenance [FACT]. **This contradicts** `DOCS/G/BUILD_AND_ARTIFACT_ARCHITECTURE.md` and `ENGINEERING_INFRASTRUCTURE_CONTRACTS.md`, which claim "signed SHA-256 manifest.json" and SLSA L3 as design commitments. The canonical contract is weaker than the Rev3 narrative — resolve which is authoritative before sign-off.
- `manifest.json` example uses `reproduction_command` with `docker run` — fine — but reproducibility claims require the builder image to be content-addressed by digest; the env manifest's digest is a placeholder (§2.3).
- No specification of: signature format (sigstore/cosign vs. PKCS#7 vs. raw), keyring distribution into Stage 0/AOS-PKG, transparency log use, or verification-at-consumption procedure.
- `validation` array permits `NOT_RUN` results in a published manifest — acceptable if consumers are required to check, but no consumer policy exists.

---

## 8. Critical Missing Contracts (consolidated)

1. **verity-root authentication** — where the dm-verity root hash lives and what signs/binds it. *(Critical)*
2. **PID 1 handoff semantics** — who is PID 1 after Stage 1 starts; zombie reaping owner; Stage 0 liveness role. *(Critical)*
3. **Boot-attempt/fallback state machine** — generation tries counter, automatic last-known-good selection, path from failed Stage 1 back to Stage 0 recovery. *(Critical)*
4. **Generation metadata + image store layout** — block-device map: ESP/UKI, rootfs images, verity metadata, persistent upper, recovery area. *(Critical)*
5. **Upper-layer filesystem contract** — device, fs type, corruption behavior, recovery bypass. *(Critical)*
6. **Package transaction semantics** — AOS-PKG atomicity, interrupted-install detection, DB rebuild. *(Critical for reliability; currently "undecided")*
7. **Signing/provenance authority model** — who signs, where keys live, worker/coordinator isolation, consumer verifier. *(Critical for trust)*
8. **Rollback layer matrix** — per-layer rollback definitions and cross-layer consistency rules. *(High)*
9. **Kernel cmdline policy per boot mode** — which loaders may supply cmdline; iPXE/HTTPBoot trust basis. *(High)*
10. **Build-fabric task ABI + result verification** — protocol, untrusted-output handling, cache-key canonicalization. *(High)*
11. **Stage 0 driver manifest** — required built-in drivers per declared hardware target incl. USB storage, NICs for network boot, upper-fs driver. *(High)*
12. **Reproducibility acceptance criteria** — bit-identical rebuild test, toolchain pin enforcement. *(Medium)*
13. **Secure Boot lifecycle** — key ownership, enrollment, revocation/dbx, shim decision, measured-boot/TPM optionality. *(High, acknowledged as open)*
14. **Emergency-shell specification** — capabilities, storage access, generation selection UI, serial/console guarantees, repair-media path. *(High)*

---

## 9. Prioritized Remediation Requirements

**Critical (must resolve before `OPERATOR_APPROVED`):**

- R1. Specify and justify the PID 1 ownership chain through the handoff; add a boot-attempt counter and defined fallback-to-previous-generation behavior.
- R2. Define the block-device/layout map and the authenticated location of dm-verity root hashes; state explicitly what protects the hash store.
- R3. Resolve the Stage 0 ↔ Stage 1 dependency questions (B4, B8, B10) so Stage 0 recovery provably works with a corrupt/missing upper and with all Stage 1 components absent.
- R4. Defer or specify AOS-PKG transaction semantics; until then, remove "zero-downtime rollback" and "100% independent" recovery claims from DOCS/G or mark them unverified hypotheses.
- R5. Define artifact signing authority: isolated signing step, key custody, consumer verification path; downgrade SLSA L3 claim to per-platform assessed level.

**High:**

- R6. Reconcile `docs/` vs `DOCS/G/` divergence — pick one canonical claim set; the cautious `docs/` set should govern until contracts exist.
- R7. Specify kernel-cmdline trust per distribution mode; forbid unsigned cmdline override paths.
- R8. Build-fabric: specify task ABI, untrusted-worker output verification (rebuild-and-compare or attested-trusted-workers), cache canonicalization, and coordinator-compromise boundaries.
- R9. Stage 0 driver manifest per target; define minimum recovery shell capabilities.
- R10. Replace placeholder digests/triples in `build/` manifests or mark them explicitly non-normative.

**Medium:**

- R11. EROFS decision → benchmark gate on target hardware before ADR-0013 finalization.
- R12. Upper-fs write policy (fsync/data mode), secrets-at-rest story, policy-state anchoring to immutable lower.
- R13. Config migration contract across generations; define app-level rollback separately from image rollback.
- R14. iPXE/HTTPBoot mode: either specify pinned-key HTTPS + signed-image verification or mark network boot as unsigned-recovery-only.

**Low:**

- R15. Fix the empty-hash example in `manifest.json` documentation; add "proposal" watermarks to example payloads.
- R16. Cross-reference canonical `docs/` and `DOCS/G/` sets to prevent future divergence.

---

## 10. Questions Requiring Operator Decisions

1. **PID 1 model**: Should `agenticos-boot-stub` remain PID 1 permanently (supervising Stage 1), or should Stage 1's `agenticos-sysd` become PID 1 after handoff (accepting that Python/exec must handle reaping)? This decision determines the entire failure model.
2. **Root-of-trust depth**: Is dm-verity-with-authenticated-root-hash sufficient, or is measured boot (TPM PCRs) / remote attestation in scope? Affects Stage 0 complexity and hardware targets.
3. **Generation metadata authority**: Should generation selection live in the bootloader (systemd-boot entries on ESP), in a signed metadata file, or in Stage 0 code scanning a dedicated partition?
4. **Upper-layer integrity**: Is the persistent upper trusted (ext4, fsck-repaired) or must it be verified/limited (e.g., dm-verity on data, or minimized to a CAS with its own manifest)?
5. **SLSA target level**: Which build platforms are actually intended (GitHub-hosted, self-hosted, mixed)? SLSA level must be claimed per platform.
6. **Worker trust model**: Are build workers mutually distrusting (verify everything) or semi-trusted (attested enrollment)? Determines whether rebuild-and-compare is mandatory.
7. **Recovery media**: Is there a physical/USB recovery path, or must Stage 0 alone suffice? Determines emergency-shell requirements.
8. **Which doc set is canonical**: `docs/` (hedged) or `DOCS/G/` (Rev3 detailed)? They currently disagree on claim strength.
9. **Network boot**: Is iPXE/HTTPBoot a supported production mode or an installer/recovery convenience? If production, it needs a defined trust chain.
10. **Rollback scope promise**: What, exactly, does the operator expect "rollback" to cover — packages, config, applications, boot generation, or full system? Each needs a separate contract.

---

## 11. Conclusion

The Phase 2 documentation is honest about its PROPOSED status and commendably hedged in `docs/`; the Rev3 reports in `DOCS/G/` drift into asserting guarantees (self-contained recovery, cryptographic verifiability, zero-downtime rollback, SLSA L3) that the specified mechanisms cannot yet deliver. The boot chain is *buildable* — every component named exists upstream — but the trust bindings, state layouts, failure contracts, and PID-1 semantics that make it *recoverable and trustworthy* are absent.

**Classification: SAFE AFTER DOCUMENTATION AND DESIGN CORRECTIONS** — leaning toward **REQUIRES FURTHER SECURITY/FEASIBILITY RESEARCH** on items R1–R5 if the operator intends the strong claims in DOCS/G to stand. It is not "NOT READY" in the sense of flawed direction; it is not ready for sign-off because sign-off would ratify unspecified contracts.

This audit does not authorize implementation.
