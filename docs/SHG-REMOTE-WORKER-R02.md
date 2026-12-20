# SHG Remote Worker R02

**Branch:** `shg/world-character-boss-ecosystem-r01`  
**Model:** Ephemeral GitHub-hosted runner; restricted, read-only repository access.

## Implemented in R02

### 1. Blender batch validation
The `blender_validate` task installs Blender on the temporary Linux runner, discovers tracked `.blend` files, and attempts to open each file in background mode. It records Blender version and validation logs as a downloadable artifact.

If no tracked `.blend` inputs exist, the task reports **BLOCKED — no tracked inputs** and exits without modifying project files. A successful file-open is a structural load check, not a visual, animation, rig, shader, render-quality, or performance sign-off.

### 2. GPU capability probe and provider boundary
The `gpu_probe` task checks whether NVIDIA or AMD GPU tooling/hardware is exposed to the GitHub-hosted runner. Standard GitHub-hosted runners are not assumed to include a GPU. A negative result is reported as **GPU unavailable**, not treated as a test failure.

No external GPU provider has been provisioned or connected. R02 deliberately does not accept arbitrary host URLs, credentials, shell commands, or remote-control payloads. A future provider adapter must be separately reviewed for authentication, job isolation, quotas, provenance, artifact integrity, and teardown. R07.1 security findings remain an explicit blocker to enabling the prior SHG GPU worker connector.

### 3. iPhone job dashboard
The GitHub Actions run page is the initial mobile dashboard. Each run writes a compact `GITHUB_STEP_SUMMARY` containing the branch, commit, requested task, runner, result, and direct links to the run and workflow history. Task logs and reports are downloadable from the run's Artifacts section and retained for 14 days.

On iPhone: open the repository → **Actions** → **SHG Remote Worker R02** → select **Run workflow** when GitHub exposes the dispatch control. The workflow_dispatch trigger may require the workflow to exist on the default branch before GitHub displays manual dispatch. No default-branch merge is authorized. Until then, the branch push trigger runs the bounded repository sanity task; do not merge merely to enable the button.

## Tasks
- `repo_sanity`: verify the R0.6 archive SHA-256 and ZIP integrity.
- `blender_validate`: batch-open tracked Blender project files read-only.
- `gpu_probe`: report whether the current runner exposes GPU hardware.

## Security and governance
- `contents: read` only; checkout credentials are not persisted.
- No repository secrets, PATs, writes, PRs, merges, deployment, or arbitrary remote commands.
- Temporary GitHub-hosted Linux runner; 30-minute timeout.
- Artifacts retained for 14 days.
- No changes to `main` or protected R01–R06 baselines.
- No GPU host is provisioned; no spending is authorized.

## Known limitations
- Blender asset checks can be blocked if no tracked `.blend` inputs exist.
- GitHub runner GPU access is not guaranteed and generally unavailable on standard runners.
- The Actions run summary is the first mobile dashboard; a separately hosted custom web app would require a hosting/deployment decision.
- Interactive Godot rendering and gameplay streaming are not provided by this headless worker.
