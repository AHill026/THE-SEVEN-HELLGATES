# Greed Blender Source Artifacts

**Realm:** III — Greed / The Gilded Dominion  
**Status:** Artifact directory established; source and binary migration pending.

This directory is reserved for verified Greed Blender source artifacts and checkpoint metadata. It intentionally contains no placeholder `.blend`, render, or evidence files.

## Preservation baseline

R02.14 remains the protected source checkpoint. Its recorded Drive locations and hashes are documented in:

- [Greed Reconstruction Audit R01](../../../../docs/SHG-GREED-RECONSTRUCTION-AUDIT-R01.md)
- [Greed R03 Production Plan R01](../../../../docs/SHG-GREED-R03-PRODUCTION-PLAN-R01.md)

Before importing any binary artifact, verify its exact source path, byte size, SHA-256, Blender version, and parent revision.

## Expected structure

- `scenes/` — versioned .blend checkpoints and checkpoint index.
- `manifests/` — source asset, license, dependency, and checksum manifests.
- `evidence/` — machine-readable reports and logs.
- `renders/` — visual review outputs.

Large binary artifacts remain in persistent owner-controlled storage until repository storage and Git LFS capacity are reviewed. Do not commit unverified binaries or empty placeholder manifests.
