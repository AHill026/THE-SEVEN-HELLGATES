# SHG Kaggle + NVIDIA GPU Worker R01

**Status:** setup guide and read-only preflight committed; Kaggle session not yet launched  
**Branch:** `shg/cloud-gpu-infrastructure-r01`

## Goal

Use a Kaggle Notebook as SHG's first managed cloud GPU worker. Kaggle supplies the compute session; GitHub remains the source of truth. The NVIDIA GPU is attached to the Kaggle runtime by Kaggle when a GPU accelerator is enabled and available. The repository does not create or own that hardware.

## NVIDIA support

R01 detects NVIDIA hardware and reports:
- GPU model, UUID, VRAM and driver via `nvidia-smi`;
- CUDA visibility environment;
- PyTorch build CUDA version, runtime availability and visible devices when PyTorch is already installed;
- Blender executable and version when present.

This is a detection/preflight layer, not a driver installer. NVIDIA driver and CUDA compatibility are managed by the host image. Do not try to replace kernel drivers inside Kaggle. CUDA availability in PyTorch does not automatically prove Blender can render with CUDA or OptiX; Blender must be checked separately using a supported build and render-device test.

## Kaggle setup

1. Open Kaggle and create a private notebook for SHG.
2. In notebook settings, select a GPU accelerator if the account/session offers one. Check the accelerator type and session quota shown by Kaggle.
3. Enable Internet only if the notebook needs to clone the public repository or fetch permitted dependencies. Do not upload secrets or private credentials into notebook output.
4. Clone the repository and check out `shg/cloud-gpu-infrastructure-r01`, or add the preflight script to the notebook from the branch.
5. Run the read-only preflight:

   ```python
   !python /kaggle/working/THE-SEVEN-HELLGATES/notebooks/scripts/SHG_KAGGLE_NVIDIA_PREFLIGHT_R01.py
   ```

   Adjust the path only if the repository was cloned to a different directory.
6. Review `SHG_KAGGLE_NVIDIA_PREFLIGHT_R01.json` in the notebook output. Confirm the reported GPU model, VRAM and driver before selecting any Blender build or CUDA backend.
7. Keep working outputs under `/kaggle/working`. Export only reviewed deliverables. Do not overwrite source assets or protected baselines.

## Safe Git workflow

- Work only on a dedicated feature branch.
- Do not put GitHub tokens, Kaggle API tokens, SSH keys or cloud credentials in notebooks or Git.
- Do not automatically push from a Kaggle notebook in R01.
- Download/export reviewed outputs, inspect them, then commit through the approved Git workflow.
- No direct changes to `main`, merges, deployments or permission changes.

## Cost and quota

Kaggle GPU sessions are governed by account eligibility, accelerator availability, quotas and session limits. This is not a guaranteed always-on machine. Stop sessions when finished and check current Kaggle account limits before planning long renders. No paid upgrade or cloud resource is authorized by this R01 work.

## R01 validation gate

- [ ] Kaggle GPU accelerator is enabled in the notebook UI.
- [ ] `nvidia-smi` identifies the assigned NVIDIA GPU.
- [ ] Driver and VRAM are recorded in the JSON report.
- [ ] PyTorch CUDA status is recorded if PyTorch is installed.
- [ ] Blender GPU rendering is independently tested before production renders.
- [ ] No protected source file is modified.
- [ ] Session is stopped after testing.

## Current limitation

This preflight does not install Blender, CUDA, NVIDIA drivers or packages; does not mount Google Drive; does not provision compute; and does not write to GitHub. Those actions require separate compatibility review and authorization.
