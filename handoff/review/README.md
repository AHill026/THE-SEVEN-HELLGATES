# SHG Reviewed Artifact Handoff Staging

Place only owner-reviewed outputs here when they are ready to be packaged for iPhone retrieval.

Supported formats are ZIP, Blender `.blend`, glTF, PNG/JPEG/WebP, JSON, Markdown/text, selected Godot scene/resource/script files, and common audio formats.

Rules:
- Do not place passwords, API tokens, runner registration tokens, private keys, credentials, or environment files here.
- Do not place unreviewed third-party downloads or files with unclear provenance here.
- Keep approved baseline assets unchanged; stage new review candidates only.
- Keep individual files at or below 500 MiB and the total package at or below 1 GiB.
- Files must be committed to the isolated SHG feature branch before the handoff workflow can package them.
- The workflow creates a downloadable GitHub Actions artifact and SHA-256 manifest. It does not publish, merge, deploy, or approve the files.
- Review the contents and verify checksums before importing or sharing the package.

This README is a staging guide, not a game asset or a declaration that any asset has passed QA.
