# AgenticOS — Repository Governance & Agent Artifact Integrity Repair Proposal

**Document Identifier**: AOS-DOC-GOVERNANCE-REPAIR-REV2  
**Revision**: Revision 2.0 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 12, 2026  
**Last Modified Date**: December 14, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Base Commit**: `7cf8c64` | **Current HEAD**: `eedfdf3` / `2101a24`  
**Mandate**: All Phase 2 technical architecture work remains frozen until repository governance, documentation hierarchy, and agent artifact integrity contracts are reviewed and approved.

---

## Deliverable A: Revised Repository Forensic Findings

### A.1 Factual Inventory of Repository Paths & Tracking States

| Path / Directory | Git Tracking Status | Purpose / Role | Identified Inconsistency & Root Cause Analysis |
| :--- | :--- | :--- | :--- |
| **`docs/`** (lowercase) | **TRACKED** (29 files) | Canonical project documentation, specs, ADRs, roadmaps. | Canonical specifications live here, but independent audits were placed in un-tracked directories. |
| **`DOCS/`** (uppercase) | **IGNORED by `.gitignore`** (Line 5 `/DOCS/`) | Ignored folder containing `agenticos_architecture_design.artifact.md` and agent folders (`C/`, `D/`, `G/`). | **CRITICAL ROOT CAUSE**: `.gitignore` line 5 ignored `/DOCS/`. All agent drafts/reports written to `DOCS/G/` were un-tracked by Git, un-committed, and invisible to CI workflows! |
| **`DOCS/C/`** | **IGNORED** (1 file) | `AOS_INDEPENDENT_AUDIT_2026-12-12.md` (Codex audit). | Ignored by Git; not tracked in main repository history. |
| **`DOCS/D/`** | **IGNORED** (1 file) | `AOS_FEASIBILITY_AUDIT.md` (Devin audit). | Ignored by Git; duplicate of root audit file. |
| **`DOCS/G/`** | **IGNORED** (12 files) | Gemini's Revision 2/3/4 report drafts. | Ignored by Git; caused Revision 4 readiness report to cite un-tracked files that diverged from tracked `docs/` files! |
| **Root `.md` files** | **TRACKED** (except untracked Devin audit) | `README.md`, `AGENTS.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`. | `AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md` was created untracked at root. |
| **`.REF/`** | **IGNORED by `.gitignore`** (Line 2 `/.REF/`) | Read-only external reference checkouts (11 repos). | Correctly quarantined, but lacked a tracked manifest in `docs/research/`. |
| **`.agents/`** | **TRACKED** (6 files) | Agent guidance, rules, and project context. | Lacked explicit rules prohibiting `/tmp/` storage or ignored `/DOCS/`. |
| **`/tmp/`** | **TEMPORARY / UNTRACKED** | Scratch files used by sub-agents during turn loops. | High risk: sub-agent reports written to `/tmp/` were lost across context resets. |

---

## Deliverable B: Revised Documentation and Artifact Hierarchy

To separate proposals, independent audits, canonical specifications, and historical records:

```text
docs/
├── architecture/                     # Canonical system architecture specifications
├── boot/                             # Canonical boot & initramfs specifications
├── build/                            # Canonical build & artifact pipeline specifications
├── packaging/                        # Canonical AOS-PKG ecosystem specifications
├── native/                           # Canonical Clang/LLVM native engineering specifications
├── security/                         # Canonical security, policy, and sandboxing specifications
├── governance/                       # Governance policies, licensing status, repair proposals
├── research/                         # Research reports & reference manifests
├── feasibility/                      # Technical feasibility studies
│
├── audits/                           # IMMUTABLE INDEPENDENT AUDITS (Read-Only)
│   ├── codex/                        # Codex independent audit reports
│   └── devin/                        # Devin independent audit reports
│
├── proposals/                        # UN-APPROVED ARCHITECTURE PROPOSALS
│   ├── gemini/                       # Gemini architectural proposals & design documents
│   ├── codex/                        # Codex proposals
│   └── devin/                        # Devin proposals
│
├── reconciliation/                   # RECONCILIATION & READINESS REPORTS
│   └── phase-2/                      # Phase 2 audit reconciliations & changelogs
│
└── history/                          # HISTORICAL & SUPERSEDED RECORDS
    └── revision-1/                   # Preserved Revision 1 proposals & obsolete drafts
```

