# SHG R0.6 Repository Inventory and Reconciliation — R01

**Status:** Preliminary inventory completed; archive runtime validation evidence located  
**Inventory branch:** `shg/world-character-boss-ecosystem-r01`  
**Compared branch:** `shg/mobile-r06-development`  
**Repository:** `AHill026/THE-SEVEN-HELLGATES`

## 1. Scope and evidence

The feature-branch Git tree was retrieved recursively at commit:

`73361b2a89eee18b1a00251e0c362f910c3ab563`

GitHub returned 59 tree entries with `truncated=false`. The inventory includes the two SHG architecture documents added on this branch.

The archive `SHG-MOBILE-001-R0.6.zip` is present in both the inventory branch and `shg/mobile-r06-development`. Its Git blob SHA is identical on both branches:

`daae81064007da5f568a55a7740a64375833d467`

This proves the two branch entries reference the same Git blob. It does not independently establish the archive's SHA-256.

## 2. R0.6 runtime validation evidence

The repository's workflow `.github/workflows/shg-godot-r06-runtime.yml` specifies:
- Expected archive SHA-256: `cbf78e5a9bc520d837af5b5d6f8cb9f475d0aacb70d2fbb7a22c8083e0886686`.
- Godot 4.3 stable.
- Archive extraction.
- Headless editor import and script parse.
- Headless launch of the configured main scene.
- Preservation of import/runtime logs as a workflow artifact.

Recorded workflow run:
- Run ID: `49195647952`
- Name: `SHG Godot 4.3 R0.6 Runtime Validation`
- Status: `completed`
- Conclusion: `success`

The recorded job steps all completed successfully, including:
- Verify R0.6 source package.
- Download Godot 4.3 stable.
- Extract R0.6 project.
- Import project and parse scripts.
- Launch configured main scene headlessly.
- Preserve runtime logs.

**Evidence interpretation:** This is positive CI evidence that the R0.6 archive passed the workflow's checksum, import/parse, and headless main-scene launch steps on the recorded run. It is not evidence of physical-device testing, mobile export validation, frame-rate/performance acceptance, full gameplay coverage, or visual QA.

## 3. Other observed repository content

The visible tree contains:
- Existing JavaScript/HTML prototype and gameplay files at repository root.
- Audio assets and boss-related media.
- `prototypes/SHG-MOBILE-001-R0.5.1.tar.gz`.
- `SHG-MOBILE-001-R0.6.zip`.
- Two dated project ZIP archives from November 2026.
- Supabase scaffolding.
- Existing R0.6 Godot validation workflow.
- The two R01 architecture documents.

No root-level `project.godot` or unpacked Godot scene/script tree was visible in this Git tree. The R0.6 Godot project is packaged inside its ZIP according to the workflow's extraction path; its internal file inventory has not yet been extracted in this review.

## 4. Integration implications

1. Treat the R0.6 ZIP as an existing candidate Godot baseline, not as a new project to recreate.
2. Preserve the archive and all R01–R06 protected baselines.
3. Before adding runtime files, extract and inventory the archive, record its SHA-256, list all internal paths, and map existing scenes/scripts/resources to the shared architecture contracts.
4. Compare the R0.6 archive against the two dated ZIP archives and R0.5.1 only if the Project Lead identifies those archives as relevant predecessors or sources of missing work.
5. Reuse or adapt existing implementations where technically sound; do not create parallel systems merely to match proposed names in the architecture documents.
6. Keep world, character, boss, and ecosystem work on the isolated R01 feature branch.

## 5. Outstanding validation

Not yet established by this inventory:
- Internal R0.6 file manifest and per-file hashes.
- Exact scene/script/resource inventory inside the ZIP.
- Godot project autoloads, input map, rendering settings, and configured main scene.
- Mobile export templates and Android/iOS export success.
- Physical-device controls, performance, thermal behavior, and long-session stability.
- Gameplay acceptance for world traversal, boss phases, enemy AI, ecosystem spawning, progression, and save/load.
- Visual QA against approved R01–R06 references.
- Whether the R0.6 archive is the user's latest authoritative working ZIP.

## 6. Change authority

This document records observed repository evidence and defines the next reconciliation step. It does not authorize merging, deployment, publication, spending, or modification of protected baselines.
