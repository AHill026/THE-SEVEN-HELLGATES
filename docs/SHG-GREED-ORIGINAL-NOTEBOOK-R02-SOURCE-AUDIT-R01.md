# Greed Original Notebook Source Audit — R02.13–R02.14

**Status:** SOURCE REVIEW COMPLETED; R02.14 EXECUTION UNVERIFIED  
**Review date:** 2026-12-26  
**Repository:** `AHill026/THE-SEVEN-HELLGATES`  
**Original notebook:** `assets/blender/source/greed/Untitled9.ipynb`  
**Notebook Git blob SHA:** `263f5954dabb4a88c9b87e6887202f635393fe16`  
**Notebook size:** 18,873,043 bytes

## 1. Scope and method

The original notebook was fetched from the repository's `main` branch and parsed as JSON. The review covered notebook structure and cells 117–120, including their embedded outputs. This is a source/artifact review of the committed notebook, not a fresh execution of the notebook or an independent inspection of its original Google Drive files.

## 2. Notebook structure

- Jupyter notebook format 4, minor version 0.
- 121 total cells; all 121 are code cells.
- 0 Markdown cells.
- 145 embedded output entries across the notebook.
- Only 2 cells have non-null `execution_count` values.
- Colab metadata identifies GPU accelerator and T4 GPU type.

Execution counts are incomplete. Embedded outputs must be assessed individually; the notebook's presence and parseability do not prove every cell ran.

## 3. Cell 117 — R02.13 Gallery build

Cell 117 contains the original R02.13 builder source. It:
- Uses R02.12 as its source scene.
- Writes a separate R02.13 scene and Gallery report.
- Preserves the Warden's Vault placeholder but hides it in the new revision.
- Creates the `R02.13 | Gallery of Fallen Kings` collection.
- Builds the hall shell, floor, entrance and pointed arch, ceiling ribs, four statue blockouts, three relic pedestals, scattered gold fragments, interior lights, and a dedicated interior camera.

The embedded output reports:
- Blender exit code: 0.
- Status: `GALLERY_ARCHITECTURE_BLOCKOUT_COMPLETE_VISUAL_REVIEW_PENDING`.
- New collection object count: 111.
- R02.13 output scene size: 10,385,886 bytes.
- Reported R02.13 scene SHA-256: `93c469d988478e22f567aa42715c6131307fa1c61457d4ee4319c1edfb3c6a95`.
- Visual acceptance: PENDING.
- Statues are explicitly not final assets.

These are embedded notebook outputs and are not independently revalidated against Drive files in this review.

## 4. Cell 118 — R02.13 interior render

Cell 118 contains the render script. It uses Cycles CPU at 32 samples and 1280×720.

Its embedded output reports:
- Blender exit code: 0.
- `RENDER_COMPLETE`.
- Render size: 838,632 bytes.
- Reported render SHA-256: `0cb105da857bef54c1483ee14a6b97fcef25ec82a11629a51d9995473e2ad76e`.

This supports a recorded successful render in the notebook output. It does not independently prove the PNG currently exists in Drive or matches that digest.

## 5. Cell 119 — R02.13 diagnostic review

Cell 119 contains image-pixel diagnostics and a read-only Blender scene audit. Embedded output reports:
- Image dimensions: 1280×720.
- Mean pixel brightness: approximately 5.49975.
- Maximum pixel brightness: approximately 14.3333.
- Pixels above brightness 20: 0 of 921,600.
- Saved scene camera: `R02.13 | Gallery Interior Camera`.
- Render engine: Cycles.
- Exposure: 0.5.
- Gallery collection objects: 111.
- Three dedicated R02.13 interior point lights at 480W, 480W, and 260W.

The diagnostics substantiate that the recorded R02.13 interior render was extremely dark and explain the subsequent lighting correction. No visual acceptance is implied.

## 6. Cell 120 — original R02.14 lighting-correction source

Cell 120 is the R02.14 source cell in the original notebook. It starts from the R02.13 scene and defines a distinct lighting-correction revision:
- West and East Failing Amber Lights: 480W → 2,200W each.
- Distant Relic Glow: 260W → 1,200W.
- Adds a central 1,800W amber point fill at (300, 305, 55).
- Raises exposure to 1.0.
- Saves a separate R02.14 scene.
- Attempts a 640×360, 12-sample Cycles CPU test render.
- Writes `SHG_GREED_R02_14_LIGHTING_REPORT.json`.

**Execution status:** Cell 120 has a null execution count and no embedded outputs. Its source is recovered from the original notebook, but successful execution, output scene creation, report creation, and test-render creation are NOT VERIFIED by this notebook cell's output.

## 7. Discrepancy with the previously committed R02.14 transcription

The previously committed file:

`assets/blender/source/greed/recovered-transcriptions/SHG_GREED_R02_14_FINAL_VAULT_GATE_COMPOSITION_TRANSCRIPTION_NOT_EXECUTION_VERIFIED.py`

describes a different R02.14 operation: a final vault-gate presentation composition with a new camera and three area lights, CUDA configuration, 64 samples, and a composition report. It does not match original notebook cell 120, which modifies the R02.13 interior lights, adds a central amber fill, uses CPU at 12 samples, and writes the lighting report/test render.

Both records should be retained with distinct provenance labels. The recovered-transcription file must not be represented as the source of original notebook cell 120. The difference could reflect a separate later/alternate operation or another source version; the available evidence does not resolve that history.

## 8. Historical artifacts requiring comparison

Previously reported R02.14 artifacts include:
- Scene SHA-256: `9b52f0eecfe7c398585a4c9348570f76486e224c379585754a583a854303cb13`.
- Lighting report SHA-256: `bd518aae004f916f457ba19b1ccc319901775242d334dddbbea93c8b72e8685b`.
- Test render SHA-256: `7c14465b7b212fd42cd4da5853c3a46859b1f174f00b356a4ef57540a4996a56`.

These historical digests have not been independently rechecked in this review. The reported artifacts must be compared with the output paths and content defined in cell 120 before attributing them to that cell.

## 9. Findings and next actions

1. Original notebook source is present on `main` and parses as valid notebook JSON.
2. Cells 117–119 contain embedded outputs supporting a recorded R02.13 build, render, and diagnostic review.
3. Cell 119 records a severely underexposed interior render.
4. Cell 120 is the original notebook's R02.14 lighting-correction source, but its execution is not established by embedded output.
5. The previously committed R02.14 gate-composition transcription is a different operation and must remain separately identified.
6. Recover and hash the R02.14 scene, lighting report, and test render from the original Drive workspace, if available.
7. Compare those artifacts against cell 120's declared paths and the historical digests above.
8. Keep visual acceptance and technical acceptance distinct. No new acceptance is granted by this audit.

**No Blender assets, notebook cells, existing source files, or historical evidence were modified by this audit.**