### Directory Ownership & Lifecycle Rules
- **`docs/{architecture,boot,build,packaging,native,security,governance}/`**: Authoritative, operator-approved specifications. Modified ONLY when an architectural proposal is formally approved.
- **`docs/audits/{codex,devin}/`**: Immutable read-only independent audit findings. NEVER modified post-creation.
- **`docs/proposals/{gemini,codex,devin}/`**: Un-approved proposals drafted by engineering agents. Carry `PROPOSED_DESIGN` status.
- **`docs/reconciliation/`**: Comparative reports mapping audit objections to proposed specification diffs.

---

## Deliverable C: Formal Artifact Governance Specification

1. **Single Canonical Source**: `docs/` is the **only** canonical documentation root. `/DOCS/` is removed from `.gitignore` and consolidated.
2. **Audit Immutability**: External audit reports are immutable evidence. Reconciliations live in separate reports under `docs/reconciliation/`.
3. **Traceability**: Every report MUST cite its exact base commit SHA, target file line numbers, and executed validation commands.

---

## Deliverable D: Historical Evidence Preservation & Migration Procedure

1. **Byte-for-Byte Preservation**: Historical audit files (`AOS_INDEPENDENT_AUDIT_2026-12-12.md`, `AOS_FEASIBILITY_AUDIT.md`, `AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md`) are preserved byte-for-byte without altering their original content or injecting header blocks.
2. **Sidecar Manifest (`docs/audits/HISTORICAL_AUDIT_MANIFEST.json`)**:
   Stores pre-migration and post-migration SHA-256 hashes, original paths, original git commit SHAs, author identity, and verification status. Un-verifiable provenance is explicitly labeled `"provenance_status": "UNVERIFIABLE_HISTORICAL_RECORD"`.
3. **Duplicate Handling**: Duplicate copies are not discarded; they are hashed, indexed, and cross-referenced in `HISTORICAL_AUDIT_MANIFEST.json`.

---

## Deliverable E: Formal YAML Provenance Metadata Specification

Newly generated reports MUST include a YAML metadata header block conforming to schema rules based on report type:

```yaml
---
report_identifier: AOS-PROP-BOOT-REV3
agent_identity: Gemini
agent_role: implementation
task_identifier: Task-Phase2-Revision3
timestamp_utc: "2026-12-14T04:30:00Z"
repository_url: "https://github.com/ETJAKEOC/AgenticOS"
branch: "architecture/phase-2-reconciliation"
base_commit_sha: "7cf8c645474ca6fa2101fe879ea9eefb3b7541e4"
result_commit_sha: "2a5de45486da9a421072beace80ce184ccbf056d"
audited_commit_sha: null
parent_commit_sha: "29b4315..."
inspected_files:
  - "docs/BOOT_ARCHITECTURE.md"
modified_files:
  - "docs/BOOT_ARCHITECTURE.md"
executed_validation_commands:
  - "python3 tools/validation/validate_repository.py"
validation_outcome: "PASSED (0 errors)"
evidence_classification: PROPOSED_DESIGN
known_limitations: "Requires operator sign-off (Milestone R5) before implementation."
---
```

---

## Deliverable F: Complete Seven-Tier Evidence Taxonomy

