# SHG Greed R03 — Gallery of Fallen Kings Production Plan

**Status:** PROPOSED — IMPLEMENTATION NOT STARTED  
**Parent checkpoint:** R02.14 (protected; read-only)  
**Target runtime:** Blender 4.5.0 initially, subject to explicit version verification  
**Realm:** III — Greed / The Gilded Dominion  
**Budget target:** $0 additional spending  
**Execution workspace:** Persistent owner-controlled storage; Colab may be used only with checkpointed, restart-safe stages

## 1. Objective

Continue the Greed interior from the R02.14 Gallery of Fallen Kings lighting-correction checkpoint. Improve the gallery as a playable, navigable royal memorial space while preserving the approved exterior Vault Gate, approach, and existing scene revisions.

R03 is a new derived revision. No R02.14 file may be overwritten.

## 2. Production gates

### R03.0 — Source integrity and lighting baseline

**Inputs**
- Verified copy of R02.14 .blend.
- R02.14 lighting report and lighting test render.
- Recovered source builder/inspection scripts.

**Work**
- Recompute SHA-256 for all three R02.14 preservation artifacts.
- Open the copied scene in the pinned Blender version.
- Inspect collections, cameras, lights, render engine, color management, object bounds, and linked/packed resources.
- Capture a no-edit baseline render and compare it with the recorded R02.14 test.
- Confirm whether CUDA is available. Label CPU diagnostics explicitly; do not silently fall back.

**Outputs**
- New R03.0 source scene.
- Source-integrity report.
- Scene inventory and lighting baseline report.
- Baseline render and SHA-256 manifest.

**Gate:** No geometry or material changes until source integrity and the baseline scene are verified.

### R03.1 — Royal memorial hero assets

**Work**
- Inspect actual downloaded model files and manifests before import.
- Replace the four primitive statue blockouts only after suitable hero assets are selected and tested.
- Two downloaded statue models do not automatically satisfy four unique memorials. Use distinct approved assets, deliberate sculptural variants, or retain clearly labelled blockouts until adequate assets are available.
- Preserve the three architectural relic pedestals. Treat treasure chest and ornate mirror as separate relic props, not automatic pedestal replacements.
- Confirm scale, orientation, origin, bounds, normals, materials, texture paths, and object hierarchy.

**Outputs**
- New hero-asset collection with clear naming.
- Import/transform report.
- Asset license and checksum manifest.
- Updated scene and review renders.

**Gate:** Owner visual review of statue identity, silhouette, scale, and placement.

### R03.2 — Architectural dressing and PBR

**Work**
- Add recessed memorial alcoves, wall depth, broken plinth steps, debris, and architectural transitions.
- Improve wall, ceiling, rib, arch, and trim materials using only verified texture maps.
- Confirm UVs/coordinates, color space, normal-map interpretation, roughness/metallic connections, and texture packing or relative-path portability.
- Preserve black basalt as the dominant material and use gold as restrained architectural emphasis.
- Keep a continuous, readable player route through the gallery.

**Outputs**
- Material validation report.
- Geometry and collision/navigation audit.
- Updated scene and controlled preview renders.

**Gate:** No unresolved missing textures, material links, or player-blocking geometry.

### R03.3 — Atmosphere, performance, and acceptance

**Work**
- Add restrained volumetric haze only after lighting and material values are stable.
- Produce at least three review angles: entrance threshold, central nave, and rear relic close-up.
- Run scene integrity checks, object/bounds checks, missing-resource checks, and render-device verification.
- Record tool versions, render settings, input hashes, output hashes, logs, and exit status.
- Evaluate performance in the target game runtime only after an approved export/integration package exists.

**Outputs**
- Final review renders.
- Render and scene validation reports.
- SHA-256 manifest.
- R03.3 acceptance package.

**Gate:** Project-owner visual acceptance must be explicit. Technical PASS does not imply creative acceptance. No advancement to the next Greed landmark until the Gallery gate is accepted.

## 3. Technical implementation requirements

- Use a shared Blender executable resolver and report the exact executable/version.
- Keep all `bpy` operations inside Blender's embedded Python process.
- Avoid host-side `import bpy` in ordinary Colab Python.
- Use explicit CLI arguments for source, output, report, render, and device policy.
- Write each output to a new versioned path; never mutate a prior checkpoint in place.
- Use atomic writes where practical; validate the saved file before marking a stage complete.
- Keep scripts, logs, and manifests in persistent storage, not ephemeral `/content/` alone.
- Bound archive scanning, image decoding, memory use, and download concurrency.
- Use safe archive extraction and verify file size/hash before importing.
- Validate all Principled BSDF node links and texture image references, not merely filenames or JPG presence.
- Treat Poly Haven/AmbientCG manifests as claims to verify against actual files and current license terms.
- CUDA production renders require positive device discovery and render evidence. CPU diagnostics must be separately identified.
- Keep CI syntax tests separate from Blender execution tests. A Python compile pass is not Blender runtime validation.

## 4. Proposed source layout

This layout is additive and should be reconciled with existing repository conventions before source files are moved.

```text
assets/blender/source/greed/
  README.md
  scenes/
    checkpoint-index.json
  manifests/
  evidence/
  renders/
scripts/blender/greed/
  setup/
  inventory/
  builders/
  materials/
  validation/
docs/
  SHG-GREED-RECONSTRUCTION-AUDIT-R01.md
  SHG-GREED-R03-PRODUCTION-PLAN-R01.md
```

Large binary scenes and renders should remain in the existing persistent artifact store until repository size and Git LFS quotas are checked. The checkpoint index may live in Git while pointing to external artifact paths and recording exact hashes.

## 5. Explicit non-goals

- Do not rebuild the Greed exterior from scratch.
- Do not overwrite or rename R02.14.
- Do not claim the downloaded models or PBR packs are integrated until verified in the scene.
- Do not mark visual acceptance PASS without the project owner's explicit decision.
- Do not merge to `main`, deploy, publish, or incur paid costs as part of this plan.
- Do not alter the seven-realm order or Greed's identity as Realm III.

**Current status: R03 PLAN DOCUMENTED — IMPLEMENTATION BLOCKED PENDING SOURCE RECOVERY AND R02.14 INTEGRITY CHECK.**
