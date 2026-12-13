# Agent Rules

1. **Authority:** Only the operator can approve architecture. `OPERATOR_APPROVED` records a decision; `IMPLEMENTATION_AUTHORIZED` grants a separate scoped implementation gate.
2. **Current scope:** Documentation, research, reference inventory, schemas, dependency-free validation, and foundational CI. No OS, kernel, UKI, EROFS root, AOS-PKG, coordinator, or optimizer implementation.
3. **Decision vocabulary:** Use only `PROPOSED`, `UNDER_REVIEW`, `OPERATOR_APPROVED`, `IMPLEMENTATION_AUTHORIZED`, `DEFERRED`, `REJECTED`, `SUPERSEDED`. Do not self-approve.
4. **Evidence:** Cite upstream primary sources for technical facts. Mark local observations with scope and date. Separate fact, inference, hypothesis, and measurement.
5. **References:** `.REF/` is ignored and read-only. Do not stage, commit, copy, or publish its contents. Do not add source submodules without a documented size, licensing, maintenance, and workflow case.
6. **Portability:** Use repository-relative links and paths. No dependency on workspace paths or other repositories.
7. **Git:** Preserve dirty work. Confirm the project Git root before staging, committing, or branching. Keep branches short-lived and changes reviewable.
8. **Validation:** Report executed commands and exact outcomes. Passing documentation CI does not verify architecture or runtime behavior.
9. **Conflicts:** Record source conflict, version/date, and resolution status in the research register; ask the operator when decision authority is needed.
