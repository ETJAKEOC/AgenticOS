# AgenticOS Phase 2 Revision 4 — Adversarial Failure, Recovery & Trust-Boundary Audit

**Document Identifier**: AOS-AUDIT-DEVIN-REV4
**Audit Date**: 2026-12-14
**Auditor**: Devin (independent adversarial review; strictly read-only)
**Repository**: `ETJAKEOC/AgenticOS` — `github.com/ETJAKEOC/AgenticOS`
**Branch**: `architecture/phase-2-reconciliation`

## 0. Commit and Scope Verification

| Item | Verified value |
|---|---|
| Revision 3 baseline (given) | `2a5de45486da9a421072beace80ce184ccbf056d84308f2fc3b7a1bd4f6cc7b4` — confirmed as prior HEAD |
| **Actual Revision 4 commit** | **`eedfdf30ae46b2dbd694c5789cca3de678fe1d9e16a7ae08aef703c07fa4c5ce`** — `docs(phase-2-rev4): complete switch_root initramfs transition, systemd-boot tries-left counter, and Revision 4 readiness report` (2026-12-14) — confirmed as current HEAD, working tree clean |
| Files changed `2a5de45..eedfdf3` | `docs/BOOT_ARCHITECTURE.md` (rewritten to Rev4.0), `docs/reconciliation/PHASE2_REVISION4_CHANGELOG.md` (new), `docs/reconciliation/PHASE2_REVISION4_READINESS_REPORT.md` (new), `AGENTICOS_PHASE2_REV3_DEVIN_VERIFICATION.md` (my prior audit, committed) |
| Files inspected at `eedfdf3` | `docs/BOOT_ARCHITECTURE.md`, `docs/reconciliation/PHASE2_REVISION4_{CHANGELOG,READINESS_REPORT}.md`, `docs/reconciliation/PHASE2_INDEPENDENT_AUDIT_RECONCILIATION.md`, `docs/reconciliation/PHASE2_REVISION{2,3}_READINESS_REPORT.md`, `docs/reconciliation/PHASE2_REVISION3_CHANGELOG.md`, `docs/BUILD_AND_ARTIFACT_ARCHITECTURE.md`, `docs/feasibility/BOOT_AND_FILESYSTEM_FEASIBILITY_REPORT.md`, `docs/AGENTICOS_ARCHITECTURE_SPEC.md`, `docs/SECURITY_ARCHITECTURE.md`, `docs/DEVELOPMENT_ROADMAP.md`, `build/environments/builder-x86_64.env.json`, plus full-repo grep for `switch_root|pivot_root|boot.py|AOS-STATE|tmpfs|emergency|sysd|fork|waitpid|tries` |

**Note on `DOCS/`**: `DOCS/G/*` and `DOCS/{C,D}/*` are **untracked local files** (not in any commit; `.gitignore`d per `INFRASTRUCTURE_VALIDATION_REPORT.md`). They still contain the superseded `pivot_root`/`boot.py` flow on disk. They are excluded from repo-consistency findings below but remain a local confusion hazard.

**Assumptions under test** (per mission §1): storage failure, power loss at any write boundary, firmware/NVRAM misbehavior, absent or malfunctioning watchdog, malformed Stage 0 metadata, Stage 1 crashes, corrupted recovery images, signing-key compromise, inconsistent boot configuration, zero network.

**Evidence discipline**: every finding is `[DOCUMENT]` (stated/contradicted in repo text), `[UPSTREAM]` (verifiable against Linux/systemd/UEFI/dm-verity documentation — flagged where it needs pinned-version verification), or `[SCENARIO]` (logical consequence, not experimentally demonstrated). **No failure below has been experimentally demonstrated; all are contract-level analysis.**

---

## 1. What Revision 4 Actually Fixed (credit where due)

