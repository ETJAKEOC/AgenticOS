# AgenticOS Agent Instructions

Read this file first. Then consult [project context](.agents/PROJECT_CONTEXT.md), [rules](.agents/AGENT_RULES.md), and the relevant canonical document linked from the [README](README.md).

## Authority

- Human operator approval is required to move architecture decisions into `OPERATOR_APPROVED`.
- Separate, explicit scope is required for `IMPLEMENTATION_AUTHORIZED`.
- Current authorization covers repository documentation, research, references, lightweight validation, and foundational CI only.
- Agents may propose, research, reconcile, and audit. They may not approve decisions, infer implementation authorization, or perform OS implementation.

## Evidence

Label claims as proposed, sourced fact, measurement, or hypothesis. Cite primary sources and capture source version/date for changeable facts. Never report prediction as measurement, static files as passing verification, or one machine's result as universal.

## Workflow

Use a focused branch and reviewable changes. Preserve dirty work. Do not stage `.REF/`, generated artifacts, credentials, or unrelated files. Keep the repository standalone and use relative links. Run only checks relevant to the change and report exact commands and outcomes.

See [.agents/AGENT_RULES.md](.agents/AGENT_RULES.md) for the full collaboration contract.
