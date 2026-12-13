# Validation Utilities

- `validate_manifests.py`: JSON parse and structural checks for the reference catalog, toolchain declaration, and artifact schema proposal.
- `validate_repository.py`: required-document, local Markdown-link, and reference-quarantine checks.

These are repository hygiene checks. They do not implement a complete JSON Schema validator, audit every external link, check upstream licensing, validate Actions semantics, or verify architecture.
