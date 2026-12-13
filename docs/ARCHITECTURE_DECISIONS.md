# Architecture Decision Register

All records below are proposals or unresolved work. The operator alone may change a record to `OPERATOR_APPROVED`; implementation requires a separate explicit scope recorded as `IMPLEMENTATION_AUTHORIZED`.

## Status vocabulary

- `PROPOSED`: candidate documented, not yet reviewed.
- `UNDER_REVIEW`: evidence or independent review is being gathered.
- `OPERATOR_APPROVED`: explicitly approved by the operator.
- `IMPLEMENTATION_AUTHORIZED`: separately authorized implementation scope; approval alone is insufficient.
- `DEFERRED`: intentionally postponed pending evidence, prerequisite, or capacity.
- `REJECTED`: explicitly declined; retained for history.
- `SUPERSEDED`: replaced by a later record.

## Register

| ID | Topic | Status | Current statement / gate |
|---|---|---|---|
| ADR-0001 | Deterministic core independent of inference | PROPOSED | Preserve boot, recovery, and safety functions without LLM or network. |
| ADR-0002 | Agent proposal and deterministic authorization separation | PROPOSED | Define authorization independently of agent reasoning and model providers. |
| ADR-0003 | Three-stage Core/Foundation/Environment decomposition | PROPOSED | Detailed boundaries remain under design. |
| ADR-0004 | UKI and standalone recovery Core | PROPOSED | UKI packaging is a candidate; recovery requirements and trust model remain open. |
| ADR-0005 | Immutable root filesystem candidate | PROPOSED | Evaluate EROFS and alternatives; no performance advantage assumed. |
| ADR-0006 | AOS-PKG artifact classes | PROPOSED | Preserve distinct AOS-CORE/PY/NATIVE/IMAGE lifecycles. |
| ADR-0007 | Python packaging responsibilities | PROPOSED | Define roles for pip, uv, isolated app environments, native dependencies, and OS packages. |
| ADR-0008 | Clang/LLVM native engineering direction | PROPOSED | Measure technique/component applicability and supported toolchains. |
| ADR-0009 | Distributed build fabric | PROPOSED | Disposable workers; durable artifacts and provenance; coordinator design deferred. |
| ADR-0010 | Evidence-driven hardware optimization | PROPOSED | Predictions and cross-machine transfer remain hypotheses pending local validation. |
| ADR-0011 | Initial GitHub Actions use | PROPOSED | Initial CI surface only; maintain portability to other runners/fabrics. |
| ADR-0012 | Reference library handling | PROPOSED | Curate documentation links first; add submodules only after explicit inventory review. |
| ADR-0013 | Project license | DEFERRED | Operator must select after reviewing obligations and intended redistribution. |
| ADR-0014 | Release/version policy | DEFERRED | Define after artifact and compatibility boundaries are approved. |
| ADR-0015 | Linux Kbuild distributed ThinLTO use | UNDER_REVIEW | Linux v7.3 exposes an experimental config; integration and constraints require build-system review and controlled validation. |

No item above grants implementation authorization.
