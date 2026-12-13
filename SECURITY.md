# Security Policy

AgenticOS has no production system or supported release yet. This repository accepts security reports about its documentation, CI, validation tools, and future architecture proposals.

Do not include credentials, private keys, personal data, or exploitable details in public issues. For a suspected vulnerability, contact the repository owner through a private channel configured by the operator. The project has not established a security response SLA or private reporting integration.

CI uses read-only repository permissions and does not publish artifacts or access secrets. Any future workflow that needs write permissions must be separately reviewed and narrowly scoped.

The proposed system must keep deterministic authorization independent of AI inference. Agent-generated actions are proposals; deterministic policy and explicit operator approval govern privileged execution. See [Security Architecture](docs/SECURITY_ARCHITECTURE.md).