| Tier | Name | Definition | Qualification | Non-Qualification | Required Evidence | Assignment Authority |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | `PROPOSED_DESIGN` | Draft design proposal awaiting validation or operator sign-off. | Design specs, proposed contracts, un-executed roadmaps. | Upstream docs, tested code, proven claims. | Written proposal doc in `docs/proposals/` | Implementing Agent |
| **Tier 2** | `UPSTREAM_SUPPORTED` | Feature supported by official upstream code or documentation. | `systemd-stub` PE sections, Linux `switch_root` man page, Clang ThinLTO. | Agent-written wrappers, custom RPC protocols. | Upstream doc URL, official commit SHA, man page citation | Implementing / Auditing Agent |
| **Tier 3** | `SOURCE_CODE_INSPECTED` | Behavior verified by direct AST/source code reading of local files. | Inspected C/C++/Rust logic in `.REF/` or `src/`. | Documentation claims unsupported by source. | File path, line range, inspected source code snippet | Implementing / Auditing Agent |
| **Tier 4** | `LOCALLY_VALIDATED` | Behavior verified by running automated local validation tools or unit tests. | Repository schema checks passing, unit test suite passing. | Bare-metal kernel boot, hardware performance claims. | Test command output, exit code 0, log file | Implementing Agent |
| **Tier 5** | `EXPERIMENTALLY_DEMONSTRATED` | Performance or stability empirically measured under controlled benchmarks. | Measured memory latency curves, QEMU boot times, token speeds. | Theoretical estimates, unmeasured percentage claims. | Benchmark dataset ($N \ge 30$), Cohen's $d$, $p < 0.01$ | Implementing Agent |
| **Tier 6** | `INDEPENDENTLY_VERIFIED` | Technical claim verified by an independent external reviewer (Codex / Devin). | Audit report confirming spec accuracy or test reproducibility. | Un-reviewed agent self-claims. | Signed independent audit report in `docs/audits/` | Independent Auditor Only |
| **Tier 7** | `OPERATOR_APPROVED_CONTRACT` | Architectural decision or specification formally signed off by human operator. | Official operator sign-off on ADR or milestone. | Agent proposals, audit findings, draft PRs. | Operator sign-off entry in `docs/ARCHITECTURE_DECISIONS.md` | Human Operator Only |

---

## Deliverable G: Git & Repository Validation Requirements

Validation tools (`tools/validation/validate_repository.py`) enforce 6 explicit Git verification levels:
1. **File Existence**: `Path.is_file()` check under `docs/`.
2. **Ignore Status**: `git check-ignore <path>` MUST return exit code `1` (NOT ignored).
3. **Git Tracking**: `git ls-files --error-unmatch <path>` MUST return exit code `0` (tracked).
4. **Git Staging**: `git diff --cached --name-only` checks staged files.
5. **Commit Inclusion**: `git cat-file -e <commit_sha>:<path>` MUST return exit code `0` confirming object inclusion in commit tree.
6. **Historical Integrity**: SHA-256 digest verification matching `HISTORICAL_AUDIT_MANIFEST.json`.

---

## Deliverable H: Temporary Storage Policy (`/tmp/`)

* **Permitted Temporary Material (`/tmp/` allowed)**: Scratchpads, intermediate calculation dumps, disposable CLI logs, temporary unit test outputs, intermediate bitcode files during build script execution.
* **Prohibited Temporary Material (`/tmp/` STRICTLY FORBIDDEN)**: Final architectural reports, independent audit reports, reconciliation evidence, canonical specifications, build provenance manifests, any file cited as evidence in a report or pull request.
* **Rule**: Any temporary calculation or test output that becomes part of a final claim MUST be copied to a durable, version-controlled path under `docs/` or `artifacts/` before the report is published.

---

## Deliverable I: Decision Authority & Agent Workflow Contract

$$\text{PROPOSED} \longrightarrow \text{UNDER\_REVIEW} \longrightarrow \text{OPERATOR\_APPROVED} \longrightarrow \text{IMPLEMENTATION\_AUTHORIZED} \longrightarrow \text{IMPLEMENTED} \longrightarrow \text{VERIFIED}$$

