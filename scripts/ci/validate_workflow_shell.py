#!/usr/bin/env python3
"""Syntax-check embedded Bash and POSIX shell run blocks in GitHub workflows."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

from validate_workflows import parse_yaml

WORKFLOW_DIR = Path(".github/workflows")


def _jobs(document: dict[str, Any]):
    jobs = document.get("jobs", {})
    if not isinstance(jobs, dict):
        raise ValueError("workflow jobs must be a mapping")
    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            continue
        steps = job.get("steps", [])
        if not isinstance(steps, list):
            continue
        for index, step in enumerate(steps, start=1):
            if isinstance(step, dict) and isinstance(step.get("run"), str):
                yield job_name, index, step


def validate_shell_blocks(path: str, content: str) -> list[str]:
    """Return syntax errors for every Bash/sh run block in a workflow."""
    try:
        document = parse_yaml(content)
    except Exception as exc:
        return [f"{path}: unable to parse workflow before shell validation: {exc}"]

    errors: list[str] = []
    for job_name, index, step in _jobs(document):
        shell = str(step.get("shell", "bash")).strip().lower()
        if shell.startswith("bash"):
            command = ["bash", "-n"]
        elif shell == "sh" or shell.startswith("sh "):
            command = ["sh", "-n"]
        else:
            continue
        result = subprocess.run(
            command, input=step["run"], text=True, capture_output=True, check=False
        )
        if result.returncode:
            detail = result.stderr.strip() or result.stdout.strip() or "unknown shell syntax error"
            errors.append(f"{path}: job '{job_name}' step {index} ({shell}): {detail}")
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
    checked = 0
    for path in workflows:
        content = path.read_text(encoding="utf-8")
        document = parse_yaml(content)
        shell_steps = [
            step for _, _, step in _jobs(document)
            if str(step.get("shell", "bash")).strip().lower().startswith(("bash", "sh"))
        ]
        checked += len(shell_steps)
        found = validate_shell_blocks(str(path), content)
        if found:
            errors.extend(found)
        else:
            print(f"PASS: embedded shell syntax {path}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"FAIL: {len(errors)} embedded shell syntax error(s)", file=sys.stderr)
        return 1

    print(f"PASS: embedded shell syntax validated for {checked} Bash/sh run block(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
