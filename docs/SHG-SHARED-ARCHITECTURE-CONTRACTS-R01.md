# SHG Shared Architecture Contracts — R01

**Status:** Architecture proposal; pending reconciliation with the current project ZIP  
**Branch:** `shg/world-character-boss-ecosystem-r01`  
**Scope:** Environment, character, boss, and ecosystem integration  
**Runtime target:** Godot 4.x; exact project version must be confirmed from the authoritative ZIP

## 1. Authority and integration rules

This document defines proposed contracts, not completed game systems. Existing project files and the user's current ZIP take precedence over proposed paths, names, and schemas.

- Work only on this isolated feature branch.
- Preserve all approved R01–R06 assets and baselines unchanged.
- Do not replace, rename, or recreate an existing scene, script, resource, or asset until the ZIP and branch tree have been inventoried.
- Keep gameplay logic separate from presentation, data definitions, and platform input.
- Avoid hard-coded scene paths and cross-system node lookups where signals or exported references are practical.
- No merge, deployment, publication, paid service, or protected-baseline modification is authorized by this architecture work.

## 2. Proposed system boundaries

| System | Owns | Must not own |
|---|---|---|
| World / Realm | Realm layout, traversal spaces, environmental hazards, interactables, encounter anchors | Player combat state or boss phase logic |
| Character | Player locomotion, combat state, equipment presentation, character abilities | Realm progression authority or boss encounter scheduling |
| Boss | Boss state machine, phase transitions, telegraphs, attack selection, vulnerability windows | Global save data or world generation |
| Ecosystem | Enemy archetypes, spawn groups, patrol/alert/retreat behavior, encounter population | Player input or boss-specific phase transitions |
| Encounter orchestration | Encounter start/end, participant registration, arena locks, reward event | Low-level movement and attack implementation |
| Progression / Save | Persistent unlocks, flags, inventory and checkpoint data | Runtime scene ownership |

These are logical responsibilities. They do not prescribe final script names.

## 3. Shared data contracts

Use typed Godot Resources or the project's existing data format after inspecting the ZIP. The following are conceptual fields, not committed GDScript declarations.

### 3.1 Realm definition

```text
RealmDefinition
- id: StringName                 # stable identifier
- display_name: String
- environment_scene: PackedScene
- music_id: StringName
- encounter_ids: Array[StringName]
- checkpoint_ids: Array[StringName]
- hazard_profile_ids: Array[StringName]
- progression_requirements: Array[StringName]
- content_version: int
```

Validation:
- `id` is unique and stable across saves.
- Every referenced scene and content ID resolves.
- A realm cannot become selectable until its required progression conditions are satisfied.
- Missing optional ambience must not prevent the realm from loading.

### 3.2 Character profile

```text
CharacterProfile
- id: StringName
- display_name: String
- base_stats: Dictionary
- ability_ids: Array[StringName]
- equipment_slots: Array[StringName]
- animation_profile_id: StringName
- presentation_profile_id: StringName
- faction_id: StringName
```

Character runtime state must remain separate from immutable profile data. Runtime state includes current health, stamina, poise/stagger, active status effects, equipped items, and current combat state.

### 3.3 Boss definition

```text
BossDefinition
- id: StringName
- display_name: String
- arena_id: StringName
- phase_ids: Array[StringName]
- starting_phase_id: StringName
- reward_table_id: StringName
- music_id: StringName
- encounter_rules_id: StringName
```

```text
BossPhaseDefinition
- id: StringName
- health_threshold_enter: float
- health_threshold_exit: float
- available_attack_ids: Array[StringName]
- telegraph_profile_id: StringName
- movement_profile_id: StringName
- vulnerability_rules_id: StringName
- transition_effect_id: StringName
```

Phase transitions must be deterministic for a given runtime state and must not retrigger while a transition is already in progress. Thresholds require validation and explicit ordering.

### 3.4 Enemy archetype and spawn group

```text
EnemyArchetype
- id: StringName
- character_profile_id: StringName
- behavior_profile_id: StringName
- perception_profile_id: StringName
- loot_table_id: StringName
- tags: Array[StringName]
```

```text
SpawnGroup
- id: StringName
- archetype_id: StringName
- count: int
- spawn_anchor_ids: Array[StringName]
- activation_rule_id: StringName
- respawn_rule_id: StringName
```

Spawn validation must prevent negative counts, unresolved archetypes, duplicate stable IDs, and invalid spawn anchors.

### 3.5 Environmental hazard and interactable

```text
HazardDefinition
- id: StringName
- damage_profile_id: StringName
- activation_rule_id: StringName
- telegraph_profile_id: StringName
- cooldown_seconds: float
- tags: Array[StringName]
```

```text
InteractableDefinition
- id: StringName
- interaction_type: StringName
- prompt_id: StringName
- activation_rule_id: StringName
- outcome_id: StringName
```

Hazards and interactables should communicate through explicit events and should not directly mutate unrelated character or progression internals.

## 4. Runtime interface and event contracts

Prefer typed signals or the project's existing event bus. Proposed event names:

