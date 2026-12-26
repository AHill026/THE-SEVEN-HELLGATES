# SHG Greed R02.14 — recovered cell transcription

## Provenance and status

- **Artifact type:** verbatim code transcription supplied by the project owner from a Gemini/Grok image-reading workflow.
- **Notebook cell number:** not visible in the supplied transcription.
- **Revision label in code:** R02.14 final vault gate composition.
- **Original notebook file:** not attached or independently inspected in this recovery step.
- **Execution status:** not established by this transcription. No execution output or successful-run evidence was supplied.
- **Render status:** this code does not invoke a render operation.
- **Visual acceptance:** the code itself writes `visual_acceptance: PENDING`.

The Python file in this directory preserves the supplied transcription. It is not represented as a recovered original notebook file, a verified execution artifact, or proof that the described output files exist.

## Checkpoint reconciliation required

This cell writes `SHG_GREED_RECONSTRUCTION_R02_14.blend` and `SHG_GREED_R02_14_COMPOSITION_REPORT.json`, with 64 Cycles samples and exposure 0.35. Previously reported checkpoint evidence refers to a lighting report named `SHG_GREED_R02_14_LIGHTING_REPORT.json` and a 12-sample test render. These records may represent separate stages or conflicting versions. Do not collapse them into a single verified execution history until the original notebook, files, and hashes are compared.

## Static review notes

1. `assert not OUTPUT.exists()` makes the cell fail if the R02.14 output already exists; it does not update an existing R02.14 scene.
2. The cell loads R02.12 and saves to a separate output path; it does not save over R02.12.
3. Material mismatches are warnings only; they do not stop execution.
4. CUDA absence raises an error; there is no CPU fallback.
5. The cell configures a camera and lights but does not call `bpy.ops.render.render`.
6. The JSON report is written after the .blend save. A report-write failure could therefore leave a saved scene without its corresponding report.
7. Static transcription review does not prove that the source scene, output scene, CUDA device, or report existed in the original Colab runtime.