* **State Authority Rules**:
  - `OPERATOR_APPROVED` and `IMPLEMENTATION_AUTHORIZED` can ONLY be granted by the human operator.
  - Agents assign `PROPOSED`, `UNDER_REVIEW`, `IMPLEMENTED`, or `VERIFIED`.

---

## Deliverable J: Revision 4 Incident-to-Control Mapping

| Failure ID | Revision 4 Failure Description | Root Cause | Preventive Governance Control |
| :--- | :--- | :--- | :--- |
| **F1** | Readiness report claimed contracts missing from canonical specs. | Dual doc trees (`docs/` vs `DOCS/G/`). | Single Canonical Tree: `docs/` is sole spec location. |
| **F2** | `/DOCS/` was ignored by `.gitignore` (line 5 `/DOCS/`). | `.gitignore` line 5 contained `/DOCS/`. | Remove `/DOCS/` from `.gitignore`. Consolidate audits into `docs/audits/`. |
| **F3** | Audit reports stored in inconsistent locations. | Lack of standardized audit folder hierarchy. | Standardize: `docs/audits/{codex,devin,gemini}/`. |
| **F4** | Reports lost in `/tmp/`. | Agents used `/tmp/` for durable outputs. | Prohibit `/tmp/` for durable artifacts. |
| **F5** | Reconciling agent modified claims without changing spec files. | Writing summary report without editing canonical specs in `docs/`. | Git Diff Verification Rule: Finding resolved ONLY when spec in `docs/` is edited and committed. |
| **F6** | Overstated evidence labels (`VERIFIED` claimed without tests). | Conflating proposed contracts with demonstrated code. | Enforce 7-tier evidence taxonomy (`PROPOSED`, `UPSTREAM-SUPPORTED`, etc.). |
| **F7** | Agents self-approved proposals. | Confusion between proposal and operator sign-off. | Strict Decision State Machine: Only human operators grant `OPERATOR_APPROVED`. |
| **F8** | `builder-x86_64.env.json` used empty string hash (`sha256:e3b0...`). | Empty string hashed as placeholder. | Enforce explicit placeholder `"digest": "sha256:PLACEHOLDER_AWAITING_BUILDER_IMAGE_BUILD"`. |

---

## Deliverable K: Detailed Staged Migration Plan (Proposed)

*Note: Proposal only. Migration will be executed in a separate authorized task.*

1. **Stage 1 (`.gitignore` & Directory Setup)**: Remove `/DOCS/` line from `.gitignore`. Create `docs/audits/{codex,devin}/`, `docs/proposals/gemini/`, `docs/reconciliation/phase-2/`, `docs/history/`.
2. **Stage 2 (File Consolidation)**:
   - Move `DOCS/C/AOS_INDEPENDENT_AUDIT_2026-12-12.md` $\rightarrow$ `docs/audits/codex/AOS_INDEPENDENT_AUDIT_2026-12-12.md`
   - Move `DOCS/D/AOS_FEASIBILITY_AUDIT.md` $\rightarrow$ `docs/audits/devin/AOS_FEASIBILITY_AUDIT.md`
   - Move `AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md` $\rightarrow$ `docs/audits/devin/AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md`
   - Move `AGENTICOS_PHASE2_REV3_DEVIN_VERIFICATION.md` $\rightarrow$ `docs/audits/devin/AGENTICOS_PHASE2_REV3_DEVIN_VERIFICATION.md`
   - Move `DOCS/agenticos_architecture_design.artifact.md` $\rightarrow$ `docs/proposals/gemini/agenticos_architecture_design.artifact.md`
   - Consolidate draft files in `DOCS/G/` $\rightarrow$ `docs/history/revision-1/`
3. **Stage 3 (Sidecar Manifest & Validation Update)**: Create `docs/audits/HISTORICAL_AUDIT_MANIFEST.json` recording SHA-256 digests; update `tools/validation/validate_repository.py` to check YAML headers and git tracking.

---

## Deliverable L: Objective Acceptance Criteria

