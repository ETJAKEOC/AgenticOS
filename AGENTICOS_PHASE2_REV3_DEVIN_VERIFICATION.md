# AgenticOS Phase 2 Revision 3 — Independent Verification Audit

**Document Identifier**: AOS-AUDIT-DEVIN-REV3-VERIFY
**Audit Date**: 2026-12-14
**Auditor**: Devin (independent verification; read-only)
**Repository**: `ETJAKEOC/AgenticOS`, branch `architecture/phase-2-reconciliation`
**Scope reviewed**: `29b4315` (Revision 2) → `2a5de45` (Revision 3.2). Changed files: `docs/BOOT_ARCHITECTURE.md`, `docs/BUILD_AND_ARTIFACT_ARCHITECTURE.md`, `docs/research/NATIVE_AND_DISTRIBUTED_BUILD_RESEARCH_REPORT.md`, `build/environments/builder-x86_64.env.json`, and three new `docs/reconciliation/` reports.
**Evidence labels**: `[FACT]` stated in repo at `2a5de45`; `[INFERENCE]` derived; `[EXTERNAL]` upstream behavior relied upon; `[CONTRADICTION]` two repo statements that cannot both be true.

---

## 0. Executive Verdict

**Revision 3 makes real progress on exactly the right problems** — PID 1 ownership, boot-attempt counting, watchdog fallback, verity-root binding, signing isolation — but it introduces a new class of defect: **the reconciliation and readiness reports assert contracts that do not exist in the canonical specification, and in at least one case assert the opposite of what the specification now says.**

The single most important finding:

> `docs/reconciliation/PHASE2_INDEPENDENT_AUDIT_RECONCILIATION.md` (finding D-2) records the accepted contract as "`agenticos-boot-stub` executes `boot.py` via `fork()` + `waitpid()`, **remaining permanent PID 1 supervisor**." `docs/BOOT_ARCHITECTURE.md` Rev3.2 instead selects **Option A: `execve()` replacement, `agenticos-sysd` becomes permanent PID 1, boot-stub is destroyed.** These are mutually exclusive process models. The Rev2 readiness report then lists "PID 1 stub wrapper permanence" as a VERIFIED resolved contract — a contract the Rev3.2 spec explicitly abandoned. `[CONTRADICTION]`

An operator signing off on Revision 3 today would be signing documents that disagree with each other about the most failure-critical component in the system.

**Final classification: REQUIRES FURTHER RESEARCH** — specifically (a) reconciliation of the contradictory PID 1 statements, (b) upstream verification of the boot-counting mechanism, and (c] confirmation that every "RESOLVED" claim in the readiness reports exists verbatim in a canonical spec.

---

## 1. PID 1 Failure Scenarios (Mission §1)

Two process models now coexist in the document set:

- **Model F (fork/supervise)** — recorded as the accepted D-2 contract in the reconciliation report: stub forks `boot.py`, `waitpid()`s, remains permanent PID 1.
- **Model E (execve)** — specified in `BOOT_ARCHITECTURE.md` Rev3.2 §2: stub does mounts/verify/pivot itself, then `execve("/usr/bin/agenticos-sysd")`; sysd is permanent PID 1.

Note also: the Rev3.2 boot diagram **no longer contains `boot.py` at all** — the Python discovery/verification script that Rev2 assigned rootfs discovery, dm-verity setup, and mounting to has silently disappeared from the boot path. Either the stub absorbed all of it (plausible for a "~150-line" binary doing dm-verity ioctls + two filesystem mounts + pivot_root — tight but conceivable) or the document lost a component. This is unstated. `[INFERENCE]`

