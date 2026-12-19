# SHG Blender GPU Benchmark R04

**Status:** Isolated synthetic benchmark harness  
**Branch:** `shg/cloud-gpu-infrastructure-r01`  
**Targets:** NVIDIA and AMD through Blender Cycles backends

## Purpose

Measure a repeatable Blender Cycles render on the CPU and on GPU backends actually exposed by the installed Blender build and host driver stack. This tests the Blender application path, not merely whether an OS or PyTorch can see a GPU.

## Run

Use an installed Blender build that matches the host's GPU driver/backend support:

```bash
blender --background --factory-startup \
  --python tools/gpu_manager/shg_blender_gpu_benchmark_r04.py -- \
  --output-dir /tmp/shg_gpu_benchmark \
  --resolution 256 \
  --samples 32
```

On Kaggle, the equivalent command can be run from the repository root after confirming the runtime GPU is assigned and Blender is installed. Do not infer GPU availability from a stale preflight report; run `nvidia-smi` or the AMD equivalent in the current session first.

## Test behavior

- Builds a small synthetic scene in memory.
- Runs a CPU Cycles baseline.
- Probes Blender Cycles backends: OptiX, CUDA, HIP, oneAPI, and Metal.
- Runs GPU renders only for backends that expose at least one non-CPU device.
- Records per-backend device names/types/IDs, render duration, output image size, errors, Blender version, and host details.
- Writes `SHG_BLENDER_GPU_BENCHMARK_R04.json` and PNG renders under the selected output directory.

## Vendor notes

- **NVIDIA:** OptiX and/or CUDA may be exposed, depending on Blender build, GPU generation, and installed driver.
- **AMD:** HIP may be exposed on supported AMD GPU/OS/driver combinations. Vulkan visibility alone does not imply Cycles HIP support.
- The script reports only backends Blender itself exposes. It does not install drivers, CUDA, ROCm, or Blender.
- A GPU listed by `nvidia-smi` or `amd-smi` is not sufficient evidence of a successful Blender GPU render. A GPU render marked PASS is the relevant result for this test.

## Safety and isolation

- Starts from Blender factory startup state.
- Does not open, import, or save any SHG project `.blend`.
- Creates only synthetic geometry in memory.
- Writes PNG and JSON evidence only to the explicitly selected output directory.
- Does not change drivers, system settings, GPU clocks, power limits, fan curves, or firmware.
- Does not mount Drive, access credentials, use the network, or run Git operations.
- Does not change approved Gluttony baselines or any protected asset.

## Interpreting results

- CPU PASS confirms the Blender executable can complete the benchmark render.
- GPU backend PASS confirms Blender completed the same synthetic render using that backend.
- GPU backend absent means the installed Blender/runtime did not expose a usable non-CPU device for that backend.
- GPU backend FAIL records the error; it must not be reclassified as a pass based on hardware inventory alone.
- Compare CPU and GPU timings only when Blender version, resolution, sample count, scene, and host conditions match.
- This is a smoke benchmark, not a calibrated cross-machine performance score and not a certification of SHG production scenes.

## Limitations

The in-process script does not enforce a hard timeout for an individual render. Run it in a disposable worker process with an external timeout for unattended use. R04 does not provide remote execution, worker enrollment, or Godot testing.

## Acceptance gate

1. Python syntax check passes.
2. CPU render completes and report/PNG are valid.
3. GPU render is marked PASS only after Blender reports successful completion on a non-CPU backend.
4. Missing backend or failed render is recorded transparently.
5. Source asset hashes remain unchanged because no project assets are opened.
6. No Git/main/deployment/permission changes occur.
