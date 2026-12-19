# SHG Cross-Vendor Physical GPU Interface R01

**Status:** Foundation specification and read-only inventory probe  
**Branch:** `shg/cloud-gpu-infrastructure-r01`  
**Scope:** NVIDIA and AMD physical GPU discovery; no provisioning or game-asset mutation.

## Objective

Provide a provider-independent interface between SHG development tools and authorized compute workers. A worker may be a local desktop, laptop, or cloud VM with an attached physical GPU. Kaggle and Colab remain externally managed notebook runtimes; the repository does not create or attach their hardware.

## R01 capabilities

- Read-only NVIDIA discovery through `nvidia-smi`.
- Read-only AMD discovery through `amd-smi`, `rocm-smi`, and `rocminfo`.
- Optional PCI inventory through `lspci`.
- Optional Vulkan diagnostics through `vulkaninfo`.
- PyTorch CUDA/HIP runtime visibility, when PyTorch is installed.
- Blender executable/version discovery.
- JSON report output; no credentials are read or emitted.

Run:

```bash
python3 tools/gpu_manager/shg_cross_vendor_gpu_inventory_r01.py
```

To save a report:

```bash
SHG_GPU_REPORT_PATH=./artifacts/gpu-inventory.json python3 tools/gpu_manager/shg_cross_vendor_gpu_inventory_r01.py
```

The probe does not install packages, drivers, Blender, or SDKs. Missing utilities are reported as unavailable, not treated as proof that the hardware is absent.

## Adapter and backend policy

| Vendor | Discovery | Compute/render path (host-dependent) |
|---|---|---|
| NVIDIA | `nvidia-smi`, PCI | CUDA / OptiX / Vulkan |
| AMD | `amd-smi`, `rocm-smi`, `rocminfo`, PCI | ROCm / HIP / Vulkan |

Backend availability depends on operating system, GPU generation, driver, SDK/runtime, and the specific Blender or Godot build. A successful hardware inventory is not a render certification.

## Interface layers

1. **Hardware inventory:** vendor, model, device identity, VRAM, driver and visibility.
2. **Backend diagnostics:** CUDA, OptiX, HIP/ROCm, Vulkan and OpenCL where independently available.
3. **Worker connector:** explicit registration of a user-authorized machine; authenticated transport and least-privilege job execution.
4. **Test orchestration:** reproducible Blender render and Godot benchmark jobs with bounded resource use.
5. **Evidence:** timestamped JSON, logs, benchmark configuration, artifact hashes and pass/fail criteria.

## Safety and governance

- No remote execution or machine enrollment in R01.
- No automatic driver, firmware, BIOS, or system package changes.
- No GPU overclocking, undervolting, fan-control, or power-limit changes.
- No reading or printing tokens, passwords, or private keys.
- No editing approved Blender sources or game assets.
- No Git push, merge, deployment, or protected-branch changes.
- All later write-capable worker actions require a separate explicit approval and isolated feature-branch/workspace design.

## Acceptance criteria

- Probe runs on Linux with neither vendor utility installed and still emits a valid report.
- NVIDIA-only, AMD-only, dual-vendor, and CPU-only hosts are represented without assuming a specific device.
- Missing optional utilities do not crash the probe.
- Report clearly distinguishes hardware discovery from compute runtime availability and Blender render-backend validation.
- No package installation, asset mutation, or Git operation occurs.

## Next releases

- **R02:** normalized hardware model and driver/backend compatibility matrix.
- **R03:** explicit worker registration and secure job protocol.
- **R04:** isolated Blender benchmark harness.
- **R05:** Godot runtime benchmark harness (FPS, frame-time percentiles, resolution, renderer, device and driver metadata).
- **R06:** consolidated SHG GPU Control Center UI.

No release should be interpreted as authorization to modify protected project assets, merge to `main`, or deploy the game.
