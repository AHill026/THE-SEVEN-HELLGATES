# SHG World, Character, Boss & Ecosystem Development — R01

**Status:** Development foundation  
**Branch:** `shg/world-character-boss-ecosystem-r01`  
**Repository:** `AHill026/THE-SEVEN-HELLGATES`  
**Baseline:** Derived from `shg/mobile-r06-development`  
**Authority:** Gate 3 and Gate 5 development authorization  
**Restrictions:** No merge, deployment, publication, spending, or protected-baseline modification is authorized by this document.

## 1. Purpose

Establish an implementation contract for the remaining game systems: world environments, principal characters, main bosses, and the living ecosystem. This is a development specification, not a claim that these systems are implemented or runtime-validated.

## 2. Preservation and integration rules

1. Work only on this isolated feature branch.
2. Treat approved R01–R06 assets and historical revisions as immutable inputs.
3. Do not overwrite or rename existing assets to make integration easier.
4. Before integrating any existing scene or script, inspect its actual path, contents, Godot version assumptions, node paths, and dependencies.
5. Reuse the current project's established conventions where they exist. Do not introduce a second project root or duplicate project configuration.
6. Keep gameplay logic independent of presentation wherever practical; expose clear signals and typed configuration resources.
7. No paid assets, services, or compute resources.
8. Mark unexecuted checks as NOT TESTED. Never infer Godot compatibility from source inspection alone.

## 3. Workstream A — World environments

### Required deliverables

- A reusable environment/realm scene structure.
- A realm data definition for each of the Seven Hellgates.
- Traversal spaces, combat arenas, encounter boundaries, checkpoints, and exit/transition hooks.
- Environment interaction contracts for doors, gates, hazards, breakables, and interactables.
- Lighting, fog, materials, audio, and VFX hooks that can be populated without coupling them to combat logic.
- Mobile performance profiles and scalable quality settings, with PC using the same art direction.

### Realm identity contract

Each realm must express its corresponding sin through architecture, palette, atmosphere, hazards, enemy ecology, and boss arena language. Realm VI retains the canonical name **The Last Supper**. Do not invent or silently rename established realm canon.

### Acceptance criteria

- Scene ownership and node paths are documented.
- Navigation and collision are deterministic.
- Every hazard has a readable telegraph and a defined damage/cooldown contract.
- Encounter boundaries prevent unintended enemy leakage.
- A low-end mobile profile is specified.
- No placeholder primitive is represented as a final art asset.

## 4. Workstream B — Main characters

### Azrael

Preserve the approved identity: mature, battle-hardened gatekeeper; strong facial structure and expressive eyes; tattered hooded cloak; dark armor with blue runes; greatsword foundation; holy crusader armor direction and a holy scythe weapon-skin system.

### Required character architecture

- Character scene and rig contract.
- Animation state and transition contract.
- Locomotion, targeting, combat, damage, stagger, death, and recovery interfaces.
- Equipment/weapon-skin data separated from base character identity.
- Material and VFX hooks for runes, divine effects, and status effects.
- Mobile input mapping and PC input mapping over the same gameplay actions.

### Divine Emperor / Norse DLC compatibility

The future **Ragnarök: Ashes of Yggdrasil** direction is a Divine Emperor, not a servant or dark emperor. Preserve the holy crusader foundation, imperial/royal presentation, Norse runic craftsmanship, and Warhammer-inspired weight. The transformation concept combines the powers of the Seven Deadly Sins and Norse forces, with Azrael's face visibly readable through the transformation. This is a forward-compatibility contract, not authorization to replace the main-game baseline.

## 5. Workstream C — Main bosses

### Required boss framework

- Reusable boss controller/state machine.
- Phase definitions, transition conditions, telegraphs, attack windows, recovery windows, stagger rules, and arena constraints.
- Boss-specific behavior resources rather than one monolithic controller.
- Deterministic damage/event reporting for QA.
- Clear player-readable cues for unblockable, parryable, area, and delayed attacks.
- Boss encounter reset and checkpoint integration.

### Canon locks

- **Hollow King:** Scythe in Phase 1; Ashen Blade in Phases 2–3.
- **Butcher of Ruin:** Ruinous Harvester.
- **Gilded Tyrant:** retain the Mammon / Auric Crucible association.
- Do not substitute weapons, phases, names, or boss identities without creative approval.

## 6. Workstream D — Ecosystem

### Required systems

- Enemy archetype definitions and reusable behavior components.
- Spawn groups, encounter directors, and difficulty scaling rules.
- Faction/relationship tags and realm-specific population rules.
- Environmental hazards and interactables that can participate in encounters.
- Loot/reward tables and progression hooks, with all economy values data-driven.
- Save-safe identifiers for actors, encounters, and world state.
- Mobile budgets for active actors, navigation, effects, and draw calls.

### System boundaries

The ecosystem may coordinate actors and encounters but must not own player combat, boss phase logic, or presentation assets. Those remain separate systems connected through documented signals/interfaces.

## 7. Integration sequence

1. Inventory the actual branch tree and existing R06/R0.4 source files.
2. Produce a dependency map and compatibility report before moving or replacing code.
3. Define shared resource schemas and scene/script interfaces.
4. Implement environment foundations and one representative test space.
5. Implement the main character scene/animation/combat integration.
6. Implement the reusable boss framework and one representative boss encounter.
7. Implement ecosystem orchestration and one representative encounter group.
8. Integrate remaining realms, characters, and bosses in canon order.
9. Run static checks, headless Godot import/parse checks where the runtime is available, then device/performance tests.
10. Publish a change report with file hashes, test evidence, known gaps, and explicit NOT TESTED items.

## 8. Release gates

A workstream is not accepted merely because files exist or scripts parse. Acceptance requires:
- Source review and dependency/path validation.
- Relevant automated tests.
- Godot import/scene validation in the target Godot version.
- Gameplay validation for state transitions and failure cases.
- Mobile and PC input/performance review.
- Preservation hash comparison against protected baselines.

Hardware/device testing remains separate from source-level acceptance. A failed or unavailable test must be recorded honestly.

## 9. Current evidence boundary

At the start of this work, the branch README was verified. The expected R0.4 paths checked during initial inspection were not found at their guessed locations on this branch. This does not prove the branch lacks those assets; a complete tree inventory is still required. No code has been represented as transferred, executed, or validated by this specification.

## 10. Change authority

This branch is authorized for isolated development. Separate approval is still required before merge, deployment, publication, spending, or changes to protected baselines.
