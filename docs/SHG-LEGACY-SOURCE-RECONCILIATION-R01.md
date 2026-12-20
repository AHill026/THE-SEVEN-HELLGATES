# SHG Legacy Source Reconciliation — R01

**Status:** Preliminary static source review; no runtime files changed  
**Branch:** `shg/world-character-boss-ecosystem-r01`  
**Scope:** Map existing repository source to the world, character, boss, and ecosystem workstreams.

## 1. Evidence boundary

This review used the recursive Git tree and text files fetched from the isolated branch. The R0.6 ZIP is present on this branch and shares its Git blob with `shg/mobile-r06-development`. The archive's internal file list has not been extracted in this review. Therefore, this document maps visible repository-level source only and does not claim that these files are the complete current implementation.

The source observations below are static reading notes, not results of a JavaScript parser, Three.js runtime, Godot import, or gameplay test.

## 2. Existing source map

| Workstream | Existing repository material | Preliminary disposition |
|---|---|---|
| World / realms | `CreateEnviourment()`, `Hellgates.js`, `enterGluttonyChapter()` | Preserve as legacy Three.js prototype material; reconcile realm content and progression before porting |
| Character / Azrael | `Azreal.JS`, `Sec.entities`, `Azrealsarmor.js`, `armor-system.js`, `Textures.js` | Reconcile duplicate model/armor representations; preserve canon and approved visual assets |
| Bosses | `The hollow king.js`, `Createhollowking()`, `Lustboss.Js` | Extract canon, attacks, phase intent, and visual references; do not copy directly into Godot before repair and design review |
| Weapons | `Weapons.js2`, `devil-guns.js` | Treat as prototype weapon/behavior references; validate dependencies and weapon canon before integration |
| Ecosystem / effects | Gluttony enemy logic visible in prototype source; `gore-system.js` | Identify enemy archetypes, population behavior, and effects separately; avoid coupling effects to AI or progression |
| Runtime foundation | `SHG-MOBILE-001-R0.6.zip`, `prototypes/SHG-MOBILE-001-R0.5.1.tar.gz` | R0.6 is the existing Godot candidate baseline; archive internals still require inventory |

## 3. Specific static review observations

### 3.1 World

- `CreateEnviourment()` contains Limbo and Gluttony Three.js environment construction, lighting, geometry, embers, and animated flesh-growth behavior.
- It imports `./environments/limbo.js`, `./environments/gluttony.js`, and `./hellgates.js`. The visible repository tree does not show the first two paths, and the visible chapter module is named `Hellgates.js` with different capitalization. This is a path-resolution risk on case-sensitive systems; verify the complete project tree before repair.
- `Hellgates.js` defines seven chapter identifiers and unlock/entry behavior. Only Limbo and Gluttony are associated with visible environment objects in that module; later chapters are placeholders in the inspected source.
- The environment code is valuable as a visual/layout reference, but procedural geometry, lighting intensity, random placement, and update loops require performance and deterministic-generation review before mobile use.

### 3.2 Character

- `Sec.entities` contains a Three.js Azrael model with visible face, dark armor, pale-blue eyes, blue runes, torn mantle, and executioner greatsword.
- `Azreal.JS` contains a separate armor-focused Azrael construction. It should not be assumed to be the same model or a later revision without asset and scene comparison.
- `Azrealsarmor.js` and `armor-system.js` begin with similar armor progression state and database structures. Treat them as possible duplicate/overlapping sources until their full contents and references are compared.
- `Textures.js` expects `./textures/azrael_armor_albedo.png`; the matching texture path was not established by the visible tree inventory.
- The existing model source is not proof of the final approved character asset. Preserve approved R01–R06 references and reconcile visual differences before replacing any model.

### 3.3 Bosses

- `The hollow king.js` includes a Three.js boss model, health/phase state, heart vulnerability, attack cooldowns, and hammer/quake/hellfire attack intent.
- `Createhollowking()` contains animation state for hammer impact and heart exposure, but the inspected source references a separate set of `boss.userData.parts` and animation structures that must be reconciled with the boss constructor.
- The Hollow King source visibly contains malformed or incomplete code fragments (including a missing object-property separator and a damaged function-parameter/body region). It must be repaired and parser-tested before any reuse.
- The visible boss weapon construction is a hammer. The approved canon says Hollow King uses Scythe in Phase 1 and Ashen Blade in Phases 2–3. This is a canon conflict requiring reconciliation; do not treat the hammer as an approved replacement.
- `Lustboss.Js` is explicitly labelled a backup module and warns against duplicating the main renderer/animation loop or functions. Preserve it as reference material; do not load it as an independent game runtime.

### 3.4 Ecosystem and effects

- Existing prototype snippets include Gluttony enemy health, speed, attack timer, alive state, and execution targeting. These provide candidate archetype and combat-behavior requirements, but no complete independent ecosystem service was established.
- `gore-system.js` contains a visibly malformed function declaration in the inspected excerpt. Effects should be isolated from enemy AI and should have explicit lifetime/disposal rules before reuse.
- Enemy spawn, perception, patrol, alert, retreat, despawn, and encounter-population contracts still need to be mapped against the archive's actual Godot implementation.

### 3.5 Weapons

- `Weapons.js2` contains an Infernal Ripper combat helper with cooldown, forward-cone filtering, damage, and kill handling.
- `devil-guns.js` contains incomplete or inconsistent references in the inspected source (including references to weapon rig objects not defined in the visible function body). Treat it as an unfinished prototype, not a ready-to-integrate module.
- Weapon references must be reconciled with the canon-locked weapons and equipment system before implementation.

## 4. Proposed reuse strategy

1. Keep the R0.6 Godot archive as the candidate runtime baseline.
2. Use legacy Three.js modules for design intent, environment composition, character appearance, attack concepts, and chapter/boss canon only.
3. Do not bulk-port Three.js code into GDScript. Translate behavior into the Godot project's existing architecture after its archive has been inventoried.
4. Build a source traceability table for every reused concept: source file, original behavior, canon status, target Godot resource/script, required changes, and tests.
5. Resolve conflicts before coding. The Hollow King hammer conflict is a specific example.
6. Preserve all source files and protected R01–R06 baselines; do not delete or overwrite prototype files as part of this review.

## 5. Immediate next actions

- Extract the R0.6 archive in a suitable file-capable environment and record its SHA-256 and complete internal manifest.
- Read `project.godot`, autoloads, input actions, scenes, scripts, and resources from inside the archive.
- Compare the internal Godot files to the legacy source map above.
- Run static parsing on the legacy JavaScript modules separately; record errors without silently repairing source.
- Produce a file-by-file reuse/adapt/add/hold decision before runtime implementation.

## 6. Sign-off limits

No runtime source files were added, changed, or removed by this review. No claim is made that the legacy JavaScript files parse, that the R0.6 ZIP's internal contents were inspected, or that mobile/PC gameplay is complete. Merge, deployment, publication, spending, and protected-baseline changes remain outside this work.
