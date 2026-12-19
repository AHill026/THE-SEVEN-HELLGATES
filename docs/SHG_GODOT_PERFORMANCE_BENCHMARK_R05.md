# SHG Godot Performance Benchmark R05

**Status:** Isolated synthetic Godot benchmark harness  
**Branch:** `shg/cloud-gpu-infrastructure-r01`

## Purpose

Measure a repeatable synthetic workload in Godot 4 without opening or changing the SHG production project. The workload creates 240 mesh instances and 48 rigid bodies, warms up the engine, then records frame, process, physics, object, and render-server counters.

## Run

From the repository root:

```bash
python3 tools/gpu_manager/shg_godot_performance_benchmark_r05.py \
  --godot /path/to/godot \
  --output-dir ./shg_godot_benchmark_r05
```

The default is **headless** and is intended for stable CPU/engine/physics diagnostics. It does not measure GPU rendering throughput. For a display-backed run:

```bash
python3 tools/gpu_manager/shg_godot_performance_benchmark_r05.py \
  --godot /path/to/godot \
  --windowed \
  --output-dir ./shg_godot_benchmark_r05_windowed
```

A windowed run reports the active rendering adapter and frame timing, but is still a synthetic smoke benchmark rather than a calibrated GPU score. On mobile or remote notebook sessions, windowed mode may not be available.

## Outputs

- `SHG_GODOT_PERFORMANCE_BENCHMARK_R05.json`
- `godot_runtime.log`

The report includes Godot version, OS, display server, adapter details when exposed, workload counts, average/approximate p95/maximum frame time, process/physics timings, object counts, render counters, and explicit safety flags.

## Safety

- The launcher copies only this benchmark template into a temporary directory.
- It starts the synthetic benchmark project, never the production SHG project.
- It does not import, open, edit, or save any production `.godot` project or game assets.
- It does not install Godot, drivers, SDKs, or packages.
- It does not modify GPU clocks, voltage, power, firmware, fan curves, or system settings.
- It does not access the network, mount Drive, or perform Git operations.
- It writes only the JSON report and Godot runtime log under the selected output directory.
- Process timeout is enforced by the Python launcher.

## Interpretation

- **Headless:** useful for CPU/engine/physics comparisons under the same Godot version and workload. GPU throughput is not measured.
- **Windowed:** includes a real display/rendering path and adapter identification when Godot exposes it. Results depend on display resolution, window compositor, renderer, driver, and machine load.
- A detected adapter is not proof of a successful hardware-accelerated render. Inspect the runtime log and report together.
- Compare results only with matching Godot version, renderer, workload, frame count, warmup, and execution mode.
- This is not a game acceptance test, a mobile-device certification, or a production scene benchmark.

## Acceptance gate

1. Python launcher syntax check passes.
2. Godot 4 project starts and exits within the configured timeout.
3. JSON report exists, parses, and contains measured frames.
4. Headless results are labeled as CPU/engine/physics diagnostics, not GPU throughput.
5. Windowed adapter details are reported only when Godot provides them.
6. Existing SHG project and protected assets remain untouched.
