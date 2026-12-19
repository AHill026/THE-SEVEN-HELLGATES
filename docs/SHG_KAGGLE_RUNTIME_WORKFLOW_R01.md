# SHG Kaggle / Colab Runtime Workflow R01

## Purpose

Use GitHub as the source of truth for SHG runtime diagnostics while keeping
Google Colab and Kaggle as separate compute environments.

## Runtime roles

- **GitHub:** version-controlled scripts, documentation, and review history.
- **Google Colab:** current recovery and Drive-management environment.
- **Kaggle Notebook:** separate GPU compute environment, subject to Kaggle's
  current availability, quota, and session limits.
- **VS Code / Google AI Studio:** final project review, integration, and
  execution after the implementation set is complete and reviewed.

## Run the preflight

In Colab or a Linux workstation, retrieve the script from this repository branch
and run:

```bash
python notebooks/scripts/SHG_KAGGLE_RUNTIME_PREFLIGHT_R01.py
```

To request a minimal Kaggle API authentication check when local credentials
are configured:

```bash
python notebooks/scripts/SHG_KAGGLE_RUNTIME_PREFLIGHT_R01.py --verify-kaggle-auth
```

The preflight is diagnostic only. It does not install packages, mount Drive,
download Blender, change GPU settings, or modify project assets.

## Kaggle credentials

- Never commit `kaggle.json`, API tokens, passwords, or credential-bearing
  notebook outputs.
- Do not paste API keys into Python source cells.
- Use Kaggle's supported Secrets facility inside Kaggle Notebooks when a
  notebook genuinely needs Kaggle API credentials.
- A Kaggle API token is not required merely to run a Kaggle Notebook or use
  its assigned GPU.
- If a token has been exposed in a notebook cell or shared output, revoke it
  and issue a replacement.

## SHG asset safety

- Preserve protected source .blend files and approved baselines.
- Run audits against read-only source paths.
- Write generated candidates and evidence to new, uniquely named output paths.
- Do not merge to protected `main`, deploy, or modify project permissions
  without separate explicit authorization.
- Do not treat a rebuilt recovery candidate as byte-identical to an unavailable
  historical artifact unless its original hash and file are verified.

## Current scope

This workflow only prepares and diagnoses compute environments. It does not
authorize a Gluttony rebuild, Godot integration, a main-branch merge, or a
deployment.
