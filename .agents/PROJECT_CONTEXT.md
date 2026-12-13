# AgenticOS Project Context

AgenticOS proposes a hardware-aware Linux operating environment and independent ecosystem. The architecture currently describes a recoverable boot Core, an immutable operational Foundation candidate, and an extensible Environment. Deterministic operation and authorization must work without AI.

## Canonical locations

- Overall system: [architecture spec](../docs/AGENTICOS_ARCHITECTURE_SPEC.md)
- Decision statuses: [decision register](../docs/ARCHITECTURE_DECISIONS.md)
- Sequencing and gates: [roadmap](../docs/DEVELOPMENT_ROADMAP.md)
- Unresolved issues: [open questions](../docs/OPEN_QUESTIONS.md)
- Technical evidence: [research register](../docs/RESEARCH_REGISTER.md)
- Allowed work: [AGENTS.md](../AGENTS.md)

## Current boundary

Repository foundation work is authorized. OS implementation and privileged or external-system actions require later explicit authorization. No implementation state should be inferred from architecture documents.

## Key distinctions

- A UKI is a container for built components; it is not itself a compiler optimization target.
- AOS-CORE, AOS-PY, AOS-NATIVE, and AOS-IMAGE have different artifact and update lifecycles.
- pip/uv manage Python environments or artifacts within their scope; neither is thereby the operating system package manager.
- EROFS performance is a question to measure, not an established advantage.
- AI predictions and cross-machine transferred knowledge are hypotheses until validated on target hardware.
