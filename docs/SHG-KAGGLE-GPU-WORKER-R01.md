# SHG Kaggle GPU Worker R01 — Operational Plan

**Status:** Worker merged into `main`; real Kaggle execution NOT YET VERIFIED  
**Repository:** `AHill026/THE-SEVEN-HELLGATES`  
**Execution source:** `main`  
**Cost target:** $0 additional spending; Kaggle free accelerator availability and quotas apply  
**Execution model:** Owner-started Kaggle Notebook session  
**Control plane:** GitHub repository and Codespaces  
**No persistent worker:** Kaggle sessions are ephemeral, not a permanent GPU host.

## 1. Objective

Use Kaggle's free GPU notebook accelerator for bounded SHG compute tasks while keeping GitHub authoritative. The first task is to establish a truthful GPU capability record and a Blender Cycles GPU smoke test before running the full Greed render pipeline.

This design does not turn a Codespace into a GPU machine. Codespaces remains the editor/control environment; Kaggle supplies the GPU when the owner starts a notebook session.

## 2. Components

1. GitHub repository stores the notebook, source, documentation, and approved evidence.
2. Kaggle notebook clones the `main` branch as the source baseline.
3. Kaggle dataset input supplies the existing `shg-greed-source-bundle`.
4. Notebook probes NVIDIA hardware, inventories input files with SHA-256, and verifies the Blender executable.
5. Blender smoke test attempts CUDA, then OptiX, and explicitly rejects CPU fallback.
6. Evidence is written under `/kaggle/working/SHG_GPU_EVIDENCE_R01/` and packaged as `/kaggle/working/SHG_GPU_EVIDENCE_R01.zip`.
7. Owner downloads and reviews evidence before transferring it to a separate GitHub feature branch.

## 3. GitHub connection

Use Kaggle's built-in **File → Link to GitHub** flow to authorize Kaggle and open the merged notebook from `main`. If notebook edits are synced back to GitHub, target a separate feature branch and merge through a PR. This is separate from ChatGPT's existing GitHub connection.

The notebook clones the repository's `main` branch over HTTPS without credentials. It performs no Git write operation. No GitHub PAT or Kaggle API key is required for this first manual workflow.

Kaggle's built-in notebook-to-GitHub sync covers notebook source; it does not establish a persistent remote compute channel or automatically commit arbitrary render outputs. The notebook's own HTTPS clone is read-only; the separate Kaggle sync action may write notebook source to its selected branch, so do not target `main` for edits. Outputs are retrieved from the Kaggle notebook's Output panel and manually reviewed.

## 4. Hardware and version gates

- Require a real NVIDIA device exposed by `nvidia-smi`.
- Record GPU model and driver details.
- Require exact Blender version `5.3.1` for the current SHG Greed pipeline.
- Do not assume an apt-installed Blender version is compatible.
- Do not silently substitute Blender 5.3.0, 5.2.x, 4.5.x, or CPU rendering.
- If the exact binary is absent, record Blender as BLOCKED and stop before render validation.

The GPU probe and Blender version check are separate statuses. GPU detection does not prove Blender GPU rendering.

## 5. Security and governance

- Manual, owner-started notebook only; no self-hosted runner or always-on worker.
- No arbitrary shell command or external callback inputs.
- No secrets in notebook cells or repository.
- No automatic Git push or main-branch write.
- No automatic source asset overwrite.
- Preserve existing Greed R01–R05.1 checkpoints and all other approved realm assets.
- This workflow does not reuse or enable the previously blocked R07.1 remote GPU connector.
- No paid GPU provider or cloud resource is provisioned.

## 6. Execution sequence

1. Create/open Kaggle Python notebook.
2. Enable GPU accelerator and Internet.
3. Attach dataset `aaronhill027/shg-greed-source-bundle`.
4. Open the merged notebook from GitHub `main`; keep any edits on a separate feature branch.
5. Run notebook cells sequentially.
6. Inspect GPU detection, repository SHA, dataset inventory, and Blender version status.
7. If Blender 5.3.1 is available, run the GPU-only Cycles smoke render.
8. Download evidence ZIP; review before adding evidence to GitHub.

## 7. Acceptance

| Check | Required evidence |
|---|---|
| GPU available | `nvidia-smi.txt` with actual device and driver |
| Correct repository | branch and commit in `repository-state.json` |
| Source input | `dataset-inventory.json` with SHA-256 values |
| Exact Blender | `blender-status.json` reports 5.3.1 |
| GPU render | `gpu-smoke.log` and `gpu-smoke.png`, with non-CPU Cycles device |
| Evidence | `run-manifest.json` and ZIP |

A failure or missing condition remains BLOCKED; it is not converted into a pass by CPU fallback.

## 8. Current status

- Worker and source-branch correction merged into `main`; setup instructions aligned to the merged source.
- Kaggle worker notebook and operating instructions prepared.
- Kaggle GPU session has NOT been started from this chat.
- Real GPU availability, exact Blender availability, and Cycles GPU render remain NOT VERIFIED.



## Architecture decision / supersession

This Kaggle R01 workflow is the selected $0 execution route for SHG GPU tasks. For manually started notebook workloads, it supersedes the R03 assumption that GPU compute must come from an owner-owned physical machine. It does **not** create an always-on GPU node, a self-hosted GitHub Actions runner, or a persistent Codespaces tunnel. It does not enable the blocked prior GPU connector.

## Blender release provenance note

The official Blender 5.3 release directory currently exposes a `5.3.0` Linux x64 archive; this does not establish an official `5.3.1` binary. SHG's expected version remains 5.3.1 as recorded in the project pipeline. If the exact 5.3.1 executable is supplied through a project-controlled build, record its source URL, SHA-256, and build provenance before use. Do not relabel 5.3.0 as 5.3.1 or silently substitute it.
