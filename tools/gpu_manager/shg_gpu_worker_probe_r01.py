#!/usr/bin/env python3
"""Read-only SHG GPU worker capability probe. No packages are installed."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def run(command: list[str], timeout: int = 10) -> dict:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
        return {
            "available": True,
            "returncode": result.returncode,
            "stdout": result.stdout.strip()[:12000],
            "stderr": result.stderr.strip()[:3000],
        }
    except FileNotFoundError:
        return {"available": False, "reason": "executable_not_found"}
    except subprocess.TimeoutExpired:
        return {"available": False, "reason": "timed_out"}
    except Exception as exc:
        return {"available": False, "reason": type(exc).__name__}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()

    nvidia = run([
        "nvidia-smi",
        "--query-gpu=name,uuid,memory.total,driver_version",
        "--format=csv,noheader",
    ])
    blender_path = shutil.which("blender")
    blender = run([blender_path, "--version"]) if blender_path else {
        "available": False, "reason": "executable_not_found"
    }

    report = {
        "schema": "shg.gpu-worker-probe.r01",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "host": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "gpu": {
            "nvidia_smi": nvidia,
            "cuda_visible_devices_set": "CUDA_VISIBLE_DEVICES" in os.environ,
            "cuda_visible_devices_value": os.environ.get("CUDA_VISIBLE_DEVICES", ""),
        },
        "software": {
            "git": shutil.which("git") is not None,
            "blender_path": blender_path,
            "blender": blender,
            "torch_installed": importlib.util.find_spec("torch") is not None,
        },
        "policy": {
            "read_only_probe": True,
            "installs_software": False,
            "modifies_project_assets": False,
            "pushes_to_git": False,
            "prints_credentials": False,
        },
    }

    rendered = json.dumps(report, indent=2)
    print(rendered)
    if args.output:
        output = Path(args.output).expanduser()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered + "\n", encoding="utf-8")
        print(f"Report saved: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
