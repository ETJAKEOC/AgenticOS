#!/usr/bin/env python3
"""Check required files, local Markdown links, submodules, and reference quarantine."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
REQUIRED = [
    "README.md", "AGENTS.md", "CONTRIBUTING.md", "SECURITY.md",
    "CODE_OF_CONDUCT.md", "docs/AGENTICOS_ARCHITECTURE_SPEC.md",
    "docs/ARCHITECTURE_DECISIONS.md", "docs/DEVELOPMENT_ROADMAP.md",
    "docs/OPEN_QUESTIONS.md", "docs/BOOT_ARCHITECTURE.md",
    "docs/BUILD_AND_ARTIFACT_ARCHITECTURE.md", "docs/NATIVE_ENGINEERING.md",
    "docs/DISTRIBUTED_BUILD_FABRIC.md", "docs/PACKAGE_ECOSYSTEM.md",
    "docs/REFERENCE_LIBRARY_PLAN.md", "docs/SECURITY_ARCHITECTURE.md",
    "docs/REVISION_HISTORY.md", "docs/RESEARCH_REGISTER.md",
    "docs/governance/LICENSE_STATUS.md",
    "docs/research/reference-library-manifest.json",
    "build/schemas/artifact-manifest.schema.json",
    "build/manifests/toolchain-baseline.json",
]


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args], cwd=root, check=False, capture_output=True, text=True
    )


def validate_submodules(root: Path) -> list[str]:
    if not (root / ".git").exists():
        return []
    errors: list[str] = []
    modules_file = root / ".gitmodules"
    if modules_file.exists():
        config = _git(root, "config", "--file", ".gitmodules", "--get-regexp",
                      r"^submodule\..*\.path$")
        if config.returncode != 0:
            return [".gitmodules could not be parsed or has no submodule paths"]
        for line in config.stdout.splitlines():
            try:
                _, path = line.split(None, 1)
            except ValueError:
                errors.append("malformed submodule path entry in .gitmodules")
                continue
            if not (root / path).exists():
                errors.append(f"submodule checkout missing: {path}")
    status = _git(root, "submodule", "status", "--recursive")
    if status.returncode != 0:
        errors.append("git submodule status failed")
    for line in status.stdout.splitlines():
        if line and line[0] in "-+U":
            errors.append(f"submodule is uninitialized, changed, or conflicted: {line}")
    return errors


def validate(root: Path = ROOT) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    for relative in REQUIRED:
        if not (root / relative).is_file():
            errors.append(f"required file missing: {relative}")

    for markdown in root.rglob("*.md"):
        relative_parts = markdown.relative_to(root).parts
        if any(part in {".REF", ".git", ".idea"} for part in relative_parts):
            continue
        if relative_parts and relative_parts[0] == "DOCS":
            continue
        try:
            content = markdown.read_text(encoding="utf-8")
        except OSError as exc:
            errors.append(f"cannot read {markdown.relative_to(root)}: {exc}")
            continue
        for target in LINK.findall(content):
            target = target.strip().split("#", 1)[0]
            if not target or target.startswith(("https://", "http://", "mailto:", "file:")):
                continue
            path = unquote(target).split("?", 1)[0]
            if path.startswith("/"):
                errors.append(f"{markdown.relative_to(root)}: non-portable absolute link: {target}")
                continue
            resolved = (markdown.parent / path).resolve()
            if not resolved.exists():
                errors.append(f"{markdown.relative_to(root)}: broken local link: {target}")

    git_dir = root / ".git"
    if git_dir.exists():
        tracked = _git(root, "ls-files", "--", ".REF")
        if tracked.returncode == 0 and tracked.stdout.strip():
            errors.append("reference quarantine contains tracked files")
        elif tracked.returncode not in (0, 128):
            errors.append("could not inspect Git tracking state for .REF")
        errors.extend(validate_submodules(root))
    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1
    print("Repository structure, links, submodules, and quarantine checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
