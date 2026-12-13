#!/usr/bin/env python3
"""Dependency-free structural checks for AgenticOS proposal manifests."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def check_reference_catalog(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict) or data.get("manifestVersion") != 1:
        return ["reference manifest must be an object with manifestVersion 1"]
    refs = data.get("references")
    if not isinstance(refs, list) or not refs:
        return ["references must be a non-empty array"]
    seen: set[str] = set()
    required = {
        "id", "name", "url", "classification", "purpose", "learn", "avoid",
        "revision", "licenseReview", "futureDependency",
    }
    for index, ref in enumerate(refs):
        prefix = f"references[{index}]"
        if not isinstance(ref, dict):
            errors.append(f"{prefix} must be an object")
            continue
        missing = sorted(required - ref.keys())
        if missing:
            errors.append(f"{prefix} missing: {', '.join(missing)}")
        identifier = ref.get("id")
        if not isinstance(identifier, str) or not identifier:
            errors.append(f"{prefix}.id must be a non-empty string")
        elif identifier in seen:
            errors.append(f"duplicate reference id: {identifier}")
        else:
            seen.add(identifier)
        if ref.get("classification") not in {"documentation-only", "source-reference"}:
            errors.append(f"{prefix}.classification is not recognized")
        if not isinstance(ref.get("url"), str) or not ref["url"].startswith("https://"):
            errors.append(f"{prefix}.url must be an HTTPS URL")
        if ref.get("revision") is not None:
            errors.append(f"{prefix}.revision must be null until a source is pinned")
        if ref.get("futureDependency") is not False:
            errors.append(f"{prefix} must not imply a selected dependency")
    return errors


def check_artifact_schema(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ["artifact schema must be a JSON object"]
    errors = []
    if data.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
        errors.append("artifact schema must declare JSON Schema Draft 2020-12")
    if not data.get("title", "").startswith("AgenticOS Artifact Index Manifest"):
        errors.append("artifact schema title should identify the proposal")
    required = set(data.get("required", []))
    expected = {"manifestVersion", "artifact", "source", "buildEnvironment",
                "configuration", "digest", "validation"}
    if required != expected:
        errors.append("artifact schema required fields do not match the proposal contract")
    digest = data.get("properties", {}).get("digest", {}).get("properties", {}).get("sha256", {})
    if digest.get("pattern") != "^[a-fA-F0-9]{64}$":
        errors.append("artifact digest must constrain SHA-256 hex length")
    return errors


def _load(path: Path, root: Path) -> tuple[Any | None, list[str]]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), []
    except (OSError, json.JSONDecodeError) as exc:
        return None, [f"{path.relative_to(root)}: {exc}"]


def validate(root: Path | None = None) -> list[str]:
    project_root = (root or Path(__file__).resolve().parents[2]).resolve()
    targets = (
        (project_root / "docs/research/reference-library-manifest.json",
         check_reference_catalog),
        (project_root / "build/schemas/artifact-manifest.schema.json",
         check_artifact_schema),
    )
    errors: list[str] = []
    for path, check in targets:
        data, load_errors = _load(path, project_root)
        errors.extend(load_errors)
        if data is not None:
            errors.extend(f"{path.relative_to(project_root)}: {error}" for error in check(data))
    toolchain_path = project_root / "build/manifests/toolchain-baseline.json"
    toolchain, load_errors = _load(toolchain_path, project_root)
    errors.extend(load_errors)
    if toolchain is not None:
        if toolchain.get("manifestVersion") != 1:
            errors.append("build/manifests/toolchain-baseline.json: manifestVersion must be 1")
        if toolchain.get("status") != "proposal-only":
            errors.append("toolchain baseline must remain proposal-only")
    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1
    print("Manifest structure checks passed (no external schema engine used).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
