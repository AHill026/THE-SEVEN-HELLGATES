# SHG Asset Pipeline Standard — R01

**Status:** Working standard for the isolated `shg-gluttony-rebuild-r01` branch  
**Applies to:** Reconstructed and validated 3D assets for THE SEVEN HELLGATES  
**Budget constraint:** $0 additional spend; prefer existing free tools and compute  
**Authority:** Project Lead approval remains required for scope changes, implementation gates, protected baselines, deployment, and release.

## 1. Purpose

Use one repeatable, evidence-led workflow for each realm's major 3D assets. Keep source assets, reconstruction work, validation scripts, renders, and reports separate. A successful render is not, by itself, proof of correct geometry, rigging, animation, or game-runtime readiness.

## 2. Required boundaries

- Never overwrite or edit an original/protected `.blend`, source archive, or historical evidence file during an audit.
- Perform reconstruction in a new, revisioned working copy and a dedicated feature branch.
- Never write to `main`, deploy, merge, change permissions, or cross a project gate without explicit authorization.
- Every audit must state whether it is read-only or mutating, identify its exact inputs and outputs, and stop if required source files are missing or ambiguous.
- Never label an audit PASS unless its stated assertions actually ran and passed. Use `BLOCKED`, `FAIL`, or `NOT RUN` as appropriate.
- Preserve provenance: record source path, file size, SHA-256 where practical, Blender version, render engine/device, script revision, timestamp, and output paths.
- Do not treat image references or rendered previews as editable source assets.

## 3. Standard directory layout

Use this layout for each asset workstream. Create only the directories needed for an approved workstream; do not bulk-create or populate all seven realms without approval.

```text
SHG_<REALM>_<ASSET>_<WORKSTREAM>/
  README.md
  manifest.json
  references/       # approved visual references; never treated as source .blend
  source/           # read-only copies or pointers to original source
  working/          # revisioned reconstruction/repair .blend files
  scripts/          # deterministic Blender Python scripts
  renders/          # preview and validation renders
  evidence/
    inventories/
    geometry/
    hierarchy/
    animation/
    render_comparisons/
  exports/          # explicitly approved runtime exports only
```

For the current Gluttony effort, keep the existing independent workstream name:
`SHG_GLUTTONY_REBUILD_R01`.

## 4. Revision and file naming

- Workstream: `SHG_<REALM>_<ASSET>_<PURPOSE>_R##`
- Blender project: `SHG_<REALM>_<ASSET>_R##.blend`
- Script: `SHG_<REALM>_<TEST_OR_TASK>_R##.py`
- Evidence: `SHG_<REALM>_<TEST_OR_TASK>_R##.json`
- Render: `<REVISION>_FRAME_<NNN>.png`
- Never reuse a revision number for materially different content.
- Never overwrite evidence. Write a new timestamped or revisioned output directory.

## 5. Required validation sequence

Run only the checks relevant to the asset, and keep each result independently reportable.

1. **Inventory and provenance** — expected files, object counts, names, dimensions, hashes, Blender version.
2. **Geometry** — mesh validity, transforms, normals, intersections/clearances where meaningful, evaluated geometry.
3. **Hierarchy and attachment** — parent relationships, constraints, weights, attachment transforms, expected child counts.
4. **Animation** — frame samples, world transforms, local mesh deformation, timing, return/rest-state checks.
5. **Visual comparison** — fixed camera, resolution, color management, lighting, matched render settings, image-difference metrics.
6. **Runtime/export readiness** — only after separate authorization; validate target engine, scale, materials, rig, animation clips, collision and performance.

A result at one stage does not imply later stages passed. In particular:
- F-curves do not prove evaluated motion.
- Root movement does not prove organic mesh deformation.
- Parent assignment does not alone prove visually correct attachment.
- Matching first/last frames does not prove intermediate animation quality.
- A successful Blender render does not prove Godot compatibility.

## 6. Compute policy

- Use CPU for inventory, static geometry checks, hierarchy checks, script generation, and most structural audits.
- Use free GPU availability for expensive render/compute tasks only when available.
- Do not buy compute units or upgrade subscriptions for this pipeline.
- Record actual runtime/device used; do not infer GPU availability from prior sessions.
- A runtime reset may remove installed Blender binaries and temporary files. Keep scripts and evidence in GitHub/Drive, not only in ephemeral runtime storage.

## 7. Audit report minimum schema

Every JSON report should include:
- audit name and revision;
- status and timestamp (UTC);
- source project path(s), file sizes, and hashes where practical;
- Blender version and execution device;
- exact frames/settings inspected;
- counts and measured results;
- explicit limitations and checks not performed;
- output paths;
- `source_files_modified: false` for read-only audits.

## 8. Gate and approval model

- **Read-only audit:** may inspect approved inputs and write new evidence to a dedicated output location.
- **Reconstruction/repair:** requires explicit approval of the target workstream, source, and output path. Must save to a new file.
- **Runtime export/deployment/merge:** requires separate explicit approval and must respect protected baselines and project gates.
- If scope, source identity, or destination is uncertain, stop and ask before writing.

## 9. Current Gluttony implementation notes

The R03 script at `notebooks/scripts/SHG_R03_READ_ONLY_STRUCTURAL_AUDIT.py` is a CPU-only read-only audit. It searches mounted MyDrive for the R01/R02 projects and stops if they are absent. It does not reconstruct or repair anything. The current Colab runtime reported Blender 4.0.2, while historical comparison renders reported Blender 4.5.0; record this version difference and avoid treating results across versions as perfectly equivalent.

## 10. Adoption

This document is the proposed common working standard for future SHG asset workstreams. Apply it incrementally when each workstream is explicitly opened. It does not authorize opening all seven realms, changing protected assets, or implementing/deploying game content.
