# SHG Remote Worker R01 — Restricted GitHub Actions Runner

**Status:** Initial implementation on `shg/world-character-boss-ecosystem-r01`  
**Execution model:** Ephemeral GitHub-hosted Linux runner  
**Authority:** Read-only repository access; no secrets; no repository write token.

## Purpose

Provide an iPhone-accessible way to request bounded validation jobs without requiring a local computer. GitHub Actions is the dispatcher and temporary execution host. It is not a persistent remote desktop or a GPU server.

## R01 tasks

- `repo_sanity`: verify the R0.6 archive exists, matches its approved SHA-256, and passes ZIP integrity testing.
- `godot_r06_validate`: perform the same package checks, download Godot 4.3, import/parse the project, and launch the configured main scene headlessly. Logs are uploaded as a 14-day workflow artifact.

The workflow is intentionally limited to the R0.6 archive and does not modify project source files.

## Trigger behavior

- A push that changes this workflow on `shg/world-character-boss-ecosystem-r01` triggers the initial restricted package check.
- The workflow also defines a manual `workflow_dispatch` task selector.
- GitHub requires a `workflow_dispatch` workflow to exist on the repository's default branch before the manual Run workflow UI/API is available. Because this implementation is on an isolated feature branch and no default-branch merge is authorized, manual dispatch may not be available yet. The initial branch push trigger is the non-main validation path.

## Security boundaries

- `permissions: contents: read` only.
- Checkout does not persist its GitHub token in the working tree.
- No repository secrets, PATs, deployment credentials, write permissions, PR creation, commits, pushes, merges, or deployments.
- Jobs run on an ephemeral GitHub-hosted `ubuntu-latest` runner and are time-limited.
- The workflow does not execute untrusted pull-request code from arbitrary branches.
- Logs are uploaded only for the Godot task and expire after 14 days.

## Capability limits

- GitHub-hosted standard runners are CPU-based validation environments; this workflow does not provision a dedicated GPU.
- Godot headless launch validates import/parse and configured startup behavior, not interactive graphics, mobile exports, frame rate, thermals, controller input, or complete gameplay.
- Blender rendering, interactive Godot streaming, and GPU scheduling are out of scope for R01.
- GitHub Actions usage limits and account plan allowances apply. Confirm current account allowance before depending on repeated or long-running jobs.

## Next stages

1. Verify the initial workflow run and inspect its logs.
2. Add separately scoped Blender batch-validation only after identifying the actual project/asset inputs and safe resource limits.
3. Add a mobile-friendly job status view using GitHub Actions run metadata.
4. Consider a dedicated GPU provider only if a free, policy-compliant option is available.

## Governance

This worker is scoped to isolated feature-branch validation. It does not authorize changes to `main`, protected baselines R01–R06, publication, deployment, spending, or external compute provisioning. Any expansion of permissions or execution scope requires separate approval.
