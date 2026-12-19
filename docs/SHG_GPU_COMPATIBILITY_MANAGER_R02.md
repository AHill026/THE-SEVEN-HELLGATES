# SHG GPU Driver & Compute Compatibility Manager R02

**Status:** Read-only diagnostic implementation  
**Branch:** `shg/cloud-gpu-infrastructure-r01`  
**Supported vendor families:** NVIDIA and AMD

## Purpose

R02 inspects host-level GPU utilities, framework runtime visibility, Vulkan/OpenCL diagnostics, and Blender installation. It produces an advisory JSON report so SHG can decide which application-level tests are appropriate.

R02 is deliberately not a driver installer, SDK installer, hardware provisioner, overclocking tool, or certification system.

## Run

```bash
python3 tools/gpu_manager/shg_gpu_compatibility_diagnostics_r02.py
```

Optional report file:

```bash
SHG_GPU_REPORT_PATH=./artifacts/shg-gpu-compatibility-r02.json \
  python3 tools/gpu_manager/shg_gpu_compatibility_diagnostics_r02.py
```

The report is written only when the environment variable is explicitly set. The output directory is created if necessary.

## Diagnostic coverage

| Layer | NVIDIA | AMD |
|---|---|---|
| Vendor inventory | `nvidia-smi` | `amd-smi`, `rocm-smi`, `rocminfo` |
| Framework runtime | PyTorch CUDA visibility | PyTorch HIP/ROCm visibility |
| Shared graphics/compute | Vulkan, optional OpenCL | Vulkan, optional OpenCL |
| Hardware enumeration | Optional PCI inventory | Optional PCI inventory |
| Application discovery | Blender executable/version | Blender executable/version |

Missing utilities are reported as unavailable. A missing utility is not proof that a GPU is physically absent.

## Interpretation rules

- **Hardware visible** does not mean a compute runtime is installed or usable.
- **PyTorch runtime visible** does not prove that Blender or Godot can use the GPU.
- **Vulkan utility success** does not prove that the desired renderer or game build works.
- **Blender executable detected** does not prove that the build includes or can initialize the intended CUDA, OptiX, HIP, or Vulkan backend.
- **AMD ROCm utility output** does not prove that the exact GPU/OS/framework combination is officially supported.
- **NVIDIA driver version** must be evaluated against the CUDA/OptiX and application versions actually used.
- **Godot renderer compatibility** must be tested inside the target Godot version and export/runtime environment.

The script intentionally avoids guessing minimum driver versions from vendor names alone. Compatibility depends on exact GPU model, OS, driver, runtime/SDK, application build, and workload.

## R02 safety contract

- Read-only host diagnostics.
- No network access.
- No package, driver, firmware, BIOS, or SDK installation.
- No GPU configuration, power, fan, clock, or voltage changes.
- No credentials or environment secrets are emitted.
- No source asset or project file is opened for writing.
- No Git operations or pushes.
- No remote worker enrollment or command execution.

## Acceptance criteria

1. Script runs on a CPU-only host and emits a valid report.
2. NVIDIA-only, AMD-only, mixed-vendor, and utility-limited hosts are represented without assuming one vendor.
3. Missing optional commands do not abort the report.
4. PyTorch CUDA and HIP runtime states are reported separately.
5. The report explicitly states that application-level certification was not performed.
6. No software, drivers, GPU settings, project assets, or Git state are changed.

## Next

- **R03:** authenticated, explicitly registered worker connector with least privilege and bounded job manifests.
- **R04:** isolated Blender benchmark with explicit render backend and output verification.
- **R05:** Godot runtime benchmark with renderer, FPS, frame-time percentiles, resolution, device and driver metadata.
- **R06:** GPU Control Center UI.

R02 does not authorize project asset edits, protected-branch merges, deployment, or any machine provisioning.
