"""SHG R04 isolated Blender GPU benchmark.

Run with:
  blender --background --factory-startup --python tools/gpu_manager/shg_blender_gpu_benchmark_r04.py -- --output-dir /tmp/shg_gpu_benchmark

Creates a synthetic scene in memory, renders CPU baseline and detected GPU backends,
and writes JSON evidence plus PNG renders. It never opens or saves a project .blend.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import bpy


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="/tmp/shg_gpu_benchmark")
    parser.add_argument("--resolution", type=int, default=256)
    parser.add_argument("--samples", type=int, default=32)
    parser.add_argument("--timeout-note", default="No per-render timeout is enforced by this in-process script.")
    return parser.parse_args(argv)


def make_scene(resolution: int, samples: int):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    def material(name, color, metallic=0.0, roughness=0.45):
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*color, 1.0)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        return mat

    red = material("SHG Benchmark | Crimson", (0.32, 0.018, 0.028), 0.15, 0.3)
    bone = material("SHG Benchmark | Bone", (0.72, 0.58, 0.36), 0.05, 0.38)
    dark = material("SHG Benchmark | Basalt", (0.025, 0.03, 0.04), 0.25, 0.55)

    bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -1))
    bpy.context.object.name = "BENCHMARK | Ground"
    bpy.context.object.data.materials.append(dark)

    for i in range(5):
        x = (i - 2) * 1.15
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.55, location=(x, 0, -0.1 + (i % 2) * 0.25))
        obj = bpy.context.object
        obj.name = f"BENCHMARK | Sphere {i + 1:02d}"
        obj.data.materials.append(red if i % 2 == 0 else bone)
        for polygon in obj.data.polygons:
            polygon.use_smooth = True

    bpy.ops.mesh.primitive_monkey_add(location=(0, 0.9, 0.0))
    bpy.context.object.name = "BENCHMARK | Suzanne"
    bpy.context.object.data.materials.append(bone)
    for polygon in bpy.context.object.data.polygons:
        polygon.use_smooth = True
    mod = bpy.context.object.modifiers.new("Benchmark subdivision", "SUBSURF")
    mod.levels = 2
    mod.render_levels = 2

    bpy.ops.object.light_add(type="AREA", location=(1, -3, 5))
    light = bpy.context.object
    light.name = "BENCHMARK | Key"
    light.data.energy = 950
    light.data.shape = "DISK"
    light.data.size = 5

    bpy.ops.object.camera_add(location=(4.8, -7.8, 3.2), rotation=(1.18, 0, 0.55))
    camera = bpy.context.object
    camera.name = "BENCHMARK | Camera"
    camera.data.lens = 50
    scene.camera = camera
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    return scene


def available_gpu_backends():
    prefs = bpy.context.preferences.addons.get("cycles")
    if prefs is None:
        return []
    cprefs = prefs.preferences
    found = []
    for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            cprefs.compute_device_type = backend
            cprefs.get_devices()
            devices = list(cprefs.devices)
            selected = []
            for device in devices:
                is_cpu = getattr(device, "type", "") == "CPU"
                if not is_cpu:
                    device.use = True
                    selected.append({
                        "name": getattr(device, "name", "unknown"),
                        "type": getattr(device, "type", "unknown"),
                        "id": getattr(device, "id", "unknown"),
                    })
            if selected:
                found.append({"backend": backend, "devices": selected})
        except Exception as exc:
            found.append({"backend": backend, "devices": [], "discovery_error": str(exc)})
    return found


def render_case(scene, output_dir: Path, label: str, device: str, backend: str | None = None):
    result = {
        "label": label,
        "device": device,
        "backend": backend,
        "status": "FAILED",
    }
    try:
        scene.cycles.device = device
        if backend:
            cprefs = bpy.context.preferences.addons["cycles"].preferences
            cprefs.compute_device_type = backend
            cprefs.get_devices()
            for item in cprefs.devices:
                item.use = getattr(item, "type", "") != "CPU"
        scene.render.filepath = str(output_dir / f"{label}.png")
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        elapsed = time.perf_counter() - start
        result.update({
            "status": "PASS",
            "elapsed_seconds": round(elapsed, 4),
            "output_png": scene.render.filepath,
            "output_bytes": Path(scene.render.filepath).stat().st_size,
        })
    except Exception as exc:
        result["error"] = str(exc)
        result["traceback"] = traceback.format_exc(limit=4)
    return result


def main():
    args = parse_args()
    if args.resolution < 64 or args.resolution > 2048:
        raise SystemExit("--resolution must be between 64 and 2048")
    if args.samples < 1 or args.samples > 4096:
        raise SystemExit("--samples must be between 1 and 4096")

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    scene = make_scene(args.resolution, args.samples)
    backends = available_gpu_backends()

    results = []
    results.append(render_case(scene, output_dir, "cpu_baseline", "CPU"))
    for item in backends:
        if item["devices"]:
            results.append(render_case(scene, output_dir, f"gpu_{item['backend'].lower()}", "GPU", item["backend"]))

    report = {
        "schema": "shg.blender-gpu-benchmark.r04",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "runtime": {
            "blender_version": bpy.app.version_string,
            "blender_build_hash": bpy.app.build_hash.decode("utf-8", "replace") if isinstance(bpy.app.build_hash, bytes) else str(bpy.app.build_hash),
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "resolution": [args.resolution, args.resolution],
            "samples": args.samples,
            "scene": "synthetic in-memory benchmark; no SHG project file loaded",
        },
        "gpu_backend_discovery": backends,
        "render_results": results,
        "safety": {
            "project_blend_opened": False,
            "project_blend_saved": False,
            "source_assets_modified": False,
            "git_operations": False,
            "driver_or_system_changes": False,
            "network_operations": False,
        },
        "interpretation": "GPU PASS means Blender completed this synthetic Cycles render on the selected backend. It does not certify all SHG scenes or guarantee game runtime performance.",
        "timeout_note": args.timeout_note,
    }
    report_path = output_dir / "SHG_BLENDER_GPU_BENCHMARK_R04.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"REPORT_PATH={report_path}")


if __name__ == "__main__":
    main()
