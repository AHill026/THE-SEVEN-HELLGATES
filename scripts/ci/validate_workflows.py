#!/usr/bin/env python3
"""YAML-aware, deterministic static policy checks for SHG GitHub Actions workflows.

This is a guardrail, not a complete security scanner. Ruby's standard-library
Psych parser supplies structured YAML data; comments and quoted lookalikes do
not count as workflow configuration.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

WORKFLOW_DIR = Path(".github/workflows")
FULL_SHA = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}$")
SECRET_EXPR = re.compile(r"\$\{\{\s*secrets\.([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
SHELL_TRACE = re.compile(r"(?m)^\s*set\s+-[^\n]*x")
OUTPUT_COMMAND = re.compile(
    r"(?im)(?:^|[;&|]\s*)(?:echo|printf)\b[^\n]*|(?:^|[;&|]\s*)(?:printenv|env)\b[^\n]*"
)
VAR_REFERENCE = re.compile(r"\$(?:\{([A-Za-z_][A-Za-z0-9_]*)\}|([A-Za-z_][A-Za-z0-9_]*))")


def parse_yaml(content: str) -> dict[str, Any]:
    """Parse YAML with Ruby's standard-library Psych parser and return JSON data."""
    ruby = (
        "begin; require 'yaml'; require 'json'; "
        "value = YAML.safe_load(STDIN.read, permitted_classes: [], permitted_symbols: [], aliases: true); "
        "abort 'workflow root must be a mapping' unless value.is_a?(Hash); "
        "puts JSON.generate(value); rescue Psych::Exception => e; warn e.message; exit 1; end"
    )
    result = subprocess.run(
        ["ruby", "-e", ruby], input=content, text=True,
        capture_output=True, check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "YAML parser rejected document")
    value = json.loads(result.stdout)
    if not isinstance(value, dict):
        raise ValueError("workflow root must be a mapping")
    return value


def _permission_errors(path: str, permissions: Any, scope: str) -> list[str]:
    errors: list[str] = []
    if permissions == "write-all":
        return [f"{path}: {scope} permissions: write-all is prohibited"]
    if not isinstance(permissions, dict) or not permissions:
        return [f"{path}: {scope} permissions must be an explicit non-empty mapping"]
    for name, level in permissions.items():
        if level not in ("read", "write", "none"):
            errors.append(f"{path}: invalid permission level for {scope} '{name}': {level!r}")
    return errors


def _walk_steps(value: Any):
    if isinstance(value, dict):
        steps = value.get("steps")
        if isinstance(steps, list):
            for step in steps:
                if isinstance(step, dict):
                    yield step
        for child in value.values():
            yield from _walk_steps(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_steps(child)


def inspect_workflow(path: str, content: str) -> list[str]:
    """Return policy violations found in a workflow's parsed YAML structure."""
    errors: list[str] = []
    try:
        document = parse_yaml(content)
    except (ValueError, json.JSONDecodeError) as exc:
        return [f"{path}: invalid workflow YAML: {exc}"]

    top_permissions = document.get("permissions")
    jobs = document.get("jobs", {})
    if not isinstance(jobs, dict):
        return [f"{path}: jobs must be a mapping"]

    if top_permissions is None and not any(
        isinstance(job, dict) and job.get("permissions") is not None
        for job in jobs.values()
    ):
        errors.append(f"{path}: missing explicit workflow/job permissions declaration")
    if top_permissions is not None:
        errors.extend(_permission_errors(path, top_permissions, "workflow"))
    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            errors.append(f"{path}: job '{job_name}' must be a mapping")
            continue
        if job.get("permissions") is not None:
            errors.extend(_permission_errors(path, job["permissions"], f"job '{job_name}'"))

    for step in _walk_steps(document):
        action_ref = step.get("uses")
        if action_ref is not None and not str(action_ref).startswith("./"):
            if not FULL_SHA.fullmatch(str(action_ref)):
                errors.append(
                    f"{path}: action reference is not pinned to a full 40-character "
                    f"commit SHA: {action_ref}"
                )

    # Only inspect executable run blocks and structured env declarations.
    secret_env_names: set[str] = set()
    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            continue
        env_layers = [document.get("env", {}), job.get("env", {})]
        steps = job.get("steps", [])
        if isinstance(steps, list):
            env_layers.extend(
                step.get("env", {}) for step in steps
                if isinstance(step, dict)
            )
        for env in env_layers:
            if isinstance(env, dict):
                secret_env_names.update(
                    str(name) for name, value in env.items()
                    if isinstance(value, str) and SECRET_EXPR.search(value)
                )

    for step in _walk_steps(document):
        run = step.get("run")
        if not isinstance(run, str):
            continue
        if SECRET_EXPR.search(run):
            errors.append(f"{path}: secret expression is embedded directly in an executable run block")
        if secret_env_names and SHELL_TRACE.search(run):
            errors.append(f"{path}: shell tracing is enabled in a step with secret-backed environment variables")
        for match in OUTPUT_COMMAND.finditer(run):
            command = match.group(0)
            if re.search(r"\b(?:printenv|env)\b", command):
                args = command.split()
                if len(args) <= 1 or any(VAR_REFERENCE.search(arg) for arg in args[1:]):
                    errors.append(f"{path}: possible environment/secret dump in executable run block")
            referenced = {
                a or b for a, b in VAR_REFERENCE.findall(command)
            }
            if secret_env_names.intersection(referenced):
                errors.append(f"{path}: possible output of secret-backed environment variable")
    return sorted(set(errors))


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

    print(
        f"PASS: {len(workflows)} workflow file(s) satisfy YAML-aware static policy checks "
        "(not a comprehensive security scanner)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
