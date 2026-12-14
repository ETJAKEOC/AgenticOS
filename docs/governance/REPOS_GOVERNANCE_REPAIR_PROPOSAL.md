# AgenticOS — Repository Governance & Agent Artifact Integrity Repair Proposal

**Document Identifier**: AOS-DOC-GOVERNANCE-REPAIR-REV1  
**Revision**: Revision 1.0 — PROPOSED FOR OPERATOR_APPROVAL  
**Creation Date**: December 14, 2026  
**Last Modified Date**: December 14, 2026  
**Status**: PROPOSED (Awaiting Operator Review — Implementation Authorization NOT GRANTED)  
**Branch**: `architecture/phase-2-reconciliation`  
**Base Commit**: `7cf8c64` | **Current HEAD**: `eedfdf3`  
**Mandate**: Halting all Phase 2 technical remediation until repository governance, documentation hierarchy, and agent artifact integrity are repaired.

---

## Deliverable A: Repository Governance Audit (Factual Inventory)

### A.1 Directory & Path Inspection Table

| Path / Directory | Git Tracking Status | Purpose / Role | Identified Inconsistency / Risk |
| :--- | :--- | :--- | :--- |
| **`docs/`** (lowercase) | **TRACKED** (29 files) | Canonical project documentation, specs, ADRs, roadmaps. | Contains canonical specifications, but lacked independent audit reports. |
| **`DOCS/`** (uppercase) | **IGNORED by `.gitignore`** (Line 5 `/DOCS/`) | Un-tracked directory containing `agenticos_architecture_design.artifact.md` and agent folders (`C/`, `D/`, `G/`). | **CRITICAL RISK**: `.gitignore` ignores `/DOCS/`! All agent reports written to `DOCS/G/` were un-tracked by Git and invisible to CI workflows, creating a dual divergent doc tree! |
| **`DOCS/C/`** | **IGNORED** (1 file) | `AOS_INDEPENDENT_AUDIT_2026-12-12.md` (Codex audit). | Ignored by Git; not tracked in main repository history. |
| **`DOCS/D/`** | **IGNORED** (1 file) | `AOS_FEASIBILITY_AUDIT.md` (Devin audit). | Ignored by Git; duplicate of root audit file. |
| **`DOCS/G/`** | **IGNORED** (12 files) | Gemini's Revision 2/3/4 report drafts (`BOOT_...`, `THREE_WAY_...`, etc.). | Ignored by Git; caused Revision 4 readiness report to cite un-tracked specs that contradicted tracked `docs/` files! |
| **Root `.md` files** | **TRACKED** (except untracked Devin audit) | `README.md`, `AGENTS.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`. | `AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md` was created untracked at root. |
| **`.REF/`** | **IGNORED by `.gitignore`** (Line 2 `/.REF/`) | Read-only external reference checkouts (11 repos). | Correctly quarantined, but lacked a tracked manifest in `docs/research/`. |
| **`.agents/`** | **TRACKED** (6 files) | Agent guidance, rules, and project context. | Lacked explicit instructions prohibiting writing durable reports to `/tmp/` or ignored `/DOCS/`. |
| **`/tmp/`** | **TEMPORARY / UNTRACKED** | Scratch files used by sub-agents during turn loops. | High risk: sub-agent reports written to `/tmp/` were lost across context resets. |

---

## Deliverable B: Proposed Repository Documentation Structure

To eliminate dual documentation trees and establish a single canonical source of truth:

```text
AgenticOS/
├── README.md                       # Master project overview & product identity
├── LICENSE                         # GNU AGPLv3 (AGPL-3.0-or-later)
├── CONTRIBUTING.md                 # Contribution guidelines
├── SECURITY.md                     # Vulnerability reporting policy
├── CODE_OF_CONDUCT.md              # Community code of conduct
├── AGENTS.md                       # Root agent guidance entrypoint
├── .gitignore                      # Updated: REMOVE /DOCS/, keep .REF/ and build/out/
├── .gitattributes                  # Git attribute definitions
│
├── docs/                           # SINGLE CANONICAL DOCUMENTATION TREE
│   ├── README.md                   # Documentation index & ownership rules
│   ├── AGENTICOS_ARCHITECTURE_SPEC.md # Overall system architecture
│   ├── ARCHITECTURE_DECISIONS.md   # ADRs 0001-0015
│   ├── DEVELOPMENT_ROADMAP.md      # Dependency-driven milestone roadmap
│   ├── OPEN_QUESTIONS.md           # Register of open questions & policy decisions
│   ├── BOOT_ARCHITECTURE.md        # UKI, Initramfs, Core, EROFS RootFS spec
│   ├── BUILD_AND_ARTIFACT_ARCHITECTURE.md # CI/CD & SLSA provenance
│   ├── NATIVE_ENGINEERING.md       # Clang/LLVM, ThinLTO, DTLTO, PGO, BOLT
│   ├── DISTRIBUTED_BUILD_FABRIC.md # Build coordinator & worker fabric
│   ├── PACKAGE_ECOSYSTEM.md        # AOS-PKG taxonomy
│   ├── REFERENCE_LIBRARY_PLAN.md   # .REF/ reference catalog plan
│   ├── SECURITY_ARCHITECTURE.md    # WASI p2, Seccomp BPF, policy control plane
│   ├── REVISION_HISTORY.md         # Architectural revision history
│   │
│   ├── audits/                     # IMMUTABLE INDEPENDENT AUDITS
│   │   ├── codex/                  # Codex independent audit reports
│   │   ├── devin/                  # Devin independent audit reports
│   │   └── gemini/                 # Gemini initial architecture proposals
│   │
│   ├── reconciliation/             # RECONCILIATION & READINESS REPORTS
│   │   ├── PHASE2_INDEPENDENT_AUDIT_RECONCILIATION.md
│   │   ├── PHASE2_REVISION4_CHANGELOG.md
   │   └── PHASE2_REVISION4_READINESS_REPORT.md
│   │
│   ├── governance/                 # GOVERNANCE & LICENSE DOCUMENTS
│   │   ├── LICENSE_STATUS.md       # AGPLv3 selection details
│   │   └── REPOS_GOVERNANCE_REPAIR_PROPOSAL.md
│   │
│   ├── feasibility/                # FEASIBILITY STUDY REPORTS
│   │   └── BOOT_AND_FILESYSTEM_FEASIBILITY_REPORT.md
│   │
│   ├── research/                   # RESEARCH REPORTS & MANIFESTS
│   │   ├── NATIVE_AND_DISTRIBUTED_BUILD_RESEARCH_REPORT.md
│   │   └── reference-library-manifest.json
│   │
│   └── infrastructure/             # CONTRACTS & SCHEMAS
│       └── ENGINEERING_INFRASTRUCTURE_CONTRACTS.md
│
├── build/                          # Hermetic build environment specs & artifact schemas
│   ├── environments/builder-x86_64.env.json
│   ├── manifests/toolchain-baseline.json
│   └── schemas/artifact-manifest.schema.json
│
├── tools/validation/               # Dependency-free repository validation scripts
│   ├── validate_repository.py
│   └── validate_manifests.py
│
├── tests/infrastructure/           # Validation suite unit tests
│   └── test_validators.py
│
└── .agents/                        # AGENT RULES & WORKFLOW CONTRACTS
    ├── README.md
    ├── PROJECT_CONTEXT.md
    ├── AGENT_RULES.md
    └── workflows/
```

---

## Deliverable C: Agent Artifact Governance Specification

### C.1 Single Source of Truth Rule
- `docs/` is the **only** canonical documentation directory.
- `/DOCS/` (uppercase) is removed from `.gitignore`. All historical audit reports are consolidated into `docs/audits/{codex,devin,gemini}/`.

### C.2 Immutable Independent Audit Rule
- Independent audit reports (from Codex, Devin, or external reviewers) are **immutable historical evidence**.
- Agents MUST NEVER edit, rewrite, rephrase, or overwrite an independent audit report.
- When reconciling audit findings, agents MUST create a separate report under `docs/reconciliation/` citing exact commit SHAs and line ranges.

### C.3 Standardized Provenance Metadata Header
Every agent-generated report MUST include the following YAML metadata block at the top of the file:

```yaml
---
report_identifier: AOS-RPT-[NAME]-REV[N]
agent_identity: [Gemini | Codex | Devin | Copilot]
task_identifier: [Task ID / Mission Title]
timestamp_utc: "YYYY-MM-DDTHH:MM:SSZ"
repository_url: "https://github.com/ETJAKEOC/AgenticOS"
branch: "architecture/phase-2-reconciliation"
base_commit_sha: "7cf8c64..."
result_commit_sha: "..."
inspected_files:
  - "docs/BOOT_ARCHITECTURE.md"
modified_files:
  - "docs/BOOT_ARCHITECTURE.md"
executed_validation_commands:
  - "python3 tools/validation/validate_repository.py"
validation_outcome: "PASSED (0 errors)"
evidence_classification: [PROPOSED | UPSTREAM-SUPPORTED | INDEPENDENTLY-VERIFIED | EXPERIMENTALLY-DEMONSTRATED]
---
```

### C.4 Prohibit Temporary Directory Storage (`/tmp/`)
- `/tmp/` MUST NEVER be used for durable reports or audit evidence. All generated reports must be written directly to a tracked path under `docs/`.

---

## Deliverable D: Shared Agent Instructions (`AGENTS.md` & `.agents/AGENT_RULES.md`)

Update [`AGENTS.md`](../../AGENTS.md) and [`.agents/AGENT_RULES.md`](../../.agents/AGENT_RULES.md) with the following mandatory rules:

```markdown
## Mandatory Artifact & Git Rules for All Agents

1. **Canonical Path**: All documentation and reports MUST be written under `docs/`. Writing to `/DOCS/`, `/tmp/`, or root directory is STRICTLY FORBIDDEN.
2. **Metadata Header**: Every report MUST start with a standardized YAML provenance header block (`report_identifier`, `agent_identity`, `timestamp_utc`, `branch`, `base_commit_sha`, `evidence_classification`).
3. **Audit Immutability**: NEVER modify, rewrite, or overwrite an independent audit report in `docs/audits/`.
4. **Git Verification**: Before claiming a report is completed or reconciled, verify:
   - File exists under `docs/`.
   - File is tracked (`git ls-files <path>`).
   - `python3 tools/validation/validate_repository.py` passes with 0 errors.
5. **Decision Lifecycle**: Use explicit decision states: `PROPOSED → UNDER_REVIEW → OPERATOR_APPROVED → IMPLEMENTATION_AUTHORIZED`. Agents CANNOT self-approve.
```

---

## Deliverable E: Phase 2 Revision 4 Incident Mapping

| Failure ID | Revision 4 Failure Description | Root Cause | Preventive Governance Control |
| :--- | :--- | :--- | :--- |
| **F1** | Readiness report claimed contracts that were missing from canonical specs. | Dual documentation trees (`docs/` vs `DOCS/G/`). | Single Canonical Tree: `docs/` is the sole specification location. |
| **F2** | `/DOCS/` was ignored by `.gitignore`. | `.gitignore` line 5 contained `/DOCS/`. | Remove `/DOCS/` from `.gitignore`. Consolidate audits into `docs/audits/`. |
| **F3** | Audit reports stored in inconsistent locations. | Lack of standardized audit folder hierarchy. | Standardize: `docs/audits/{codex,devin,gemini}/`. |
| **F4** | Reports lost in `/tmp/`. | Agents used `/tmp/` for durable outputs. | Prohibit `/tmp/` for durable artifacts. |
| **F5** | Reconciling agent modified claims without changing spec files. | Writing summary report without editing canonical specs in `docs/`. | Git Diff Verification Rule: Finding resolved ONLY when spec in `docs/` is edited and committed. |
| **F6** | Overstated evidence labels (`VERIFIED` claimed without tests). | Conflating proposed contracts with demonstrated code. | Enforce 7-tier evidence taxonomy (`PROPOSED`, `UPSTREAM-SUPPORTED`, etc.). |
| **F7** | Agents self-approved proposals. | Confusion between proposal and operator sign-off. | Strict Decision State Machine: Only human operators grant `OPERATOR_APPROVED`. |

---

## Deliverable F: Migration & Repair Plan (Staged Proposal)

*Note: Proposal only. Migration will be executed in a separate authorized task.*

### Stage 1: `.gitignore` & Path Repair
1. Edit `.gitignore`: Remove `/DOCS/` line.
2. Create directories: `docs/audits/codex/`, `docs/audits/devin/`, `docs/audits/gemini/`.

### Stage 2: Audit File Consolidation
1. Move `DOCS/C/AOS_INDEPENDENT_AUDIT_2026-12-12.md` $\rightarrow$ `docs/audits/codex/AOS_INDEPENDENT_AUDIT_2026-12-12.md`.
2. Move `DOCS/D/AOS_FEASIBILITY_AUDIT.md` $\rightarrow$ `docs/audits/devin/AOS_FEASIBILITY_AUDIT.md`.
3. Move `AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md` $\rightarrow$ `docs/audits/devin/AGENTICOS_PHASE2_DEVIN_SYSTEMS_SECURITY_AUDIT.md`.
4. Move `AGENTICOS_PHASE2_REV3_DEVIN_VERIFICATION.md` $\rightarrow$ `docs/audits/devin/AGENTICOS_PHASE2_REV3_DEVIN_VERIFICATION.md`.
5. Move `DOCS/agenticos_architecture_design.artifact.md` $\rightarrow$ `docs/audits/gemini/agenticos_architecture_design.artifact.md`.
6. Consolidate draft files in `DOCS/G/` into `docs/audits/gemini/drafts/` for historical provenance.

### Stage 3: Validation Script Update
1. Update `tools/validation/validate_repository.py` to enforce `docs/audits/` tracking and check YAML metadata headers on all reports under `docs/`.

---

## Deliverable G: Acceptance Criteria

The governance repair is complete when:
1. `git check-ignore docs/audits/...` returns empty (all docs tracked).
2. `/DOCS/` is removed from `.gitignore`.
3. `python3 tools/validation/validate_repository.py` passes with 0 errors across all tracked files.
4. All reports in `docs/` contain valid YAML metadata headers.
5. `AGENTS.md` contains explicit rules prohibiting writing durable artifacts to `/tmp/` or ignored directories.

---

## Final Governance Assessment & Verdict

**VERDICT: READY FOR GOVERNANCE REPAIR APPROVAL**

The governance audit has identified the root cause of past documentation divergence (`/DOCS/` in `.gitignore`), established a single canonical documentation tree (`docs/`), specified provenance metadata contracts, and formulated a 3-stage migration plan. 

No technical Phase 2 architecture code or spec changes were executed. The proposal is ready for operator review and approval.