- **`pivot_root` → `switch_root`**: Correct upstream catch — `pivot_root(2)` does fail on initramfs roots; `switch_root` is the standard initramfs transition. `[UPSTREAM]`
- **Boot counting mechanism**: Replaced the invented `AgenticOSBootTries` EFI variable with systemd-boot's real filename-encoded tries-left scheme (`agenticos-gen-N+3.efi` → `+2` → bless removes suffix). This is the genuine upstream mechanism family (Boot Loader Specification boot assessment). `[UPSTREAM — mechanism family correct; application to bare `.efi` UKI entries needs pinned-version verification]`
- **`execve` failure fallback**: now specifies console log + emergency shell. `[DOCUMENT]` (but see W1-F3 — technically confused)
- **dm-verity table parameters**: first concrete device-mapper table spec, with separate `AOS-HASH` hash device. `[DOCUMENT]` (parameter-level defects remain, W4)
- **AOS-STATE upper device**: `/dev/disk/by-label/AOS-STATE` now appears in the boot diagram. `[DOCUMENT]` (tmpfs fallback still absent from spec)
- **Placeholder digest**: `sha256:PLACEHOLDER_AWAITING_BUILDER_IMAGE_BUILD` replaces the empty-string hash. `[DOCUMENT]`

---

## 2. Workstream A — PID 1 Failure Analysis

Model under test: `agenticos-boot-stub` (PID 1, initramfs) → `switch_root("/sysroot","/usr/bin/agenticos-sysd")` → `agenticos-sysd` permanent PID 1.

| # | Failure | Detection | Containment | Recovery | Severity |
|---|---------|-----------|-------------|----------|----------|
| A1 | Bootstrap failure before root transition (mount/verity/table errors) | console error / errno | contained in Stage 0 | emergency shell `/bin/sh` — now specified for execve failure and verity EIO; **generic Stage 0 error path (mount failure, missing device, malformed cmdline) still unspecified** | HIGH |
| A2 | Invalid rootfs (verity EIO at mount/read) | dm-verity EIO | — | doc claims "fallback to Stage 0 emergency recovery shell" — **but see A7/W4: verity verifies lazily at read-time; post-switch_root there is no Stage 0 to fall back to** | HIGH |
| A3 | Failed `execve()` | errno | contained | specified fallback — **technically wrong as written**: `switch_root` unlinks initramfs contents *before* exec; after a failed exec the initramfs environment no longer exists, so a "Stage 0 emergency recovery shell" cannot be entered. The shell must come from the new root (which just failed its init binary) or the design must not use util-linux `switch_root` semantics. `[UPSTREAM + DOCUMENT]` | HIGH |
| A4 | Stage 1 startup failure (sysd starts, services fail) | unspecified readiness criteria | — | 60s watchdog/timeout → counter already decremented → next gen. Works **only if** a reboot trigger exists independent of sysd health (see W3) | MEDIUM |
| A5 | Stage 1 PID 1 crash (sysd exits/signals) | kernel panic (PID 1 death) | **none possible** — nothing can restart PID 1 | hardware resets if watchdog still armed/petted; post-readiness coverage undefined | HIGH — accepted-by-design but never stated as an accepted risk |
| A6 | Child processes fail to terminate / zombies | — | — | **unspecified**: sysd-as-PID1 must reap *all* descendants (orphans reparent to PID 1). No reaping contract, no descendant-wait semantics. If sysd is the "Python System Services" daemon referenced elsewhere, Python-level `SIGCHLD` handling reintroduces the exact failure mode Option C was created to avoid — **sysd's implementation language is still nowhere specified** | HIGH |
| A7 | `switch_root` partial-failure window | — | — | `switch_root` is not atomic: move-mount → chroot → unlink initramfs → exec. Power loss or failure mid-sequence leaves a half-transitioned system with no defined recovery state | MEDIUM |
| A8 | Signal-handling problems | — | — | PID 1 only receives signals with installed handlers; `SIGINT`/`SIGQUIT`-style semantics, `SIGCHLD` storms, and ctrl-alt-del path all unspecified | MEDIUM |
| A9 | Watchdog init delay | — | — | Watchdog armed by sysd *after* switch_root; entire Stage 0 window (driver init, dm table load, hash-tree read, EROFS mount, OverlayFS mount, AOS-STATE mount) runs **uncovered**. A hang in Stage 0 = hung machine until manual power-cycle — and the boot counter was already decremented, so even a manual reset just advances the generation counter | HIGH |
| A10 | `sd_notify` readiness | — | — | `sd_notify` requires `$NOTIFY_SOCKET`; nothing specifies who sets it (systemd normally does). If unset, readiness can never be signaled → guaranteed "failed boot" path every time | MEDIUM |