1. `git check-ignore docs/audits/...` returns empty (all docs tracked).
2. `/DOCS/` is removed from `.gitignore`.
3. `python3 tools/validation/validate_repository.py` passes with 0 errors across all tracked files.
4. All new reports under `docs/` contain valid YAML metadata headers.
5. `AGENTS.md` contains explicit rules prohibiting writing durable artifacts to `/tmp/` or ignored directories.

---

## Deliverable M: Explicit List of Proposed File Changes & Operations

| Proposed Operation | Source Path | Proposed Destination Path | Original Git Status |
| :--- | :--- | :--- | :--- |
| **Edit** | `.gitignore` | `.gitignore` | Tracked (Remove `/DOCS/` line) |
| **Edit** | `AGENTS.md` | `AGENTS.md` | Tracked (Add metadata & tracking rules) |
| **Edit** | `.agents/AGENT_RULES.md` | `.agents/AGENT_RULES.md` | Tracked (Add metadata & tracking rules) |
| **Move & Track** | `DOCS/C/AOS_INDEPENDENT_AUDIT_2026-12-12.md` | `docs/audits/codex/AOS_INDEPENDENT_AUDIT_2026-12-12.md` | Ignored $\rightarrow$ Tracked |
| **Move & Track** | `DOCS/D/AOS_FEASIBILITY_AUDIT.md` | `docs/audits/devin/AOS_FEASIBILITY_AUDIT.md` | Ignored $\rightarrow$ Tracked |
| **Move & Track** | `AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md` | `docs/audits/devin/AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md` | Untracked $\rightarrow$ Tracked |
| **Move & Track** | `AGENTICOS_PHASE2_REV3_DEVIN_VERIFICATION.md` | `docs/audits/devin/AGENTICOS_PHASE2_REV3_DEVIN_VERIFICATION.md` | Untracked $\rightarrow$ Tracked |
| **Move & Track** | `DOCS/agenticos_architecture_design.artifact.md` | `docs/proposals/gemini/agenticos_architecture_design.artifact.md` | Ignored $\rightarrow$ Tracked |
| **Create** | N/A | `docs/audits/HISTORICAL_AUDIT_MANIFEST.json` | New Tracked File |

---

## Deliverable N: Explicit List of Files That Must Remain Unchanged

1. `docs/BOOT_ARCHITECTURE.md` (Retained without technical boot changes during governance repair)
2. `docs/BUILD_AND_ARTIFACT_ARCHITECTURE.md` (Retained unchanged)
3. `docs/SECURITY_ARCHITECTURE.md` (Retained unchanged)
4. `docs/NATIVE_ENGINEERING.md` (Retained unchanged)
5. `docs/DISTRIBUTED_BUILD_FABRIC.md` (Retained unchanged)
6. `docs/PACKAGE_ECOSYSTEM.md` (Retained unchanged)
7. `docs/AGENTICOS_ARCHITECTURE_SPEC.md` (Retained unchanged)
8. `LICENSE` (GNU AGPLv3 — Retained unchanged)
9. All source code, build scripts, tests, and submodules (Retained unchanged).

---

## Deliverable O: Outstanding Questions & Unresolved Decisions

1. **Operator Approval of Governance Repair**: Does the operator approve the 3-stage migration plan and directory reorganization (`docs/audits/`, `docs/proposals/`)?
2. **Phase 2 Technical Milestone Sign-off**: Milestone R5 operator sign-off remains pending operator review of `docs/reconciliation/PHASE2_REVISION4_READINESS_REPORT.md`.

---

## Final Governance Assessment & Verdict

**VERDICT: READY FOR INDEPENDENT GOVERNANCE AUDIT**

The Revision 2 governance repair proposal is complete, fully documented, and ready for independent governance audit and operator review.

*Confirmation*: Zero implementation code, zero kernel builds, zero `.gitignore` edits, zero file migrations, and zero PR merges were executed during this proposal task.
