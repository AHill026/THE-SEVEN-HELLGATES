# SHG Artifact Handoff R04 — iPhone Retrieval

**Status:** Workflow implementation committed; first manual run still required  
**Branch:** `shg/world-character-boss-ecosystem-r01`  
**Workflow:** `.github/workflows/shg-artifact-handoff-r04.yml`  
**Cost target:** $0 additional spending

## Purpose

Provide a safe, mobile-friendly route to package reviewed SHG files as a downloadable GitHub Actions artifact. The owner can retrieve the package from the GitHub iPhone app or browser and optionally save it to iCloud Drive using Apple's Files interface.

GitHub remains the source of truth. iCloud is an optional owner-managed copy, not a CI backend or compute service.

## Fixed package profiles

### `review_handoff`
Packages only tracked files under `handoff/review/`. This is the staging location for owner-reviewed outputs. It intentionally does not package arbitrary paths or untracked runner files.

### `r06_reference`
Packages only the existing root-level `SHG-MOBILE-001-R0.6.zip` reference archive. The workflow does not modify the archive.

## Safety properties

- Manual dispatch only; no automatic execution on every push.
- Runs only on `shg/world-character-boss-ecosystem-r01`; other branches are skipped.
- `contents: read`; checkout credentials are not persisted.
- No secrets, tokens, arbitrary paths, URLs, or shell commands are accepted as inputs.
- Only tracked files from fixed allowlisted locations are staged.
- Symlinks, unsupported file types, suspicious credential-like filenames/content, individual files over 500 MiB, and packages over 1 GiB are rejected.
- A SHA-256 manifest is created for every included file, and a separate checksum is produced for the ZIP.
- GitHub Actions artifact retention is 14 days.
- No repository writes, iCloud API calls, commits, merges, deployments, or publication occur.

Credential-pattern screening is intentionally conservative and is not a complete secret scanner. The owner must review package contents before using them.

## iPhone retrieval procedure

1. Open the repository in GitHub.
2. Select **Actions**.
3. Open **SHG Artifact Handoff R04**.
4. Select **Run workflow** on the approved feature branch.
5. Choose `review_handoff` or `r06_reference`.
6. Open the completed run and locate **Artifacts**.
7. Download the ZIP and checksum file.
8. Save the ZIP to the iPhone Files app. If desired, move/copy it into iCloud Drive.
9. Keep the checksum alongside the ZIP. Verify SHA-256 before importing or forwarding the package.

The workflow run summary contains the branch, commit, package profile, staged-file count, and retrieval instructions.

## Adding reviewed outputs

Place only owner-reviewed outputs under `handoff/review/` on this feature branch. Supported file types are ZIP, Blender, glTF, common image/audio files, JSON, Markdown/text, and selected Godot scene/resource/script formats. Keep secrets and credentials out of this directory.

The workflow packages tracked files only. A file must be committed to this feature branch before it can be included. That commit is separate from running the handoff workflow and does not authorize merging or deployment.

## Acceptance and limitations

The workflow implementation is complete when committed and fetched back from GitHub. Operational acceptance still requires a manual run for each profile and inspection of the downloaded ZIP and manifest from iPhone.

This is an artifact handoff, not GPU execution. GitHub-hosted runner hardware remains subject to GitHub's runner capabilities. Physical GPU execution still requires a real compatible machine and the R03 security gates.

## Governance

- Keep all work on `shg/world-character-boss-ecosystem-r01`.
- Preserve R01–R06 and approved assets.
- Do not modify `main`, merge, deploy, publish, or spend.
- Do not enable the previous GPU connector while R07.1 security findings remain unresolved.
- Separate explicit approval remains required for protected-baseline changes, merges, deployments, publication, or paid resources.

**Current status: WORKFLOW AND DOCUMENTATION IMPLEMENTED — MANUAL END-TO-END RETRIEVAL TEST PENDING.**
