#!/usr/bin/env python3
"""Read-only, cross-vendor SHG physical GPU inventory probe.

Detects NVIDIA and AMD adapters and available compute/graphics diagnostics.
It does not install drivers, change devices, modify assets, or push to Git.
"""
from __future__ import annotations

import importlib.util
import json
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def run(command: list[str], timeout: int = 12) -> dict:
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
        return {
            "available": True,
            "returncode": p.returncode,
            "stdout": p.stdout.strip()[:16000],
            "stderr": p.stderr.strip()[:4000],
        }
    except FileNotFoundError:
        return {"available": False, "reason": "executable_not_found"}
    except subprocess.TimeoutExpired:
        return {"available": False, "reason": "timed_out"}
    except Exception as exc:
        return {"available": False, "reason": type(exc).__name__}


def first_available(commands: list[list[str]]) -> dict:
    attempts = []
    for command in commands:
        result = run(command)
        attempts.append({"command": command, **result})
        if result.get("available") and result.get("returncode") == 0:
            return {"detected": True, "selected": attempts[-1], "attempts": attempts}
    return {"detected": False, "attempts": attempts}


def main() -> int:
    nvidia = first_available([
        ["nvidia-smi", "--query-gpu=name,uuid,memory.total,driver_version", "--format=csv,noheader"],
        ["nvidia-smi"],
    ])
    amd = first_available([
        ["amd-smi", "list", "--json"],
        ["rocm-smi", "--json"],
        ["rocminfo"],
    ])
    pci = run(["lspci", "-nn"])
    vulkan = run(["vulkaninfo", "--summary"])
    blender_path = shutil.which("blender")
    blender = run([blender_path, "--version"]) if blender_path else {
        "available": False, "reason": "executable_not_found"
    }

    torch_info = {"installed": importlib.util.find_spec("torch") is not None}
    if torch_info["installed"]:
        try:
            import torch
            torch_info.update({
                "version": torch.__version__,
                "cuda_available": bool(torch.cuda.is_available()),
                "cuda_build": getattr(torch.version, "cuda", None),
                "hip_build": getattr(torch.version, "hip", None),
                "device_count": int(torch.cuda.device_count()),
                "devices": [
                    {
                        "index": i,
                        "name": torch.cuda.get_device_name(i),
                        "memory_bytes": int(torch.cuda.get_device_properties(i).total_memory),
                    }
                    for i in range(torch.cuda.device_count())
                ],
            })
        except Exception as exc:
            torch_info["runtime_error"] = type(exc).__name__

    report = {
        "schema": "shg.cross-vendor-gpu-inventory.r01",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "host": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "adapters": {
            "nvidia": nvidia,
            "amd": amd,
            "pci_inventory": pci,
        },
        "compute_and_graphics": {
            "vulkaninfo_summary": vulkan,
            "torch": torch_info,
            "environment": {
                key: os.environ.get(key)
                for key in ("CUDA_VISIBLE_DEVICES", "ROCR_VISIBLE_DEVICES", "HIP_VISIBLE_DEVICES")
                if key in os.environ
            },
        },
        "blender": {
            "path": blender_path,
            "version": blender,
            "note": "Executable/version detection does not prove that this Blender build can render on the detected GPU.",
        },
        "safety": {
            "read_only": True,
            "installs_or_changes_drivers": False,
            "changes_gpu_settings": False,
            "modifies_game_assets": False,
            "modifies_git_or_pushes": False,
            "prints_credentials": False,
        },
    }
    rendered = json.dumps(report, indent=2)
    print(rendered)
    output_path = os.environ.get("SHG_GPU_REPORT_PATH")
    if output_path:
        path = Path(output_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered + "\n", encoding="utf-8")
        print(f"REPORT_PATH={path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
