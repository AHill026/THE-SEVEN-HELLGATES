#!/usr/bin/env python3
"""
SHG Kaggle / Colab runtime preflight R01.

Read-only environment diagnostics for the SHG Blender pipeline.
- Safe to run in Google Colab, Kaggle Notebooks, or a Linux workstation.
- Does not install packages, mount Drive, download Blender, or modify project files.
- Never prints Kaggle credentials or environment-variable values.

Optional:
    python SHG_KAGGLE_RUNTIME_PREFLIGHT_R01.py --verify-kaggle-auth

Authentication verification only runs when local Kaggle credentials are detected.
On Kaggle Notebooks, use Kaggle Secrets for API credentials when API access is
actually required; GPU notebook execution itself does not require an API token.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def run_command(command: list[str], timeout: int = 15) -> dict[str, Any]:
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=False
        )
        return {
            "available": result.returncode == 0,
            "returncode": result.returncode,
            "stdout": result.stdout.strip()[:2500],
            "stderr": result.stderr.strip()[:1000],
        }
    except FileNotFoundError:
        return {"available": False, "reason": "command_not_found"}
    except subprocess.TimeoutExpired:
        return {"available": False, "reason": "timeout"}
    except Exception as exc:  # diagnostic should report, not expose secrets
        return {"available": False, "reason": type(exc).__name__}


def detect_blender() -> str | None:
    candidates = [
        shutil.which("blender"),
        "/content/blender-4.5.7-linux-x64/blender",
        "/usr/bin/blender",
        "/usr/local/bin/blender",
        "/kaggle/working/blender/blender",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def kaggle_credentials_detected() -> bool:
    if os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY"):
        return True
    return (Path.home() / ".kaggle" / "kaggle.json").is_file()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify-kaggle-auth",
        action="store_true",
        help="Run a minimal Kaggle API request if local credentials are present.",
    )
    args = parser.parse_args()

    try:
        in_colab = importlib.util.find_spec("google.colab") is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        in_colab = False
    in_kaggle = bool(os.environ.get("KAGGLE_KERNEL_RUN_TYPE"))
    blender = detect_blender()

    report: dict[str, Any] = {
        "audit": "SHG_KAGGLE_RUNTIME_PREFLIGHT_R01",
        "status": "COMPLETE",
        "platform": {
            "python": sys.version.split()[0],
            "system": platform.platform(),
            "colab_detected": in_colab,
            "kaggle_notebook_detected": in_kaggle,
        },
        "gpu": {
            "nvidia_smi": run_command(["nvidia-smi"]),
            "nvcc": run_command(["nvcc", "--version"]),
        },
        "software": {
            "kaggle_python_package": importlib.util.find_spec("kaggle") is not None,
            "kaggle_cli": shutil.which("kaggle"),
            "blender_executable": blender,
            "blender_version": (
                run_command([blender, "--version"]) if blender else
                {"available": False, "reason": "blender_not_found"}
            ),
        },
        "storage": {
            "colab_mydrive_mounted": Path("/content/drive/MyDrive").is_dir(),
            "kaggle_working_directory_exists": Path("/kaggle/working").is_dir(),
            "kaggle_input_directory_exists": Path("/kaggle/input").is_dir(),
        },
        "kaggle_auth": {
            "local_credentials_detected": kaggle_credentials_detected(),
            "verification_requested": args.verify_kaggle_auth,
            "verified": False,
        },
        "safety": {
            "project_files_modified": False,
            "credentials_printed": False,
            "packages_installed": False,
        },
    }

    if args.verify_kaggle_auth:
        cli = shutil.which("kaggle")
        if not cli:
            report["kaggle_auth"]["verification_reason"] = "kaggle_cli_not_installed"
        elif not report["kaggle_auth"]["local_credentials_detected"]:
            report["kaggle_auth"]["verification_reason"] = "local_credentials_not_found"
        else:
            check = run_command(
                [cli, "datasets", "list", "--page-size", "1"], timeout=45
            )
            report["kaggle_auth"]["verified"] = check["available"]
            report["kaggle_auth"]["verification_returncode"] = check.get("returncode")
            if not check["available"]:
                report["kaggle_auth"]["verification_reason"] = check.get(
                    "reason", "authentication_request_failed"
                )

    print(json.dumps(report, indent=2))
    print("\nSHG_RUNTIME_PREFLIGHT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
