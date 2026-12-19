#!/usr/bin/env python3
"""Read-only Kaggle + NVIDIA capability probe for SHG GPU workers."""
from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def command(args: list[str], timeout: int = 15) -> dict:
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout, check=False)
        return {"available": True, "returncode": p.returncode,
                "stdout": p.stdout.strip()[:10000], "stderr": p.stderr.strip()[:2000]}
    except FileNotFoundError:
        return {"available": False, "reason": "not_found"}
    except subprocess.TimeoutExpired:
        return {"available": False, "reason": "timeout"}
    except Exception as exc:
        return {"available": False, "reason": type(exc).__name__}


def main() -> int:
    kaggle_markers = {
        "KAGGLE_KERNEL_RUN_TYPE": os.environ.get("KAGGLE_KERNEL_RUN_TYPE"),
        "KAGGLE_KERNEL_INTEGRATIONS": os.environ.get("KAGGLE_KERNEL_INTEGRATIONS"),
        "KAGGLE_URL_BASE": os.environ.get("KAGGLE_URL_BASE"),
    }
    nvidia = command(["nvidia-smi", "--query-gpu=index,name,uuid,memory.total,driver_version",
                      "--format=csv,noheader"])
    torch_available = importlib.util.find_spec("torch") is not None
    torch_report = {"installed": torch_available}
    if torch_available:
        try:
            import torch
            torch_report.update({
                "version": torch.__version__,
                "cuda_build": torch.version.cuda,
                "cuda_available": torch.cuda.is_available(),
                "device_count": torch.cuda.device_count(),
                "devices": [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())],
            })
        except Exception as exc:
            torch_report["probe_error"] = type(exc).__name__

    report = {
        "schema": "shg.kaggle-nvidia-preflight.r01",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "runtime": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
            "kaggle_environment_markers": kaggle_markers,
        },
        "nvidia": {
            "nvidia_smi": nvidia,
            "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
            "torch": torch_report,
        },
        "blender": {
            "path": shutil.which("blender"),
            "version": command([shutil.which("blender"), "--version"])
                       if shutil.which("blender") else {"available": False, "reason": "not_found"},
        },
        "safety": {
            "read_only": True,
            "installs_packages": False,
            "downloads_assets": False,
            "mounts_drive": False,
            "prints_credentials": False,
            "modifies_git": False,
            "pushes_to_repository": False,
        },
    }
    output = json.dumps(report, indent=2)
    print(output)
    out_path = Path("/kaggle/working/SHG_KAGGLE_NVIDIA_PREFLIGHT_R01.json")
    try:
        out_path.write_text(output + "\n", encoding="utf-8")
        print(f"REPORT_PATH={out_path}")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
