# SHG Cloud GPU Infrastructure R01

**Status:** implementation scaffold; no cloud machine provisioned  
**Repository:** AHill026/THE-SEVEN-HELLGATES  
**Working branch:** shg/cloud-gpu-infrastructure-r01  
**Protected baseline:** main remains untouched

## 1. Purpose

Provide a repeatable, provider-neutral way to connect an SHG cloud compute worker to the repository. GitHub remains the source of truth; the worker supplies temporary or dedicated compute for Blender, Python and future build/validation jobs.

A repository cannot contain or power a physical GPU. The GPU is attached to a local workstation or a cloud VM supplied by a compute provider. The manager detects that hardware and prepares the repository workspace.

## 2. R01 components

| Path | Purpose |
|---|---|
| `tools/gpu_manager/shg_gpu_worker_probe_r01.py` | Read-only host, NVIDIA GPU, driver, Python and Blender capability report |
| `tools/gpu_manager/bootstrap_ubuntu_worker_r01.sh` | Opt-in Ubuntu/Debian worker bootstrap; clones only the configured feature branch |
| `docs/SHG_CLOUD_GPU_INFRASTRUCTURE_R01.md` | Architecture, operating rules and setup contract |

## 3. Worker lifecycle

1. Choose a provider and a GPU-enabled machine image.
2. Confirm the provider's price, GPU model, VRAM, disk, region and shutdown policy before creating it.
3. Supply Git access through a provider secret or a short-lived credential. Never put tokens, private keys, passwords or service-account JSON in this repository or notebook output.
4. Set `SHG_WORK_BRANCH=shg/cloud-gpu-infrastructure-r01` and run the bootstrap on an Ubuntu/Debian GPU image.
5. Review `gpu-worker-report.json`. Confirm that `nvidia-smi` sees the expected GPU and that the driver is compatible with the selected CUDA/Blender build.
6. Run project jobs on a dedicated feature branch. Review outputs before committing or opening a pull request.
7. Stop or destroy the VM when idle; verify provider storage and snapshots are also stopped or deleted if they incur charges.

## 4. Supported R01 operating modes

- **Kaggle / Colab:** external managed notebook runtimes; no VM is created by this repository. Use the existing runtime preflight and transfer only non-secret source/artifacts.
- **Dedicated Ubuntu/Debian VM:** use the bootstrap script on a provider image that already includes a supported NVIDIA driver. The script installs Git and Python tooling, clones the selected branch and writes a capability report.
- **Local workstation:** run the Python probe directly. No cloud provider is required.

Provider-specific provisioning (for example, creating a VM, attaching a GPU, assigning IAM roles, firewall rules or billing resources) is deliberately not automated in R01. Those actions require a selected provider, region, machine type and explicit cost approval.

## 5. Security and repository boundaries

- Never target `main` from the worker bootstrap.
- No automatic push, merge, deployment or pull-request creation.
- Do not store cloud credentials, SSH private keys, Kaggle tokens or GitHub tokens in Git.
- Prefer least-privilege, short-lived repository credentials and provider-managed secret stores.
- Restrict inbound network access; use provider console/managed SSH or a narrowly scoped secure access path.
- Do not expose SSH, Jupyter, Blender services or worker dashboards to the public internet without authentication and network restrictions.
- Do not mount the full Drive or unrelated project directories by default.
- Treat generated assets and reports as untrusted until reviewed and validated.
- The probe is read-only. The bootstrap changes only the worker OS and its local workspace; it does not edit project assets or push commits.

## 6. Driver and CUDA policy

R01 does not attempt to install or replace NVIDIA kernel drivers. Driver installation depends on the host OS, kernel, GPU model and provider image; a mismatched driver can make the machine unusable. Select a provider-supported GPU image first. Install CUDA user-space libraries or Blender builds only after compatibility is checked.

The presence of a CUDA toolkit is not proof that a GPU is available. Validate all of: detected GPU, driver, runtime compatibility, and the actual Blender render backend.

## 7. Cost control

This repository does not create cloud resources or start billable instances. Before any provider-specific provisioning is added, the Project Lead must approve the provider, instance type, region, estimated hourly cost, storage/network costs, spending limit and shutdown behavior. Prefer free managed GPU sessions for initial tests.

## 8. R01 acceptance checks

- [ ] Worker probe runs on CPU-only Linux without failing.
- [ ] Worker probe reports NVIDIA hardware when `nvidia-smi` is available.
- [ ] Probe does not install packages or modify project assets.
- [ ] Bootstrap refuses `main`.
- [ ] Bootstrap checks out only the selected feature branch.
- [ ] Bootstrap performs no Git push.
- [ ] A provider GPU image is validated before any Blender GPU job.
- [ ] A test worker is shut down after validation and costs are checked.

## 9. Explicit non-goals

R01 does not create a cloud account, provision a VM, purchase/attach a GPU, bypass provider quotas, install unsupported drivers, alter GitHub permissions, access secrets, modify protected baselines, or deploy the game.

**Next gated step:** select a compute provider and inspect its current free/paid GPU options. Do not create a billable machine until the exact machine and cost are approved.