| Scenario | Model F (fork/supervise) | Model E (execve → sysd) | Assessment |
|---|---|---|---|
| Python bootstrap crash | Survived: stub is PID 1, `waitpid` returns, stub can fall back to emergency shell — **if** that fallback is specified (it is not) | N/A — no Python in path, **unless** `agenticos-sysd` is the Python daemon the rest of the architecture describes ("Python System Services") | Model E removes the boot-time Python crash risk **only if sysd is native**. If sysd is Python, the crash risk is not removed — it is made *permanent* (see sysd crash row). Language of sysd is undefined → Critical ambiguity. |
| Native wrapper failure | PID 1 death = kernel panic. Inherent. | Same. | Inherent to any PID 1; mitigation is minimal code + formal verification — **no verification plan exists**. |
| Stage 1 service-manager crash | Impossible by construction: sysd-equivalent is a *child*; supervisor restarts it. Strongest property of Model F. | **Kernel panic.** PID 1 cannot be restarted by anything. A crashed `agenticos-sysd` = dead OS, regardless of how healthy Stage 2 services are. | Model E converts every sysd bug into a host panic. Acceptable only if sysd is tiny, verified, and restart-free by design — none stated. |
| Failed handoff (`execve` fails / `fork` fails) | `fork` failure → stub still PID 1 → can enter recovery path (unspecified). | `execve` failure → stub *remains* PID 1 in post-pivot state → must define fallback (emergency shell? re-exec? panic?). **Unspecified.** | Gap in Model E. |
| Child process exhaustion | Stub reaps only its direct children; sysd's children reparent to stub (PID 1) — stub must reap *arbitrary* descendants or zombies accumulate. `waitpid` loop must be `-1` any-child, not per-child. Spec says "handles SIGCHLD, process reaping" generically. | sysd is PID 1 → sysd must reap everything; orphaned grandchildren reparent to it. | Both workable; neither specifies reaping semantics for *descendants*, only direct children. Medium gap. |
| Unreaped zombies | Same as above. | Same. | Medium gap — needs "PID 1 reaps all descendants" contract. |
| Shutdown during initialization | Watchdog armed at handoff; shutdown path must disarm watchdog or machine resets mid-shutdown. Unspecified. | Same. | Gap in both — shutdown/reboot/halt syscall handling by PID 1 unspecified. |
| Stage 0 memory reclaimed | n/a | `execve` frees stub pages — claimed benefit `[FACT]`; true, execve replaces the mm. | Correct claim. |

**Verdict on §1:** process ownership is **not unambiguous**. The repository currently specifies two incompatible models and a readiness report that certifies the abandoned one. Whichever model survives, three contracts are still missing: (i) sysd's implementation language and crash semantics as permanent PID 1, (ii) `execve`-failure fallback, (iii) descendant reaping + shutdown handling.

---

## 2. Boot Rollback Failure Scenarios (Mission §2)

The Rev3.2 protocol: systemd-boot reads EFI var `AgenticOSBootTries` (default 3) → selects `agenticos-core-gen-N.efi` → Stage 0 decrements via efivarfs → sysd arms 60s `/dev/watchdog` → `sd_notify` readiness → reset counter to 3; on failure, next boot selects `gen-N-1.efi`. NVRAM failure → `boot_counter.json` on ESP.

