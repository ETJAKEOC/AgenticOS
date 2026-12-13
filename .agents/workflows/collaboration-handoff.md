# Collaboration and Handoff

Proposed collaboration sequence:

1. A research contributor investigates a defined question and records sources, versions, facts, uncertainty, and counter-evidence.
2. An architecture contributor proposes a bounded design and updates affected documents and decision records.
3. Independent reviewers check evidence, security, compatibility, and consistency; record disagreement rather than silently smoothing it over.
4. Reconcile findings and present open decisions to the operator.
5. The operator records approval. Implementation still needs separate scoped authorization.
6. An authorized implementation contributor works on a short-lived isolated branch with acceptance criteria and relevant checks.
7. Independent review follows; the operator controls merge and release.

Every handoff should include: objective, scope, changed files, decision-status effects, sources/evidence, commands and results, unresolved risks, and recommended next action. Agents must not create or approve their own architecture decisions.