**Workstream A verdict**: Option A is a legitimate, upstream-grounded model **only if** `agenticos-sysd` is a small verified native binary. The repository never says what sysd is written in, never specifies descendant reaping or the PID-1 crash acceptance, and contains a **live internal contradiction**: `PHASE2_INDEPENDENT_AUDIT_RECONCILIATION.md` D-2 still records the accepted contract as "`boot.py` via `fork()`+`waitpid()`, remaining **permanent PID 1 supervisor**" — the exact opposite of Option A execve — and `PHASE2_REVISION2_READINESS_REPORT.md` still lists "PID 1 stub wrapper permanence" as RESOLVED. Rev4 changed the spec but not the reports that certify it.

---

## 3. Workstream B — Boot Rollback Failure Analysis

Protocol under test: systemd-boot sees `agenticos-gen-N+3.efi`, renames to `+2`, executes; sysd arms 60s watchdog; success → bless removes `+N`; failure → next boot skips `+0` entries, falls to `gen-N-1`.

| # | Scenario | Analysis | Severity |
|---|----------|----------|----------|
| B1 | Repeated failed boots | Works as designed **if** ordering is defined. "systemd-boot skips `+0`, boots gen-N-1" assumes filename sort order maps to generation recency — **never specified** (gen-10 vs gen-9 lexical ordering, multiple product lines, mixed entries). Counter desync: each gen has its own counter; a flaky gen-N can burn its 3 tries *while* gen-N-1 sits untouched — fine — but interleaved manual boots reset nothing. | MEDIUM |
| B2 | Power loss during boot-counter update | systemd-boot decrements by **renaming the entry file on FAT32 ESP**. Power loss mid-rename → torn directory entry → possible zero or two entries. FAT has no journal; no fsck contract for ESP in Stage 0; no spec for duplicate `+N`/`+M` entries for same generation. Detected? Unspecified. Recoverable? Only by manual ESP repair or firmware fallback. | HIGH |
| B3 | Power loss during UKI replacement | Generation activation = writing a new ~100–300MB UKI to ESP + renaming entries. **No atomic update protocol** (write-temp+rename+fsync, or A/B ESP slots) is specified anywhere. A torn UKI fails Authenticode → firmware skips entry → counter untouched → silent fall to older gen (acceptable) **or** to firmware default (undefined). | HIGH |
| B4 | Power loss during EROFS replacement | Where do `rootfs-gen-N.erofs` images live? **Still unspecified.** If on AOS-STATE (ext4/btrfs — fs type also still unspecified): journal replay needed at mount; Stage 0 has no fsck tool listed; partial image → verity EIO at read → runtime errors, not clean rollback. | HIGH |
| B5 | UKI ↔ rootfs generation mismatch | Each gen-UKI's signed `.cmdline` embeds *its* verity root hash. If ESP holds gen-N UKI but disk holds gen-M erofs → verity mismatch → EIO → counter decrements → tries gen-N-1 UKI which expects gen-N-1 erofs — **if the disk only carries one erofs image, every generation fails identically and the machine burns all counters to zero with no bootable path.** The pairing/inventory contract between ESP UKIs and disk images is completely unspecified. This is the classic A/B-slot problem and it is unaddressed. | **CRITICAL** |
| B6 | Failed success marking | If bless-boot rename fails (ESP read-only/full), entry stays `+N`; next boot decrements again → after 3 boots a *good* system is marked bad and rolled back. No verification that marking succeeded; no "mark-good retry" path. | MEDIUM |
| B7 | Missing previous generation | `gen-N-1.efi` absent → systemd-boot has no entry → firmware default or hang. No tertiary fallback, no recovery-media path. | HIGH |
| B8 | Corrupted boot entries | Malformed `.efi`/entry → firmware-level failure before any AgenticOS code runs → no counter decrement → **infinite boot loop on the same entry** (counter only decrements when systemd-boot successfully selects+renames; a PE that fails Authenticode may never reach the decrement). Firmware `BootNext`/timeout behavior unspecified. | HIGH |
| B9 | Read-only/unavailable EFI variables | NVRAM fallback claimed as file-based counter — but the Rev4 mechanism **is** filename-on-ESP; the "NVRAM write failure" section is now vestigial/confused (the +N scheme doesn't use a custom EFI var at all; systemd-bless-boot's own state may still use EFI vars depending on version — unspecified). ESP read-only → counter cannot decrement → infinite retries of bad gen. | MEDIUM |
| B10 | Direct UKI boot without systemd-boot | **Rollback fully absent** — no counter, no generation selection, no fallback. Multi-mode distribution (direct UEFI/USB/iPXE/QEMU) still advertised in DOCS/G and implied generally; Rev4 does not scope the rollback guarantee to systemd-boot mode. | HIGH |
| B11 | Multiple storage devices with stale generations | Only ESP entries considered. If a second disk carries an older ESP or the firmware boot order changes, stale gen-UKIs resurrect. No device-priority or uniqueness contract. | MEDIUM |
| B12 | Counter desynchronization between rename and execution | systemd-boot decrements *before* executing (rename `+3`→`+2` then boot `+2` file). If firmware resets after rename but before kernel start (power blip in the gap), the try is consumed without any boot attempt — after 3 blips a good gen is exhausted. Standard for the mechanism; should be acknowledged. | LOW |