| Scenario | Does fallback work? | Analysis |
|---|---|---|
| Watchdog reset | **Conditionally.** | `/dev/watchdog` requires a hardware watchdog device + kernel driver (`nowdt`, `i6300esb`, platform-specific). Many targets — including the Chromebook-class hardware and QEMU without `-watchdog` — have none. The "Path 5a software timeout" is issued *by sysd*; if sysd is hung in uninterruptible sleep or dead, **nobody reboots the machine**. No independent software timer (e.g., kernel `reboot=` timeout, UEFI `OsIndications` watchdog, bootloader timeout) is specified. High gap. |
| EFI variable write failure | **Partially.** | Fallback to `boot_counter.json` on the ESP is specified `[FACT]`. But: ESP is FAT — no integrity, no atomicity, attacker-writable if they have disk access; a stale/corrupt JSON's handling is unspecified; and two counter stores (NVRAM + file) can diverge — no reconciliation rule stated. Also, *who reads* the file counter is unstated (systemd-boot cannot parse JSON). Medium-High gap. |
| Boot-attempt counter corruption | **Unspecified.** | Garbage/absent EFI var handling: doc says "default: 3" — reasonable — but counter *decrement* racing two boots, or counter reset by an attacker with OS-level access post-compromise (a compromised Stage 1 can simply reset `AgenticOSBootTries` to 3 forever, entrenching a bad generation — rollback counters are only as trustworthy as the OS that resets them). Worth stating explicitly. Medium. |
| Readiness never arrives | **Yes, by design** — 60s watchdog or sysd-issued reboot → decrement → next boot tries N-1. Coherent *if* a watchdog or live sysd exists (see row 1). | Covered, conditional on hardware. |
| Previous generation missing | **No.** | systemd-boot selects `gen-N-1.efi`; if absent, firmware falls to next boot entry or fails — no third rung, no "skip missing" logic, no recovery-media path specified. High gap. |
| Both generations invalid | **No path specified.** | No emergency shell, installer, or failsafe entry is defined in the canonical boot doc (the old feasibility report's emergency shell was dropped). Critical gap. |
| Direct UKI boot without boot manager | **Rollback lost entirely.** | The multi-mode distribution table (direct UEFI, USB, GRUB2, iPXE, QEMU) survives from Rev3.0, but the tries-counter mechanism *requires* a boot manager that reads EFI vars and selects entries. A directly-executed `agenticos-core.efi` has no counter, no fallback, no generation selection. Rev3.2 does not reconcile distribution modes with the rollback protocol. High gap — either scope rollback to systemd-boot mode or specify per-mode fallback. |
| Power loss during generation activation | **Unsafe as stated.** | "Bootloader entry switches generation atomically" was already flagged; Rev3.2 still has no atomic-update protocol for ESP artifacts. Each generation is now a **whole UKI** (kernel+initramfs+signed cmdline+verity hash) — likely 100–300 MB on a FAT32 ESP with no atomic rename guarantee across power loss, no fsync contract, no partial-write detection before firmware attempts to execute a torn PE. High-Critical gap. |

**Mechanism correctness concern `[EXTERNAL, needs verification]`:** the doc states "systemd-boot reads EFI Variable `AgenticOSBootTries` … and selects `agenticos-core-gen-N.efi`." systemd-boot does not select entries based on arbitrary custom EFI variables. The real upstream mechanism is the **Boot Loader Specification Type #1 entry `tries-left` counting** (decremented by `systemd-bless-boot`, assessed at boot by `systemd-boot-check-no-failures`), which operates on `.conf` loader entries with its own EFI variable namespace — and its interaction with UKI images (vs. `linux`+`initrd` entries) must be verified against the target systemd-boot version. As written, the described mechanism is very likely not implementable as stated. This is a research item, not a detail.

Also unresolved from before: **where do the EROFS rootfs generations live?** Rev3.2 made generations = UKIs (`agenticos-core-gen-N.efi`), which silently retires the `rootfs-gen-N.erofs` + AOS-IMAGE model — or conflates them. If UKI-per-generation, ESP capacity and update atomicity become the constraint; if UKI-per-release + erofs-per-generation, the binding between a UKI's signed `.cmdline` verity hash and *which* erofs generation it authorizes needs one UKI per generation anyway. The document must pick one and say so.

---

## 3. Trust Chain Attack Scenarios (Mission §3)

| Substitution attempt | Prevented? | Basis / residual |
|---|---|---|
| UKI | **Yes, conditionally** | UEFI Secure Boot signature. Residual: key enrollment/ownership/recovery still an open operator question; no dbx/revocation or anti-rollback spec. |
| Kernel / initramfs / `.cmdline` | **Yes on direct-UEFI path** | All inside signed PE. Residual: chainload/iPXE modes — Rev2 reconciliation *claims* they are "marked untrusted recovery" but **no such marking exists in `BOOT_ARCHITECTURE.md`** `[CONTRADICTION between reconciliation claim and spec]`. External `LoadOptions` cmdline injection by a chainloader is a policy statement ("forbidden"), not an enforced property. |
| dm-verity root hash | **Yes — this Critical finding is genuinely resolved** | Hash inside signed `.cmdline` binds it to the UKI signature. Remaining spec gaps: verity *hash tree* location/size/authentication (tree itself can live on disk unauthenticated — acceptable, since root hash authenticates it — but must be stated), and per-generation binding. |
| Rootfs generation | **Yes, conditionally** | verity + signed cmdline per generation UKI. Residual: generation=UKI vs generation=erofs ambiguity (§2); ESP integrity. |
| Recovery image | **Unaddressed** | No recovery image is defined in the canonical spec; if one exists on ESP/USB it needs the same signing story. |
| Signing key | **Partially** | `agenticos-signer` isolation is now specified in `BUILD_AND_ARTIFACT_ARCHITECTURE.md` (workers/coordinator have "zero write access") — good. But: relationship between the *artifact* signing key and the *UEFI* signing key is unstated; whether `agenticos-signer` holds the UEFI key (HSM? offline? networked service?) is unspecified; "physically isolated signing service" is a label, not a mechanism (air-gap? separate host? HSM? network reachable?). Medium-High. |

Net: the trust chain is now *architecturally coherent on paper* for the direct-boot path. It still assumes — rather than specifies — key custody, ESP integrity, and the behavior of non-direct boot modes.

---

## 4. Recovery Independence (Mission §4)

| Stage 1 failure | Can Stage 0 recover? | Basis |
|---|---|---|
| Python runtime damaged | **Yes — improved.** Rev3.2 removes Python from the critical boot path entirely (boot.py gone). But "Python-native" remains in the doc header and embedded Python's role is now undefined — if Stage 0 still ships Python for recovery tools, its damage matters again. | Ambiguous; needs one sentence clarifying Stage 0's Python dependency. |
| Persistent state corrupted | **Claimed but not specified.** Reconciliation D-4 asserts upper layer on `/dev/disk/by-label/AOS-STATE` with `tmpfs` read-only fallback — **neither string appears in `BOOT_ARCHITECTURE.md`** `[CONTRADICTION]`. Even if added: tmpfs fallback gives an empty upper → no generations, no package DB → recovery shell only. Where generations/images physically reside remains undefined. | High. |
| OverlayFS cannot mount | Same as above — claimed tmpfs fallback absent from spec. | High. |
| Rootfs verification fails | **Weakened vs. Rev2.** The emergency shell that Rev2/earlier docs provided ("detects dm-verity hash mismatch, drops into emergency recovery shell") is **gone from the canonical boot doc**. What Stage 0 does on verity failure is now unstated — panic? halt? shell? Critical regression in the spec text. | Critical documentation regression. |
| Storage partially available | **Undefined.** No driver manifest, no degraded-mode spec (e.g., rootfs on disk A, state on disk B — what if B is gone?). | High. |
| Network unavailable | **Yes.** Core is offline by design. | OK. |
| Recovery metadata damaged | **Undefined.** `boot_counter.json` corruption, missing generation entries, ESP filesystem corruption (FAT has no journal — power loss → `fsck.vfat` needed in Stage 0; no FAT driver/fsck tool is listed in initramfs contents). | High. |

Stage 0 independence verdict: **improved in design intent (native stub, signed verity hash), but the canonical document no longer specifies the recovery behaviors that would demonstrate it.** Claims live in reconciliation reports; contracts do not live in the spec.

---

## 5. Subsystem Classification (Mission §5)

| Subsystem | Classification | Notes |
|---|---|---|
| UKI packaging / systemd-stub sections | **Architecturally coherent** | Upstream-supported; conditions: signing key lifecycle. |
| PID 1 / Stage 0→1 handoff | **Incomplete — internally contradictory** | Two incompatible models in-tree; sysd language/crash semantics undefined; execve-failure path missing. |
| Boot tries + watchdog rollback | **Coherent with conditions** | Direction correct; mechanism likely misattributed to systemd-boot (needs BLS tries-left verification); hardware watchdog not universal; ESP atomicity and missing-generation paths undefined; direct-boot mode has no rollback. |
| dm-verity trust chain | **Coherent with conditions** | Prior Critical resolved via signed `.cmdline` hash; hash-tree placement and per-generation binding still unspecified. |
| OverlayFS upper / persistent state | **Incomplete** | Contract asserted in reconciliation, absent from spec; generation store location still undefined. |
| Stage 0 recovery independence | **Incomplete** | Emergency shell dropped from canonical doc; several failure rows have no defined behavior. |
| Build fabric / signing isolation | **Coherent with conditions** | `agenticos-signer` boundary is real progress; untrusted-worker-output verification (rebuild-and-compare) and cache-key canonicalization remain unspecified. |
| Evidence taxonomy | **Incomplete** | Changelog claims reclassification of "all canonical specifications" — diff touched 3 files; other docs unchanged. Labels misapplied: design choices marked `UPSTREAM-SUPPORTED` (e.g., "100% self-contained Stage 0", the PID-1 execve rationale "matches dracut/systemd" is fine, but self-containment is a design claim, not an upstream fact). |
| Readiness/reconciliation reporting | **Fundamentally unsafe as currently written** | Reports mark items VERIFIED/RESOLVED that are absent from or contradicted by the specs they cite. If the operator signs based on these reports, sign-off ratifies phantom contracts. This must be fixed before any review. |

**Defined failure contract vs. demonstrated recovery:** everything in Rev3 is a *defined contract on paper*. Nothing is demonstrated — no QEMU boot test, no watchdog test, no ESP-update test, no efivarfs test exists or is claimed to exist. That is acceptable at PROPOSED status **only if** the docs stop short of implying verification; the readiness reports currently do not.

---

## 6. Remaining Critical Assumptions

1. **sysd implementation language.** If Python, Model E makes every sysd exception a kernel panic for the system's entire uptime — the exact failure mode Option C was invented to avoid, now permanent.
2. **systemd-boot tries mechanism.** Custom `AgenticOSBootTries` EFI var is almost certainly not a systemd-boot feature; BLS Type #1 `tries-left` is the real mechanism and its UKI compatibility is unverified.
3. **Generation = UKI or UKI+EROFS pair?** Unresolved; determines ESP sizing, update atomicity, and verity binding.
4. **Hardware watchdog availability** across the declared target matrix (Chromebook, generic x86-64, ARM64, PS4, QEMU).
5. **ESP write atomicity** for UKI/entry updates under power loss.
6. **Stage 0 contents after boot.py removal** — driver manifest, FAT/fsck capability, efivarfs, emergency shell: all unspecified.
7. **Where EROFS generations and the AOS-STATE upper physically live** and how Stage 0 enumerates them with a corrupt upper.

## 7. Exact Corrections Required

1. **Reconcile the PID 1 contradiction.** Pick Model E or Model F in `BOOT_ARCHITECTURE.md`, then update `PHASE2_INDEPENDENT_AUDIT_RECONCILIATION.md` D-2 and `PHASE2_REVISION2_READINESS_REPORT.md` row 6 to match. Delete "PID 1 stub wrapper permanence" as a resolved contract if Model E stands.
2. **State `agenticos-sysd`'s language and crash contract.** If Python: justify permanent Python PID 1 or add a native reaper/supervisor layer. Define `execve` failure fallback.
3. **Replace the custom EFI-var mechanism** with the actual upstream mechanism (verify BLS Type #1 `tries-left` + `systemd-bless-boot` semantics against the pinned systemd-boot version, including whether it supports UKI entries), or specify a custom bootloader component and its own spec.
4. **Restore the emergency-shell / verity-failure behavior** in `BOOT_ARCHITECTURE.md` — it was specified before and is now absent.
5. **Move the AOS-STATE/tmpfs upper-layer contract into `BOOT_ARCHITECTURE.md`** or remove the claim from the reconciliation/readiness reports. Same for `agenticos-thinlto-adapter` protocol details (named but unspecified) and `agenticos-signer` mechanism (HSM? host? reachable?).
6. **Define generation storage**: ESP layout, UKI-per-generation vs. shared-UKI+per-generation-erofs, ESP capacity budget, atomic update protocol (write-temp+rename+fsync, or A/B ESP partitions).
7. **Add missing-generation and both-invalid fallbacks**, plus a software reboot path independent of sysd liveness (kernel `reboot=` / bootloader timeout).
8. **Scope the rollback protocol per distribution mode** — state plainly that direct-UKI/USB/iPXE modes have no generation fallback unless a boot manager is present.
9. **Fix evidence labels**: reclassify design claims currently marked `UPSTREAM-SUPPORTED`; actually apply the 7-tier taxonomy to all canonical docs or narrow the changelog claim.
10. **Downgrade readiness reports** from "VERIFIED/RESOLVED" to "CONTRACT STATED — UNVERIFIED" until a QEMU boot test exists; add the missing test to the L4/L8 layers as a gate, not a claim.
11. **Reconcile `docs/` vs `DOCS/G/`** — the Rev3.0 detailed docs still describe the old boot.py/pivot_root flow and "zero-downtime rollback" claims; mark them superseded or update them.

## 8. Conclusion

Revision 3 correctly identified and attempted every weakness from the prior audit — that is real progress. But it solved them in a way that created a documentation-integrity problem equal to the original technical gaps: the canonical spec and the reports describing it now disagree on the PID 1 model, and multiple "RESOLVED" items exist only in reports.

**REQUIRES FURTHER RESEARCH** — narrowly scoped: (a) verify the systemd-boot/BLS tries-left mechanism and watchdog availability on declared targets, (b) reconcile the contradictory documents, (c) restore the dropped recovery-shell and upper-layer contracts into the spec. After those corrections, the architecture is plausibly **SAFE WITH CONDITIONS** for operator architectural review — with the standing condition that no recovery or trust claim be treated as demonstrated until the L4/L8 boot tests exist.

This audit does not authorize implementation.
