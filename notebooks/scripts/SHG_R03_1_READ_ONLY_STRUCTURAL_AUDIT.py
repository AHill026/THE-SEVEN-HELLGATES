#!/usr/bin/env python3
"""
SHG R03.1 — Read-only Gluttony structural and animation audit.
Designed for Google Colab with Google Drive mounted and Blender installed.
CPU only: does not render, use CUDA, or modify source .blend files.

Expected source files:
  SHG_GLUTTONY_004_TENTACLE_HIERARCHY_REPAIR_R01.blend
  SHG_GLUTTONY_004_TENTACLE_MOTION_R02.blend

The script searches mounted MyDrive and Shared drives by filename. If either file is absent,
it writes a diagnostic report and stops without modifying any project.
"""

from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

DRIVE_ROOTS = [Path("/content/drive/MyDrive"), Path("/content/drive/Shareddrives")]
OUTPUT_ROOT = DRIVE_ROOTS[0] / "SHG_GPU_Evidence" / "SHG_GLUTTONY_004_ANIMATION_VALIDATION"
TARGETS = {
    "R01": "SHG_GLUTTONY_004_TENTACLE_HIERARCHY_REPAIR_R01.blend",
    "R02": "SHG_GLUTTONY_004_TENTACLE_MOTION_R02.blend",
}
FRAMES = (1, 36, 72)

def locate_project(filename):
    matches = []
    for root in DRIVE_ROOTS:
        if root.is_dir():
            matches.extend(p for p in root.rglob(filename) if p.is_file())
    matches = list(dict.fromkeys(matches))
    if len(matches) > 1:
        raise RuntimeError(
            f"Multiple copies found for {filename}: " +
            "; ".join(str(p) for p in matches)
        )
    return matches[0] if matches else None

