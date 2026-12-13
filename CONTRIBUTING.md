# Contributing

AgenticOS is in architecture development. Contributions should improve evidence, clarity, portability, governance, or lightweight engineering infrastructure.

## Before proposing a change

1. Read [AGENTS.md](AGENTS.md), [decision status](docs/ARCHITECTURE_DECISIONS.md), and the relevant specification.
2. Identify whether the change is research, a proposal, a decision request, or authorized infrastructure.
3. Check the current worktree and preserve existing edits.
4. Do not use `.REF/` content as source material for copied code. It is local, read-only research material and is never committed.

## Branches and commits

Use `main` for reviewed stable state. Short-lived `docs/*`, `research/*`, and `ci/*` branches fit the current stage; add `feature/*` only after implementation is explicitly authorized. Create `develop` only if integration volume later justifies it. Use focused commits with prefixes such as `docs:`, `research:`, `ci:`, and `chore:`. Do not rewrite shared history or force-push.

PRs need an independent review for technical changes. Architecture decisions require operator approval; the author cannot approve their own work. The operator controls merge and release. Configure protected-branch requirements on GitHub separately; this bootstrap does not change repository settings.

## Pull requests

A PR should explain the problem, scope, evidence and sources, decision-state impact, validation run, and remaining uncertainty. Keep unrelated changes out. Architecture changes remain proposals until the operator updates their status. CI passing does not imply architecture approval.

## Versioning and releases

No release versioning scheme is selected. Proposed future releases should use signed, immutable tags and attach manifests, digests, signatures, provenance, and validation results. Release publication requires separate authorization.
