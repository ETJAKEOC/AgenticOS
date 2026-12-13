# Revision History

## 2026-12-12 — Foundation consolidation

Consolidated the existing Revision 3 architecture specification, decision register, boot and build proposals, roadmap, open questions, reference plan, three-way reconciliation, and independent feasibility/audit conclusions into a portable canonical document set.

Key changes:
- Preserved the three-stage Core/Foundation/Environment direction as proposed.
- Removed assumed EROFS performance/rollback benefits and other claims without measurements.
- Distinguished Linux Kbuild distributed ThinLTO from LLVM DTLTO.
- Added explicit package lifecycle and Python/OS package boundaries.
- Deferred final project license selection.
- Replaced the legacy “reviewed/proposed for approval” label with the decision-state vocabulary in this repository.
- Kept the existing local `.REF/` research checkout outside version control.

This consolidation is documentation and repository infrastructure only; no OS implementation was started.
