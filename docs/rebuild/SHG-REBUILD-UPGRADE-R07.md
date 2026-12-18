# SHG Rebuild & Upgrade R0.7

Status: ACTIVE — isolated development branch  
Branch: `shg/rebuild-upgrade-r07`  
Base: `shg/mobile-r06-development` at `11c52e00fb1f3350f9630c49b13f0ccbc928d9d5`  
Target engine baseline: Godot 4.3 (existing R0.6 validation workflow)  
Budget: $0  
Production deployment: NOT AUTHORIZED  
Merge to `main`: NOT AUTHORIZED

## 1. Objective

Rebuild and upgrade THE SEVEN HELLGATES within the existing repository while retaining recoverable legacy assets and keeping the protected `main` branch untouched. The R0.7 workstream is an isolated modernization track; it must not silently replace the current R0.6 package or treat unverified archive content as production-ready.

## 2. Verified starting point

- The repository contains an existing R0.6 Godot package: `SHG-MOBILE-001-R0.6.zip`.
- The repository's R0.6 workflow pins the package SHA-256 to `cbf78e5a9bc520d837af5b5d6f8cb9f475d0aacb70d2fbb7a22c8083e0886686`.
- The workflow downloads and invokes Godot 4.3 stable for headless editor import and runtime launch.
- The R0.6 branch also contains legacy JavaScript/HTML prototypes, media, a Limbo prototype, and Supabase scaffolding.
- The checked-in `seven_hellgates_limbo_prototype.html` contains malformed/duplicated markup and placeholder fragments. It is a legacy prototype, not a dependable production entry point.
- The separate uploaded React/Three.js review archive is not yet proven to be the same source lineage as the R0.6 package. Its files must be reconciled by manifest/hash before importing or replacing anything.

## 3. Rebuild rules

1. Keep `main` unchanged. All work occurs on this branch until a reviewed pull request is explicitly approved.
2. Preserve the R0.6 ZIP and its recorded hash as a rollback reference.
3. Do not overwrite or regenerate approved Azrael baseline files without a byte-for-byte comparison and explicit approval.
4. Treat all imported models, textures, audio, fonts, and third-party assets as untrusted until provenance, license, format, and integrity are recorded.
5. Do not check in secrets, API tokens, service-role keys, private credentials, or local environment files.
6. No production deployment, Supabase schema mutation, paid resource, or protected-branch write is included in this workstream.
7. Limbo production integration remains gated. Build and validate isolated prototypes first; do not bypass the existing scene-removal, ownership, camera, animation, or gameplay-handoff contracts.

## 4. Target architecture

The target implementation is a modular Godot project with clear ownership boundaries:

- `game/`: game bootstrap, session state, scene transitions.
- `actors/azrael/`: Azrael controller, presentation, equipment attachment points.
- `combat/`: input intents, combo state, hit validation, stamina, dodge, parry, stagger, finishers.
- `inventory/`: unified item model and seven inventory categories.
- `dialogue/`: data-driven dialogue, transient immersive dialogue presentation, interaction triggers.
- `worlds/limbo/`: isolated Limbo environment and prototype scene.
- `cinematics/`: timeline and camera requests behind an explicit authority boundary.
- `ui/mobile/`: touch controls, safe-area layout, scalable HUD.
- `data/`: versioned content definitions; no executable secrets.
- `tests/`: headless validation, invariants, failure injection, and acceptance checklists.

The target is a single coherent game project, not a parallel collection of unrelated demos. The exact folder layout may be adjusted after inspecting the R0.6 archive contents.

## 5. Work packages and acceptance gates

### WP-01 — Source and baseline reconciliation
- Extract the R0.6 package in an isolated workspace.
- Produce a complete file manifest and SHA-256 inventory.
- Compare uploaded review archive content with repository content.
- Identify duplicate, conflicting, missing, and unlicensed assets.
- Record protected Azrael source hashes before any changes.

Exit: source lineage and baseline evidence are reproducible.

### WP-02 — Godot project modernization
- Normalize project structure and naming.
- Resolve missing resource references and invalid scene paths.
- Keep mobile and desktop presentation profiles sharing the same game systems.
- Add deterministic startup and safe failure handling.

Exit: Godot 4.3 headless import and launch pass; no missing-resource errors.

### WP-03 — Core gameplay upgrade
- Integrate movement and combat as explicit state machines.
- Validate combo windows, stamina costs, dodge invulnerability, parry/counter windows, stagger, and finisher transitions.
- Ensure one authoritative writer per animation/skeleton channel.
- Preserve input parity between touch and keyboard/controller.

Exit: automated combat tests pass and no duplicate animation ownership is detected.

### WP-04 — Unified hub inventory and immersive dialogue
- One inventory model across Weapons, Armor, Relics & Artifacts, Talismans & Runes, Consumables, Materials, and Quest Items.
- Data-driven item definitions and save-version migration.
- Dialogue appears only during active speech/interaction and fades away after completion; no permanently occupying dialogue text boxes.
- Keep dialogue accessible through optional replay/history where appropriate.

Exit: category, equip, persistence, migration, and dialogue lifecycle tests pass.

### WP-05 — Limbo cinematic and 3D asset pipeline
- Resolve the source of truth for existing GLB/GLTF/Blender assets.
- Produce a manifest before asset creation or conversion.
- Validate scale, transforms, materials, skeletons, animations, texture references, and license/provenance.
- Keep extension-owned nodes beneath `LIMBO_CINEMATIC_ROOT`.
- Preserve exclusive authorities for gameplay handoff, camera arbitration, animation writes, and resource disposal.
- Do not declare production readiness until independent review, failure-injection tests, and runtime integration evidence exist.

Exit: validated assets and a removable, independently testable cinematic prototype. Production integration remains a separate approval gate.

### WP-06 — Security and privacy
- Keep secrets server-side and out of the repository.
- Require authenticated/authorized access for privileged server operations.
- Apply request rate, concurrency, and usage limits.
- Allowlist voice/model identifiers and validate request schemas.
- Set privacy-appropriate cache headers and prevent cross-user cache leakage.
- Add security regression tests and secret scanning.

Exit: tests cover unauthenticated access, abuse limits, invalid input, allowlist bypass, and secret leakage.

### WP-07 — Device and release acceptance
- Desktop browser checks and Godot headless checks are necessary but not sufficient.
- Physical iPhone checks must cover safe areas, touch hit targets, frame pacing, dialogue, inventory, persistence, audio, pause/resume, and recovery.
- Capture device model, OS version, build commit, test results, and screenshots/video as evidence.

Exit: signed acceptance record; no production deployment or main merge without explicit approval.

## 6. Immediate blockers

- The full contents and hash manifest of `SHG-MOBILE-001-R0.6.zip` must be extracted and reviewed before code migration.
- The uploaded React/Three.js archive must be reconciled against the repository; it is not safe to assume it is the same build.
- The archive reviewed previously contained no GLB, GLTF, BLEND, FBX, OBJ, or USDZ assets. Existing repository assets and R0.6 package contents still need inspection before concluding that no usable 3D source exists.
- Physical iPhone testing requires a real device and user-supplied evidence or an authorized device session.
- Production Limbo integration remains gated pending the required source inspection, adapters, tests, and approval.

## 7. Change control

Every work package must record:
- exact base commit and branch;
- files added, modified, or removed;
- SHA-256 evidence for protected files and imported assets;
- tests actually executed and their raw results;
- known failures and unverified claims;
- explicit rollback procedure.

No test may be described as passed unless it was executed in the stated environment.