| Publisher | Event | Payload |
|---|---|---|
| Character | `health_changed` | current, maximum |
| Character | `stamina_changed` | current, maximum |
| Character | `combat_state_changed` | previous_state, new_state |
| Character | `death_started` | cause_id |
| Boss | `phase_changed` | boss_id, previous_phase, new_phase |
| Boss | `telegraph_started` | boss_id, attack_id, duration |
| Boss | `defeated` | boss_id |
| Ecosystem | `enemy_spawned` | enemy_id, archetype_id |
| Ecosystem | `enemy_removed` | enemy_id, reason |
| Encounter | `encounter_started` | encounter_id |
| Encounter | `encounter_completed` | encounter_id, result |
| World | `checkpoint_activated` | checkpoint_id |
| World | `realm_exit_requested` | realm_id, exit_id |

Contract rules:
1. Publishers emit facts; subscribers decide their own response.
2. Events carry stable IDs, not assumptions about scene-tree node names.
3. A completion event must be emitted once per encounter completion.
4. Despawn, death, retreat, and unload are distinct removal reasons.
5. Subscribers must tolerate a missing optional UI or audio listener.
6. Scene teardown must disconnect or safely invalidate references.

## 5. Dependency direction

Allowed high-level direction:

```text
Progression / Save
       ^
       | stable progression events and commands
Encounter Orchestration
   ^        ^        ^
   |        |        |
 World   Boss    Ecosystem
             ^
             |
         Character
```

This diagram is conceptual, not a required node hierarchy. Avoid circular ownership. In particular:
- Character reports combat outcomes; it does not decide realm unlocks.
- Boss requests encounter outcomes; it does not write save files.
- Ecosystem reports population changes; encounter orchestration decides whether the arena is clear.
- World publishes checkpoint and traversal events; progression owns persistence.
- UI observes public state and sends validated player commands; it does not mutate gameplay internals directly.

## 6. Character and canon constraints

The existing approved Azrael direction remains authoritative:
- Mature, battle-hardened gatekeeper presentation.
- Tattered hooded cloak, dark armor, blue runes, and greatsword foundation.
- Holy crusader armor direction and holy scythe weapon-skin system.
- Mobile controls must adapt presentation and input without changing combat rules between mobile and PC.

The Divine Emperor / Norse DLC direction remains royal and imperial, built on the holy crusader foundation with Norse runic craftsmanship. Preserve the established Seven Deadly Sins and Norse power/weapon concept. Transformation presentation must keep Azrael's face visibly identifiable. Do not silently convert this into a servant or dark-emperor concept.

## 7. Boss and world canon locks

The following associations must not be changed by implementation convenience:
- Hollow King: Scythe in Phase 1; Ashen Blade in Phases 2–3.
- Butcher of Ruin: Ruinous Harvester.
- Gilded Tyrant: Mammon / Auric Crucible association.
- Realm VI: The Last Supper.

Any new phase, weapon, arena, or reward data must preserve these identities unless the Project Lead explicitly revises the canon.

## 8. Integration sequence

1. **Inventory:** inspect the current ZIP and the complete feature-branch tree; record file paths, hashes, engine version, and existing system boundaries.
2. **Reconcile:** map existing resources and scripts to these contracts; mark conflicts and missing interfaces.
3. **Contract approval:** confirm any proposed breaking changes before implementation.
4. **Vertical slice:** integrate one realm traversal segment, one player interaction, one enemy archetype, and one encounter event end-to-end.
5. **Boss slice:** add one boss phase transition and verify telegraph, vulnerability, and completion events.
6. **Ecosystem scale-up:** add spawn groups, perception, behavior profiles, and cleanup rules.
7. **Platform validation:** verify equivalent gameplay rules on mobile and PC, with platform-specific input and UI.
8. **Regression:** compare protected baseline manifests and run the project test matrix.

## 9. Acceptance matrix

| Area | Minimum acceptance evidence |
|---|---|
| Data integrity | Unique IDs; all required references resolve; invalid resources fail with actionable errors |
| World | Realm loads, checkpoint activates, exits route correctly, unload leaves no orphaned runtime nodes |
| Character | State transitions are legal; health/stamina bounds hold; death and recovery are deterministic |
| Boss | Telegraph precedes attacks; phase transition occurs once; defeat event occurs once |
| Ecosystem | Spawn limits respected; AI state changes are bounded; despawn cleanup releases references |
| Encounter | Start/completion are single-fire; arena clear accounts for all required participants |
| Save/progression | Checkpoint and unlock state survive reload; transient combat state is not persisted accidentally |
| Mobile / PC | Same combat outcomes under equivalent inputs; UI/input layouts adapt to platform |
| Preservation | R01–R06 protected hashes remain unchanged |
| Build | Clean import and launch in the ZIP-declared Godot version; no missing resource references |

## 10. Evidence required before implementation sign-off

- Current ZIP filename, size, and SHA-256.
- Full extracted file inventory and hashes.
- `project.godot` engine configuration and autoload list.
- Existing scenes, scripts, resources, assets, and test files.
- Exact Godot version used for import and runtime checks.
- Reconciliation table: existing file → responsibility → contract mapping → action (reuse, adapt, add, retire).
- Test logs and screenshots or captures for runtime-visible acceptance criteria.

## 11. Current evidence boundary

At the time this document was drafted, the current project ZIP was not available for inspection. Prior conversation summaries describe an earlier R0.4 package, but that is not evidence that the current ZIP or this branch contains the same files. No claim is made here that the proposed systems are implemented, imported, or runtime-tested.
