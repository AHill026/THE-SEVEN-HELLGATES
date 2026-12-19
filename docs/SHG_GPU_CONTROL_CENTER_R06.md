# SHG GPU Control Center R06

**Status:** Local static evidence dashboard  
**Branch:** `shg/cloud-gpu-infrastructure-r01`  
**Vendors:** NVIDIA + AMD

## Purpose

Provide one readable dashboard for the JSON evidence produced by hardware inventory, compatibility diagnostics, Blender R04, and Godot R05.

R06 is deliberately a local static report viewer. It does not attempt to enroll workers, connect to a coordinator, probe hardware, execute jobs, or alter system settings. The operator explicitly supplies each report path.

## Generate the dashboard

From the repository root:

```bash
python3 tools/gpu_manager/shg_gpu_control_center_r06.py \
  --inventory ./evidence/gpu_inventory.json \
  --compatibility ./evidence/gpu_compatibility.json \
  --blender ./evidence/SHG_BLENDER_GPU_BENCHMARK_R04.json \
  --godot ./evidence/SHG_GODOT_PERFORMANCE_BENCHMARK_R05.json \
  --output ./evidence/SHG_GPU_CONTROL_CENTER_R06.html
```

All report arguments are optional. If a category is not supplied, the dashboard labels it as not provided. It never interprets a missing report as proof that a GPU is absent.

Open the resulting HTML file locally in a browser. It has no external scripts, stylesheets, fonts, images, or network dependencies.

## Dashboard sections

- Hardware inventory
- Compatibility diagnostics
- Blender GPU benchmark
- Godot performance benchmark

Each section displays a high-level status, selected scalar metrics, source filename, and expandable raw JSON evidence.

## Status interpretation

- **GPU PASS:** at least one Blender R04 GPU backend render completed successfully.
- **CPU ONLY:** CPU render passed but no GPU render is recorded as passing.
- **PASS / FAIL:** reflects a top-level report status when provided.
- **REVIEW:** report exists but does not provide a recognized overall status.
- **NOT PROVIDED:** no report path was supplied.

Godot headless results are engine/CPU/physics measurements, not GPU throughput. Windowed adapter details are informational and not a calibrated GPU benchmark.

## Security and privacy

- Reads only explicitly supplied JSON files.
- Writes only the selected HTML output file.
- Escapes report content before embedding it in HTML.
- No network, telemetry, browser storage, external assets, or remote worker actions.
- No shell commands, driver management, GPU tuning, Git operations, or game asset access.
- Reports may contain host details; review before sharing.

## Acceptance gate

1. Python syntax check passes.
2. Dashboard generates with zero, one, or all four report categories.
3. Invalid JSON and missing input paths fail clearly.
4. Embedded values are HTML-escaped.
5. Generated dashboard opens offline with no external dependencies.
6. No production SHG project, protected asset, or main branch is modified.

## Roadmap status

R06 completes the first local control-center UI layer. Live worker connectivity, worker enrollment/revocation, and remote job orchestration remain separate future releases requiring their own security review and explicit approval.
