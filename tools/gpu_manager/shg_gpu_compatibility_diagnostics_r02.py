#!/usr/bin/env python3
"""SHG R02 read-only GPU driver and compute-backend compatibility diagnostics.

This is an inventory/advisory tool, not a certification test. It does not install,
remove, configure, or modify drivers, SDKs, GPU settings, game assets, or Git.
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


def run(command: list[str], timeout: int = 15) -> dict:
    try:
        p = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
        return {
            "available": True,
            "returncode": p.returncode,
            "ok": p.returncode == 0,
            "stdout": p.stdout.strip()[:18000],
            "stderr": p.stderr.strip()[:5000],
        }
    except FileNotFoundError:
        return {"available": False, "ok": False, "reason": "executable_not_found"}
    except subprocess.TimeoutExpired:
        return {"available": False, "ok": False, "reason": "timed_out"}
    except Exception as exc:
        return {"available": False, "ok": False, "reason": type(exc).__name__}


def command_version(command: list[str]) -> dict:
    return run(command)


def probe_torch() -> dict:
    if importlib.util.find_spec("torch") is None:
        return {"installed": False}
    try:
        import torch
        cuda_available = bool(torch.cuda.is_available())
        hip_build = getattr(torch.version, "hip", None)
        cuda_build = getattr(torch.version, "cuda", None)
        devices = []
        if cuda_available:
            for i in range(torch.cuda.device_count()):
                props = torch.cuda.get_device_properties(i)
                devices.append({
                    "index": i,
                    "name": torch.cuda.get_device_name(i),
                    "memory_bytes": int(props.total_memory),
                    "capability": list(torch.cuda.get_device_capability(i)),
                })
        return {
            "installed": True,
            "version": torch.__version__,
            "cuda_build": cuda_build,
            "hip_build": hip_build,
            "runtime_available": cuda_available,
            "device_count": int(torch.cuda.device_count()) if cuda_available else 0,
            "devices": devices,
        }
    except Exception as exc:
        return {"installed": True, "probe_error": type(exc).__name__}


def main() -> int:
    nvidia = run([
        "nvidia-smi", "--query-gpu=name,uuid,memory.total,driver_version",
        "--format=csv,noheader",
    ])
    amd_smi = run(["amd-smi", "list", "--json"])
    rocm_smi = run(["rocm-smi", "--json"])
    rocminfo = run(["rocminfo"])
    vulkan = run(["vulkaninfo", "--summary"])
    opencl = run(["clinfo"])
    lspci = run(["lspci", "-nn"])
    blender_path = shutil.which("blender")
    blender_version = run([blender_path, "--version"]) if blender_path else {
        "available": False, "ok": False, "reason": "executable_not_found"
    }
    torch = probe_torch()

    nvidia_detected = bool(nvidia.get("ok"))
    amd_detected = bool(amd_smi.get("ok") or rocm_smi.get("ok") or rocminfo.get("ok"))
    vulkan_available = bool(vulkan.get("ok"))
    cuda_runtime = bool(torch.get("runtime_available") and torch.get("cuda_build"))
    hip_runtime = bool(torch.get("runtime_available") and torch.get("hip_build"))

    if nvidia_detected and cuda_runtime:
        nvidia_status = "runtime_visible"
    elif nvidia_detected:
        nvidia_status = "hardware_visible_compute_runtime_unverified"
    else:
        nvidia_status = "not_detected_by_nvidia_smi"

    if amd_detected and hip_runtime:
        amd_status = "runtime_visible"
    elif amd_detected:
        amd_status = "hardware_or_rocm_tools_visible_compute_runtime_unverified"
    else:
        amd_status = "not_detected_by_amd_rocm_tools"

    report = {
        "schema": "shg.gpu-compatibility-diagnostics.r02",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "host": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "vendor_diagnostics": {
            "nvidia": {
                "inventory": nvidia,
                "status": nvidia_status,
                "cuda_runtime_visible_in_torch": cuda_runtime,
                "advisory": (
                    "NVIDIA hardware and a CUDA-enabled PyTorch runtime are visible. "
                    "This does not certify Blender CUDA/OptiX rendering."
                    if nvidia_detected and cuda_runtime else
                    "Check the host driver, CUDA-enabled framework build, device visibility, "
                    "and application-specific backend. No changes were made."
                ),
            },
            "amd": {
                "amd_smi": amd_smi,
                "rocm_smi": rocm_smi,
                "rocminfo": rocminfo,
                "status": amd_status,
                "hip_runtime_visible_in_torch": hip_runtime,
                "advisory": (
                    "AMD/ROCm hardware diagnostics and a HIP-enabled PyTorch runtime are visible. "
                    "This does not certify Blender HIP rendering."
                    if amd_detected and hip_runtime else
                    "ROCm utility output alone does not prove that this GPU, OS, driver, "
                    "framework build, or application supports HIP. Check vendor support matrices."
                ),
            },
        },
        "shared_backends": {
            "vulkaninfo": vulkan,
            "clinfo": opencl,
            "pci_inventory": lspci,
            "torch": torch,
            "blender": {"path": blender_path, "version": blender_version},
        },
        "compatibility_summary": {
            "nvidia_hardware_detected": nvidia_detected,
            "amd_or_rocm_diagnostics_detected": amd_detected,
            "vulkan_tool_reports_success": vulkan_available,
            "blender_executable_detected": bool(blender_path),
            "certification": "not_performed",
            "reason": (
                "A compatibility report is advisory. Actual support depends on exact GPU model, "
                "OS, driver, SDK/runtime, application version/build, and workload. "
                "Run isolated application-level render and game benchmarks before approval."
            ),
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
