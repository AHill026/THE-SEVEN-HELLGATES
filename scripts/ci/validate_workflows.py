#!/usr/bin/env python3
"""Deterministic static checks for SHG GitHub Actions workflow files."""

from __future__ import annotations

import re
import sys
from pathlib import Path

WORKFLOW_DIR = Path(".github/workflows")
ACTION_USE = re.compile(r"^\s*uses:\s*([^\s#]+)", re.MULTILINE)
PERMISSIONS_KEY = re.compile(r"^\s{0,4}permissions\s*:", re.MULTILINE)
WRITE_ALL = re.compile(r"^\s*permissions\s*:\s*write-all\s*$", re.MULTILINE)
SECRET_ECHO = re.compile(
    r"\b(?:echo|printf|printenv|env)\b[^\n]*\$\{\{\s*secrets\.",
    re.IGNORECASE,
)
FULL_SHA = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}$")


def main() -> int:
    workflows = sorted(
        path for path in WORKFLOW_DIR.glob("*")
        if path.is_file() and path.suffix in {".yml", ".yaml"}
    )
    errors: list[str] = []

    if not workflows:
        print("ERROR: no workflow YAML files found", file=sys.stderr)
        return 1

    for path in workflows:
        content = path.read_text(encoding="utf-8")

        if not PERMISSIONS_KEY.search(content):
            errors.append(f"{path}: missing explicit permissions declaration")

        if WRITE_ALL.search(content):
            errors.append(f"{path}: broad permissions: write-all is prohibited")

        for match in ACTION_USE.finditer(content):
            action_ref = match.group(1)
            if action_ref.startswith("./"):
                continue
            if not FULL_SHA.fullmatch(action_ref):
                errors.append(
                    f"{path}: action reference is not pinned to a full 40-character "
                    f"commit SHA: {action_ref}"
                )

        for line_number, line in enumerate(content.splitlines(), start=1):
            if SECRET_ECHO.search(line):
                errors.append(
                    f"{path}:{line_number}: possible direct secret output to logs"
                )

        if not any(error.startswith(f"{path}:") for error in errors):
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
