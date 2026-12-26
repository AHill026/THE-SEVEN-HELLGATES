# SHG GPU Asset Pipeline R0.1

Status: isolated development specification; no paid resources or deployment.
Target: Kaggle free notebook with NVIDIA Tesla T4; Godot 4.3 R0.7 integration.
Repository branch: `shg/rebuild-upgrade-r07`

## Purpose and boundary

Use the T4 for offline asset production and processing: Blender Cycles GPU rendering, texture baking where supported, batch image/texture processing, mesh inspection, and automated GLB export validation. Godot remains the runtime and uses the GPU available on the player's device. A Kaggle T4 is not remotely attached to an iPhone or the Godot runtime.

## Pipeline

1. Start a Kaggle notebook with GPU accelerator enabled. Verify `nvidia-smi`, CUDA visibility, GPU model, and available VRAM. Stop if no NVIDIA device is visible.
2. Install or locate a pinned Blender build and record its version. Configure Cycles to CUDA, enumerate devices, and fail closed if the T4 is not selected.
3. Process only approved, licensed source assets. Preserve original files; write generated output to a separate staging directory.
4. Export GLB with explicit scale, transforms, material settings, texture embedding, and animation options.
5. Validate GLB structure, file size, texture dimensions, mesh counts, material slots, skeleton/animation presence where expected, and external references.
6. Generate SHA-256 checksums and a machine-readable manifest with source provenance, license, tool versions, settings, output paths, and validation results.
7. Import the staged GLB into Godot 4.3 on the R0.7 branch. Check import logs and run scene-level validation before any gameplay integration.

## Performance profiles

- Mobile: conservative triangle budgets, compressed textures, limited material complexity, baked lighting where suitable, and measured texture memory.
- Desktop: higher-quality optional LODs and textures, without changing canonical gameplay assets or identity.
- Keep a shared canonical asset plus explicit platform variants where necessary; never silently replace the canonical export.

## Guardrails

- $0 only: Kaggle free allocation and locally available open-source tools. No paid GPU, storage, or service is authorized.
- Do not assume Kaggle sessions persist. Export outputs and manifests before session shutdown.
- Never place credentials, API keys, private user data, or tokens in notebooks or Git.
- Do not upload generated assets directly to main or production.
- Preserve the three approved Azrael baseline source files byte-for-byte until their source-lineage conflict is resolved.
- Limbo production integration remains gated. This pipeline does not grant Gate 5 or production authorization.
- T4 CUDA rendering is an offline build task; Godot's mobile runtime renderer is tested separately on target hardware.

## Acceptance evidence

A successful pipeline run must retain: GPU detection output; Blender version and selected device; command/configuration record; GLB validator output; SHA-256 manifest; Godot import log; Godot headless runtime log; and source commit identifier. No stage may be marked passed without captured output.

## Current limitation

The R0.6 archive is present in the branch and a Godot 4.3 CI workflow exists. The archive contents have not yet been independently extracted in this session, and no GPU notebook execution or Godot runtime test has been performed. Therefore this document is a pipeline specification, not a claim of successful GPU integration.
