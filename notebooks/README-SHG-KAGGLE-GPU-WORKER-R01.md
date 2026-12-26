# SHG Kaggle GPU Worker R01

**Repository:** `AHill026/THE-SEVEN-HELLGATES`  
**Execution source:** `main`  
**Status:** Worker merged; Kaggle execution NOT YET RUN.

## Architecture

- GitHub is the source of truth for source code and the worker notebook.
- Kaggle provides a manually started, ephemeral GPU notebook session.
- The notebook checks the actual GPU, clones the `main` branch, inventories the attached Greed source dataset, and verifies the exact Blender version before attempting a GPU-only smoke render.
- There is no persistent SSH tunnel, self-hosted runner, or always-on Codespace-to-Kaggle connection. A Kaggle session is started by the owner and stops when its session ends.
- The notebook does not push to GitHub, write to `main`, or store GitHub credentials. Kaggle's built-in **File → Link to GitHub** OAuth flow is used to sync the notebook source. Generated outputs stay in Kaggle until manually reviewed and transferred.

## Files

- `notebooks/shg-kaggle-gpu-worker-r01.ipynb` — GPU diagnostics, Git checkout, dataset inventory, exact Blender version guard, GPU-only Cycles smoke test, evidence bundle.
- `docs/SHG-KAGGLE-GPU-WORKER-R01.md` — setup, trust boundary, workflow, and acceptance criteria.

## First-time setup

1. Open Kaggle and create a new Python notebook.
2. In Notebook Settings, select **Accelerator → GPU** and enable **Internet**.
3. Add the Kaggle dataset `aaronhill027/shg-greed-source-bundle` as an input.
4. Use **File → Link to GitHub** and authorize Kaggle if needed. Select repository `AHill026/THE-SEVEN-HELLGATES`, branch `main`, and path `notebooks/shg-kaggle-gpu-worker-r01.ipynb`.
5. Open the notebook sourced from the merged `main` revision, confirm its first configuration cell sets `REPO_BRANCH = 'main'`, then run cells from top to bottom. If you edit notebook source through Kaggle's GitHub sync, use a separate feature branch and merge changes through a PR; do not sync edits directly to `main`.
6. Download `SHG_GPU_EVIDENCE_R01.zip` from the notebook's Output panel after execution. Inspect the manifest and logs before transferring any evidence to GitHub.

## Version and safety gates

The SHG Greed pipeline currently expects Blender `5.3.1`. The notebook searches for the exact binary in PATH and two known working-directory locations. It does not auto-install a guessed binary and does not substitute another Blender version. If the exact version is unavailable, the Blender render test is BLOCKED even if the Kaggle GPU itself is detected.

The notebook's Cycles smoke test:
- tries CUDA, then OptiX;
- enables only non-CPU devices;
- sets Cycles to GPU;
- fails if no GPU device is exposed;
- does not count CPU fallback as success.

This is a minimal GPU capability smoke test, not proof that the full Greed R01–R05.1 pipeline or all render settings are valid.

## Output handoff

Kaggle outputs are ephemeral session artifacts unless saved as a notebook version/output. Download the evidence ZIP and transfer it into a separate SHG feature branch after review. Never copy unreviewed output over protected source files or approved checkpoints.

## Security boundary

- No personal access token, Kaggle API token, SSH private key, or password in notebook source.
- No automatic `git push`, arbitrary shell input, remote command server, or persistent runner.
- The notebook's HTTPS clone is read-only and performs no Git writes. Kaggle's separate notebook-to-GitHub sync is an explicit owner-authorized operation; keep edits on a feature branch.
- No notebook-driven main-branch writes, merges, deployment, or paid compute.
- This manual Kaggle workflow does not enable or bypass the previously blocked R07.1 remote-worker connector.

## Acceptance criteria

- [ ] Kaggle notebook opens with GPU accelerator enabled.
- [ ] `nvidia-smi` identifies a real NVIDIA device.
- [ ] Repository checkout matches the expected branch and commit is recorded.
- [ ] Dataset is mounted and file hashes are recorded.
- [ ] Exact Blender 5.3.1 executable is found and verified.
- [ ] Blender Cycles reports a non-CPU device and the GPU-only smoke render completes.
- [ ] Evidence ZIP is saved and independently reviewed.

Until these checks run in Kaggle, status remains **IMPLEMENTED SCAFFOLD — GPU EXECUTION NOT VERIFIED**.



## Architecture decision / supersession

This Kaggle R01 workflow is the newly selected $0 execution route for SHG GPU tasks. For manually started notebook workloads, it supersedes the R03 assumption that GPU compute must come from an owner-owned physical machine. It does **not** create an always-on GPU node, a self-hosted GitHub Actions runner, or a persistent Codespaces tunnel. It does not enable the blocked prior GPU connector.

## Blender release provenance note

The official Blender 5.3 release directory currently exposes a `5.3.0` Linux x64 archive; this does not establish an official `5.3.1` binary. SHG's expected version remains 5.3.1 as recorded in the project pipeline. If the exact 5.3.1 executable is supplied through a project-controlled build, record its source URL, SHA-256, and build provenance before use. Do not relabel 5.3.0 as 5.3.1 or silently substitute it.