def main():
    available_roots = [str(root) for root in DRIVE_ROOTS if root.is_dir()]
    if not available_roots:
        raise RuntimeError(
            "Google Drive is not mounted. Mount Drive in Colab, then rerun."
        )

    blender = shutil.which("blender")
    if not blender:
        raise RuntimeError(
            "Blender executable not found. Install Blender in this Colab runtime first."
        )

    print("Blender executable:", blender)
    print(subprocess.run(
        [blender, "--version"], capture_output=True, text=True, check=True
    ).stdout.splitlines()[0])

    projects = {k: locate_project(v) for k, v in TARGETS.items()}
    missing = [f"{k}: {TARGETS[k]}" for k, p in projects.items() if p is None]

    if missing:
        diagnostic = {
            "audit": "SHG_R03_READ_ONLY_STRUCTURAL_AUDIT",
            "status": "BLOCKED_SOURCE_FILES_NOT_FOUND",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "search_roots": available_roots,
            "missing_projects": missing,
            "found_projects": {
                k: str(p) for k, p in projects.items() if p is not None
            },
            "source_files_modified": False,
        }
        print(json.dumps(diagnostic, indent=2))
        print(
            "\nSTOP: Required .blend files are not present in mounted MyDrive. "
            "Check Shared with me, Shared Drives, or the Google account used by Colab."
        )
        return

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = OUTPUT_ROOT / f"SHG_R03_STRUCTURAL_AUDIT_{stamp}"
    out_dir.mkdir(parents=False, exist_ok=False)

    blender_script = out_dir / "audit_inside_blender.py"
    blender_script.write_text(BLENDER_AUDIT, encoding="utf-8")

    source_provenance = {}
    for revision, project in projects.items():
        digest = hashlib.sha256()
        with project.open("rb") as source_file:
            for chunk in iter(lambda: source_file.read(1024 * 1024), b""):
                digest.update(chunk)
        source_provenance[revision] = {
            "path": str(project),
            "size_bytes": project.stat().st_size,
            "sha256": digest.hexdigest(),
        }

    reports = {}
    for revision, project in projects.items():
        report_path = out_dir / f"{revision}_STRUCTURAL_AUDIT.json"
        command = [
            blender, "--background", str(project),
            "--python", str(blender_script),
            "--", revision, str(report_path)
        ]
        print(f"\n========== AUDITING {revision} ==========")
        run = subprocess.run(command, capture_output=True, text=True)
        print(run.stdout[-6000:])
        if run.returncode != 0 or not report_path.is_file():
            print(run.stderr[-6000:])
            raise RuntimeError(f"{revision} audit failed; see output above.")
        reports[revision] = json.loads(report_path.read_text(encoding="utf-8"))

    summary = {
        "audit": "SHG_R03_READ_ONLY_STRUCTURAL_AUDIT",
        "status": "COMPLETE",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "blender_version": subprocess.run(
            [blender, "--version"], capture_output=True, text=True
        ).stdout.splitlines()[0],
        "source_files_modified": False,
        "source_provenance": source_provenance,
        "revisions": {
            k: {
                "tentacle_root_count": v["tentacle_root_count"],
                "nodule_count": v["nodule_count"],
                "parented_nodule_count": v["parented_nodule_count"],
                "unparented_nodule_count": v["unparented_nodule_count"],
                "roots_moved_at_36": v["roots_moved_at_36"],
                "roots_returned_at_72": v["roots_returned_at_72"],
                "roots_with_local_mesh_deformation_at_36": v[
                    "roots_with_local_mesh_deformation_at_36"
                ],
            } for k, v in reports.items()
        },
        "evidence_directory": str(out_dir),
    }
    (out_dir / "SHG_R03_SUMMARY.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print("\n========== SHG R03 SUMMARY ==========")
    print(json.dumps(summary, indent=2))
    print("\nSHG_R03_AUDIT_COMPLETE=PASS")

BLENDER_AUDIT = r'''
import bpy, json, sys
from mathutils import Vector
from datetime import datetime, timezone

args = sys.argv[sys.argv.index("--") + 1:]
revision, output_file = args[0], args[1]
scene = bpy.context.scene
frames = (1, 36, 72)
objects = list(bpy.data.objects)

def is_nodule(o):
    return "nodule" in o.name.lower()

def is_tentacle(o):
    return "tentacle" in o.name.lower() and not is_nodule(o)

def transform(o, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    m = o.matrix_world.copy()
    return {
        "location": list(m.translation),
        "rotation": list(m.to_euler()),
        "scale": list(m.to_scale())
    }

def local_mesh_vertices(o, frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    evaluated = o.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        return [tuple(v.co) for v in mesh.vertices]
    finally:
        evaluated.to_mesh_clear()

def vec_distance(a, b):
    return (Vector(a) - Vector(b)).length

roots = [o for o in objects if is_tentacle(o)]
nodules = [o for o in objects if is_nodule(o)]
root_results = []
for obj in roots:
    states = {str(f): transform(obj, f) for f in frames}
    moved = (
        vec_distance(states["1"]["location"], states["36"]["location"]) > 1e-5
        or any(abs(a-b) > 1e-5 for a,b in zip(
            states["1"]["rotation"], states["36"]["rotation"]))
    )
    returned = (
        vec_distance(states["1"]["location"], states["72"]["location"]) < 1e-4
        and all(abs(a-b) < 1e-4 for a,b in zip(
            states["1"]["rotation"], states["72"]["rotation"]))
    )
    mesh1 = local_mesh_vertices(obj, 1)
    mesh36 = local_mesh_vertices(obj, 36)
    mesh_deformed = (
        len(mesh1) == len(mesh36)
        and any(vec_distance(a, b) > 1e-6 for a,b in zip(mesh1, mesh36))
    )
    root_results.append({
        "name": obj.name,
        "parent": obj.parent.name if obj.parent else None,
        "moved_at_36": moved,
        "returned_at_72": returned,
        "local_mesh_deformed_at_36": mesh_deformed,
        "vertex_count_frame_1": len(mesh1),
        "vertex_count_frame_36": len(mesh36)
    })

report = {
    "revision": revision,
    "project": bpy.data.filepath,
    "blender_version": bpy.app.version_string,
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "object_count": len(objects),
    "tentacle_root_count": len(roots),
    "nodule_count": len(nodules),
    "parented_nodule_count": sum(1 for o in nodules if o.parent is not None),
    "unparented_nodule_count": sum(1 for o in nodules if o.parent is None),
    "roots_moved_at_36": sum(x["moved_at_36"] for x in root_results),
    "roots_returned_at_72": sum(x["returned_at_72"] for x in root_results),
    "roots_with_local_mesh_deformation_at_36": sum(
        x["local_mesh_deformed_at_36"] for x in root_results
    ),
    "root_details": root_results,
    "source_file_modified": False
}
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("AUDIT_REPORT_SAVED:", output_file)
print("ROOTS:", report["tentacle_root_count"])
print("NODULES:", report["nodule_count"])
print("PARENTED NODULES:", report["parented_nodule_count"])
print("UNPARENTED NODULES:", report["unparented_nodule_count"])
print("ROOTS MOVED AT 36:", report["roots_moved_at_36"])
print("ROOTS RETURNED AT 72:", report["roots_returned_at_72"])
print("ROOTS WITH LOCAL MESH DEFORMATION:", report[
    "roots_with_local_mesh_deformation_at_36"])
'''

if __name__ == "__main__":
    main()
