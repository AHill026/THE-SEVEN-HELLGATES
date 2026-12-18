# SHG R0.7 Baseline Inventory

## Repository
- Repository: `AHill026/THE-SEVEN-HELLGATES`
- Development base: `shg/mobile-r06-development`
- Base commit: `11c52e00fb1f3350f9630c49b13f0ccbc928d9d5`
- New isolated branch: `shg/rebuild-upgrade-r07`
- Protected branch: `main` (GitHub reports protected)

## Known R0.6 inputs
- `SHG-MOBILE-001-R0.6.zip`
- SHA-256 recorded by existing workflow: `cbf78e5a9bc520d837af5b5d6f8cb9f475d0aacb70d2fbb7a22c8083e0886686`
- Existing runtime workflow: `.github/workflows/shg-godot-r06-runtime.yml`
- Workflow target: Godot 4.3 stable, headless editor import and runtime launch.

## Existing legacy surface
- JavaScript/HTML prototypes and audio/media files.
- `seven_hellgates_limbo_prototype.html` contains duplicated and malformed code fragments.
- `experiments/limbo-mini-prototype/` is present on the Limbo prototype branch, not on the R0.6 base branch.
- Supabase scaffolding exists; no schema changes are part of this baseline.

## Integrity and verification limits
- The R0.6 archive hash is documented in the existing workflow, but the archive has not yet been extracted and independently rehashed in this workstream.
- Protected Azrael source files were not found at the previously queried React/Three.js paths on `main`, `ios-dev`, or `shg/mobile-r06-development`. This is not proof that equivalent files do not exist under other paths or inside the R0.6 archive.
- The separate uploaded review archive is not yet reconciled with the R0.6 package.
- No Godot import, runtime, mobile device, security, or cinematic tests have been executed as part of this inventory.

## Next evidence required
1. Extract R0.6 and generate file/hash manifests.
2. Inspect project.godot, scenes, scripts, resources, and asset references.
3. Locate approved Azrael baselines and compare exact hashes.
4. Reconcile the uploaded review archive with repository history.
5. Establish a clean R0.7 test baseline before implementation changes.
