#!/usr/bin/env python3
"""Deterministic static checks for SHG GitHub Actions workflow files."""

from __future__ import annotations

import re
import sys
from pathlib import Path

WORKFLOW_DIR = Path(".github/workflows")
ACTION_USE = re.compile(r"^\s*uses:\s*([^\s#]+)", re.MULTILINE)
PERMISSIONS_KEY = re.compile(r"^\s{0,6}permissions\s*:", re.MULTILINE)
WRITE_ALL = re.compile(r"^\s*permissions\s*:\s*write-all\s*$", re.MULTILINE)
SECRET_ECHO = re.compile(
    r"\b(?:echo|printf|printenv|env)\b[^\n]*\$\{\{\s*secrets\.",
    re.IGNORECASE,
)
FULL_SHA = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}$")


def inspect_workflow(path: str, content: str) -> list[str]:
    """Return policy violations found in one workflow document."""
    errors: list[str] = []
    if not PERMISSIONS_KEY.search(content):
        errors.append(f"{path}: missing explicit permissions declaration")
    if WRITE_ALL.search(content):
        errors.append(f"{path}: broad permissions: write-all is prohibited")

    for match in ACTION_USE.finditer(content):
        action_ref = match.group(1)
        if not action_ref.startswith("./") and not FULL_SHA.fullmatch(action_ref):
            errors.append(
                f"{path}: action reference is not pinned to a full 40-character "
                f"commit SHA: {action_ref}"
            )

    lines = content.splitlines()
    trace_enabled = any(re.search(r"^\s*set\s+-[^\n]*x", line) for line in lines)
    has_secret_expression = "$" + "{{ secrets." in content
    if trace_enabled and has_secret_expression:
        errors.append(f"{path}: shell tracing is enabled in a workflow using secrets")

    for line_number, line in enumerate(lines, start=1):
        if SECRET_ECHO.search(line):
            errors.append(f"{path}:{line_number}: possible direct secret output to logs")
    return errors


def main() -> int:
    workflows = sorted(
        path for path in WORKFLOW_DIR.glob("*")
        if path.is_file() and path.suffix in {".yml", ".yaml"}
    )
    if not workflows:
        print("ERROR: no workflow YAML files found", file=sys.stderr)
        return 1

    errors: list[str] = []
    for path in workflows:
        found = inspect_workflow(str(path), path.read_text(encoding="utf-8"))
        if found:
            errors.extend(found)
        else:
            print(f"PASS: {path}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"FAIL: {len(errors)} workflow policy violation(s)", file=sys.stderr)
        return 1

    print(f"PASS: {len(workflows)} workflow file(s) satisfy static policy checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