**Neither-generation-bootable state**: reachable via B5 (pairing mismatch), B7+B8 combined, or ESP corruption. No documented terminal recovery path (recovery media, installer, serial shell over firmware) exists in the canonical spec.

---

## 4. Workstream C — Watchdog Failure Analysis

| # | Scenario | Analysis | Severity |
|---|----------|----------|----------|
| C1 | Watchdog unavailable | `/dev/watchdog` requires hardware WDT + kernel driver. Absent on: many Chromebooks/ARM devices, standard QEMU (needs `-watchdog` model), VMs generally. **No degraded-mode spec**: if no WDT, only Path 5a remains — and 5a is executed *by sysd*, the component most likely to be hung. | **CRITICAL** for the claimed guarantee |
| C2 | Driver loads late | `nowdt`/platform drivers are usually built-in; if modular, Stage 1 must load before arming — window where hang = no coverage. Ordering unspecified. | MEDIUM |
| C3 | Hardware timeout ≠ configured 60s | WDT timeout is fixed at hardware/driver level (`timeout=` param, often 60s default but hardware-dependent, some can't be changed). Doc treats 60s as contractual; actual granularity/rounding unspecified. | LOW-MEDIUM |
| C4 | Stage 0 hangs before Stage 1 | **No coverage** — watchdog armed only by sysd post-switch_root (A9). dm-verity hash-tree read of a large image, slow USB, or EROFS decompress stall can hang Stage 0 indefinitely → manual intervention, and counter already burned. | HIGH |
| C5 | Stage 1 hangs before arming | Same hole, smaller window: sysd must arm WDT *first*, before any service init. Ordering contract absent. | HIGH |
| C6 | Watchdog accidentally disarmed | Doc says "disarmed / petted by watchdog daemon" — contradictory lifecycle: if disarmed at readiness, post-boot sysd hang = no coverage forever; if petted by a daemon, daemon death → spurious reset of a healthy system (or silent disarm if daemon exits cleanly). Which is it? Unspecified. Also `/dev/watchdog` close semantics: closing the fd *starts* the timeout on most drivers — the "disarm" operation itself is a footgun needing `nowayout`/magic-close handling. | HIGH |
| C7 | Watchdog daemon dies | If a separate daemon pets: its death → reset (fail-safe, good) or hang (if it disarms first — bad). Unspecified. | MEDIUM |
| C8 | PID 1 crashes | If sysd dies: panic → if WDT still armed/petted-by-kernel? No — petting requires a live process; dead sysd = no pets = WDT fires = reset = counter decremented (already done at boot) → next gen. **Actually works** — provided WDT coverage extends past readiness. | MEDIUM (works conditionally) |
| C9 | WDT reset before failure recorded | Counter decrement happens at *boot selection* (systemd-boot rename), not at failure — so ordering is safe here: the try is consumed regardless of when the reset occurs. Good design property worth stating. | INFORMATIONAL (positive) |

**Workstream C verdict**: the watchdog provides the claimed guarantee **only on hardware that has one, only after sysd arms it, and only if the petting lifecycle is defined**. Three coverage holes (Stage 0, pre-arm Stage 1, post-disarm runtime) and one lifecycle ambiguity remain. A software-independent fallback (kernel `reboot=` timeout is not applicable pre-root; firmware/bootloader timeout or always-armed-then-managed WDT) is not specified.

---

## 5. Workstream D — Secure Boot & dm-verity Adversarial Analysis

| # | Attack | Prevented? | Residual |
|---|--------|-------------|----------|
| D1 | Modified UKI | Yes (Authenticode vs PK/KEK/db) | Key enrollment/recovery/revocation still open operator questions; no dbx/anti-rollback spec |
| D2 | Modified command line | Yes on direct path (`.cmdline` inside signed PE) | Chainload/iPXE modes: still not scoped in canonical spec (reconciliation *claims* "marked untrusted recovery" — absent from `BOOT_ARCHITECTURE.md`) |
| D3 | Root hash substitution | Yes — inside signed `.cmdline` | Correctly resolved this revision cycle |
| D4 | Rootfs generation substitution | Blocked by verity **only if** the correct UKI is booted — see D8 | — |
| D5 | Verity metadata (hash tree) substitution | Tree lives on `AOS-HASH` device, unauthenticated — **acceptable by design** (root hash authenticates tree; tree authenticates blocks), but doc never states this reasoning or the tree's storage/update coupling (new image ⇒ new tree ⇒ must land with it) | MEDIUM |
| D6 | Recovery image substitution | Emergency shell `/bin/sh` + tools live **inside the signed UKI initramfs** → inherits UKI signature. Good — but shell tool inventory (can it read AOS-STATE? run veritysetup? write ESP?) unspecified | MEDIUM |
| D7 | Stale/revoked signing keys, compromised signer | `agenticos-signer` isolation specified (workers/coordinator "zero write access") — progress. But: UEFI-signing-key vs artifact-signing-key relationship unstated; signer mechanism (HSM/host/network-reachable?) unstated; rotation/revocation/update path for db keys unstated; "independently re-runs verification checks" undefined — **provenance validation ≠ output correctness**; no rebuild-and-compare requirement for untrusted worker outputs | HIGH |
| D8 | **Boot-decision substitution (the gap everyone misses)** | **NO.** The trust chain authenticates *components* (UKI, cmdline, rootfs blocks) but **not the selection**: which `agenticos-gen-N+M.efi` boots is decided by unsigned filename/entry metadata on an unencrypted FAT32 ESP. An attacker (or stale state) with ESP write access can: roll back to an older still-valid signed UKI (no anti-rollback version counter), resurrect a `+N` entry, reorder entries, or point firmware at a different device carrying old generations. Secure Boot verifies *that* an image is genuine, not *that it's the intended generation*. | **CRITICAL** |
| D9 | Unauthenticated update metadata | How new gen-UKIs/erofs images reach ESP/disk, who verifies signatures *at install time*, and what happens on interrupted update — entirely unspecified | HIGH |
| D10 | Malicious build artifacts reaching signer | Workers untrusted → backend objects → link → signer "verifies provenance" → signs. Without output-correctness verification (deterministic rebuild compare or attested-trusted-worker policy), a compromised worker produces a correctly-provenanced malicious UKI that Stage 0 will trust (verity is self-consistent). | HIGH |

**Workstream D verdict**: component-level trust is now well-specified; **boot-decision-level trust is absent**. The system authenticates what it boots but not *which* bootable thing it selects — the ESP is the soft underbelly.

---

## 6. Workstream E — Recovery Independence

| Stage 1 dependency lost | Stage 0 recovery? | Basis |
|---|---|---|
| Missing EROFS image | Emergency shell only — **no path to alternate generation specified at shell level** (shell tools can't select ESP entries; that's firmware/bootloader domain). Recovery requires reboot + counter manipulation = manual. | HIGH |
| Invalid dm-verity mapping | Table-load failure → console error → unspecified generic path; runtime EIO → "emergency shell" claim invalid post-switch_root (Stage 0 gone) | HIGH |
| Corrupted OverlayFS/AOS-STATE | tmpfs fallback claimed in reports, **absent from spec**; and even if present: empty upper ⇒ no generations/package-DB ⇒ shell-only recovery | HIGH |
| Unavailable persistent storage | undefined degraded mode; if AOS-STATE and AOS-ROOT share a controller/driver that's missing → total loss | HIGH |
| Invalid boot metadata (entries/cmdline) | malformed `.cmdline` → stub parse failure → unspecified; malformed verity hash string → table ioctl fail → unspecified | MEDIUM |
| Missing network | OK — core offline | PASS |
| Invalid recovery image | N/A — recovery shell is inside signed UKI (good); but its *capabilities* undefined | MEDIUM |
| Failed previous generation | counter falls through `+0` entries; if all gens bad → no path (B7/B8) | HIGH |
| Failed signing trust update (db update bricked firmware trust) | firmware recovers or doesn't — **outside AgenticOS scope, unaddressed**; key-recovery procedure is an open operator question | HIGH (governance) |

**Hidden dependencies found**: (1) `systemd-bless-boot` is a *systemd* component — on a non-systemd OS it must be ported/reimplemented; its EFI-var state behavior is version-dependent and unspecified. (2) `sd_notify` needs `$NOTIFY_SOCKET` set by someone. (3) `veritysetup`/libdevmapper or raw ioctls must exist in initramfs — "dm-verity verification tools" were listed in Rev3 but the Rev4 initramfs contents are not enumerated. (4) ESP filesystem driver (FAT) + rename/write capability in Stage 0 for any counter repair. (5) The emergency shell's tool inventory is undefined — recovery independence is claimed, not bounded.

---

## 7. Failure-State Matrix (Workstream F — consolidated)

| Trigger | Detection | Component | Immediate response | Recovery path | State affected | Manual? | Bootable after? |
|---|---|---|---|---|---|---|---|
| Corrupt EROFS block | verity EIO on read | dm-verity | I/O error to reader | runtime: service failure → WDT path; boot-time: unspecified | none (ro) | maybe | yes (other gen) |
| Tampered UKI | firmware Authenticode | UEFI | refuse to boot | firmware next entry | none | no | yes |
| ESP entry torn by power loss | firmware/boot fail | systemd-boot | skip/fail | manual ESP fsck | ESP dir | **yes** | maybe |
| UKI↔erofs gen mismatch | verity root-hash fail | stub | EIO→(claimed)shell | counter→next gen; pairing may fail all gens | counters | maybe | **maybe not** |
| Stage 0 hang (slow fs/hash) | none | stub | none — no WDT armed | manual power-cycle | try consumed | **yes** | yes (next gen) |
| sysd hang pre-arm | none until armed | sysd | WDT if armed in time | reset→next gen | try consumed | no* | yes |
| sysd hang post-ready | none (if disarmed) | — | **nothing** | manual | — | **yes** | n/a |
| sysd PID1 crash | panic | kernel | panic | WDT if covered | — | no* | yes (next gen) |
| execve failure | errno | switch_root | console FATAL | "Stage 0 shell" — **technically invalid post-switch_root** | initramfs gone | yes | degraded |
| AOS-STATE corrupt/missing | mount fail | stub | unspecified | tmpfs claim not in spec | upper state | yes | shell-only |
| All gens exhausted (+0) | boot skip | systemd-boot | no entry | **undefined** | ESP | **yes** | **no path spec'd** |
| Power loss @ UKI write | torn PE | firmware | Authenticode fail | older entry | ESP | maybe | yes |
| Power loss @ entry rename | torn dir | firmware | entry missing | manual | ESP | **yes** | maybe |
| NVRAM/ESP counter desync | — | — | — | file-fallback claim vestigial | counters | yes | maybe |
| Malicious worker artifact | none at build | signer | signs anyway (provenance≠correctness) | none | artifact trust | no | **trusted-malicious** |
| ESP rollback attack (old valid UKI) | none | — | boots old gen | none | boot selection | no | yes (insecurely) |

*conditional on WDT presence/coverage.

---

## 8. Contradictions Between Architecture Documents (confirmed at `eedfdf3`)

1. **PID 1 model**: `BOOT_ARCHITECTURE.md` Rev4 = Option A execve→sysd permanent PID 1. `PHASE2_INDEPENDENT_AUDIT_RECONCILIATION.md` D-2 = fork+waitpid **permanent supervisor**. `PHASE2_REVISION2_READINESS_REPORT.md` row 6 = "PID 1 stub wrapper permanence … RESOLVED". Three documents, two incompatible architectures, all marked resolved. **Unresolved since Rev3.**
2. **sysd language**: nowhere specified; elsewhere "Python System Services (agenticos-sysd)" implies Python — which would make permanent-PID-1 Python crash = kernel panic forever.
3. **Changelog "Affected Files" fiction**: Rev4 changelog lists `AGENTICOS_ARCHITECTURE_SPEC.md`, `DEVELOPMENT_ROADMAP.md`, `SECURITY_ARCHITECTURE.md`, `ENGINEERING_INFRASTRUCTURE_CONTRACTS.md` as affected — the diff touched **none** of them.
4. **Readiness report claims**: "fully reconciled and internally consistent across `docs/` and `DOCS/G/`" — `DOCS/` is untracked, still contains pivot_root/boot.py/"zero-downtime rollback" text on disk, and was not modified.
5. **tmpfs upper fallback**: asserted in three reports; absent from `BOOT_ARCHITECTURE.md` (only the AOS-STATE device label was added).
6. **"NVRAM write failure fallback"**: vestigial section — the +N filename scheme doesn't use a custom EFI variable; the described fallback solves a problem the new mechanism doesn't have while ignoring the real one (read-only ESP).
7. **Verity EIO → "Stage 0 emergency shell"**: invalid after switch_root (Stage 0 unlinked); and verity fails lazily at read-time during Stage 1 runtime, not at a boot checkpoint.
8. **Evidence labels**: design claims still marked `UPSTREAM-SUPPORTED` (e.g., "100% self-contained Stage 0", "switch_root … UPSTREAM-SUPPORTED" is fine for the mechanism but the *AgenticOS handoff contract* is PROPOSED — the doc does hedge this one correctly, to its credit).

---

## 9. Unresolved Technical Questions

1. What language/runtime is `agenticos-sysd`, and what is its PID-1 crash contract?
2. Who sets `$NOTIFY_SOCKET`, and what are the exact readiness criteria?
3. Where do `gen-N.erofs` images + `AOS-HASH` trees live, and what is the ESP↔disk generation pairing/inventory contract?
4. What is the atomic update protocol for ESP entries and UKI files?
5. Does systemd-boot's `+N` filename counting apply to bare `.efi` UKI entries as documented, at which pinned systemd-boot version? (BLS Type #1/Type #2 semantics need verification.)
6. Who pets the watchdog post-readiness — sysd itself, a daemon, or kernel `nowayout`? What happens on petter death?
7. What is the emergency shell's tool inventory and can it repair ESP/AOS-STATE/verty state?
8. What independent reboot path exists when sysd hangs pre-arm or Stage 0 hangs (firmware timeout? bootloader timeout? always-armed WDT?)?
9. Is there anti-rollback for UKI generation selection (signed generation manifest? version counter in db?) or is ESP-write = game over?
10. What does `agenticos-signer` concretely run on (HSM/host/network service), and what does "independently re-runs verification" check — provenance only, or output correctness (rebuild-compare)?
11. How are updates transported and signature-verified at install time before touching ESP?
12. Which distribution modes get rollback (systemd-boot only?) and what do the others guarantee?

## 10. Recommended Corrections (priority order)

1. **Fix the PID-1 contradiction across the three reconciliation/readiness documents**; state sysd's language and crash contract; specify descendant reaping.
2. **Specify the ESP layout + generation pairing contract**: per-generation UKI naming, erofs/hash-tree locations, inventory file, atomic update (temp+rename+fsync or A/B ESP), and behavior on torn writes.
3. **Close the watchdog coverage holes**: arm WDT as early as Stage 0 permits (or specify firmware/bootloader timeout fallback); define petting lifecycle; specify degraded mode for WDT-absent targets.
4. **Add boot-selection integrity**: signed generation manifest or measured-boot binding; at minimum document that ESP-write attackers can roll back generations and define the accepted residual.
5. **Correct the switch_root failure semantics**: post-switch_root there is no Stage 0; execve-failure fallback must source its shell/tools from the new root or avoid util-linux unlink-before-exec ordering.
6. **Correct the verity EIO claim**: distinguish mount/table-load failure (Stage 0 recoverable) from runtime read EIO (Stage 1 incident → WDT path), and remove "fallback to Stage 0" post-transition.
7. **Specify `$NOTIFY_SOCKET`, readiness criteria, and systemd-bless-boot porting/reimplementation** for the non-systemd environment.
8. **Define terminal recovery**: all-generations-exhausted path (recovery media? installer? serial? factory reset?) — currently undefined.
9. **Downgrade readiness reports** to "CONTRACT STATED — UNVERIFIED"; remove false "internally consistent across docs/ and DOCS/G/" and "Affected Files" claims; actually apply changes to listed files or correct the lists.
10. **Specify update transport + install-time signature verification** before ESP/disk mutation.
11. **Reconcile `docs/feasibility/BOOT_AND_FILESYSTEM_FEASIBILITY_REPORT.md`** (still describes boot.py/Option C fork model) with Rev4.

## 11. Final Verdict

**FAIL — CRITICAL RECOVERY OR TRUST-BOUNDARY GAPS REMAIN**

Rev4 made genuine upstream corrections (switch_root, filename tries-left, dm table params, signer isolation) and closed my prior Critical verity-root finding. But the failure contracts are **not yet architecturally sufficient**: three documents still certify contradictory PID-1 architectures; the watchdog guarantee has a Stage-0 hole and no WDT-absent fallback; the ESP boot-selection layer is unauthenticated (rollback/tamper surface); the UKI↔rootfs generation pairing that determines whether *any* generation can boot is unspecified; and readiness reports assert consistency that does not exist in the tree. These are design/documentation defects, not evidence of infeasibility — but they are exactly the contracts this audit was asked to verify, and they are not yet sufficient.

**This audit does not grant operator approval and does not authorize implementation.**
