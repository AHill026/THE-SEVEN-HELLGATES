# Main Branch Inventory — Realistic Realm Development R01

**Repository:** `AHill026/THE-SEVEN-HELLGATES`  
**Inspected ref:** `main`  
**Commit:** `e8558fa6e2052c0ca5a65b02ecb31d040d20d065`  
**Branch created:** `shg/realistic-realm-renderer-r01-20261226`  
**Inventory basis:** GitHub recursive tree response, `truncated=false`.

## Repository structure observed

- Root legacy JavaScript/HTML game files, including `index.html`, `CreateEnviourment()`, `Textures.js`, `The hollow king.js`, `Gluttony.JS`, `Lustboss.Js`, `Hellgates.js`, and combat/armor/audio scripts.
- `assets/blender/source/limbo/LIMBO_MASTER(6).blend` (1,625,520 bytes; Git blob `865f672f12173714ee63497494d3aaaca8c87b84`).
- `tools/blender/greed/render_greed_r01.py` (914 bytes; existing render camera script).
- `SHG-MOBILE-001-R0.6.zip` (19,735 bytes) and other historical archives.
- `experiments/limbo-mini-prototype/` with Godot project, scene, and script.
- `supabase/` scaffolding.
- `.github/workflows/` including Godot R0.6 runtime validation and other SHG workflows.
- `docs/` architecture, GPU infrastructure, and repository reconciliation records.

## Architecture finding

The visible root does not contain `package.json`, `vite.config.*`, or a root `project.godot`. The repository therefore does not establish a conventional React/Vite root or an unpacked Godot project at root. Existing source indicates a legacy Three.js browser game and a packaged Godot R0.6 candidate. Do not assume a single runtime until the project owner selects and the archive is extracted/inventoried.

The root `index.html` currently appears to be a Field Terminal interface, not the game's canonical Three.js runtime entry point. A separate `ai_studio_code.html` includes Three.js r128 from a CDN and appears to be a reveal-trailer page, not necessarily the main game runtime.

## Observed environment code

- `Textures.js` imports Three.js as an ES module and creates an armor texture/material.
- `CreateEnviourment()` contains Limbo and Gluttony presentation code, with procedural meshes, lights, and environment update logic. Its source includes imports from `./environments/limbo.js`, `./environments/gluttony.js`, and `./hellgates.js`; those import targets were not present in the recursive tree.
- The current Gluttony code uses primitive geometry, standard materials, red/purple point lights, embers, and animated flesh-growth meshes. Existing Gluttony identity/assets must be preserved; this new module does not replace them.
- The existing Greed Blender render script creates four camera views and writes to a hard-coded workspace path. It was not modified.
- The repository tree includes no verified root dependency manifest; runtime dependency/version resolution is outstanding.

## Protected inputs and non-modification

This R01 feature commit adds only files under `experiments/realistic-realm-environments/`. No existing file is updated or deleted. Existing Blender files, GLB files, archives, game source, and protected checkpoints remain unchanged by this commit.

## Outstanding verification

- No repository checkout/build/test was run in this chat.
- No browser runtime or actual game launch was performed.
- No GLB assets were available in the inspected root tree for the new realm manifest.
- No real GPU/Blender execution was performed.
- The R0.6 ZIP internal file tree has not been extracted here.
- Runtime selection and integration remain pending.
