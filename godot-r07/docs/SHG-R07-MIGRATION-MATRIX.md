# SHG R0.7 — Newer Gameplay Code Migration Matrix

**Scope:** isolated Godot translation of the December 17 React/Three.js gameplay layer. No React component is copied into Godot. No protected Azrael source file is modified.

| Newer source behavior | Godot translation | Status / boundary |
|---|---|---|
| Seven-category unified inventory catalog | `SHGInventoryService.gd` | Initial data/service translation; runtime/UI integration pending |
| Weapon comparison metrics | `compare_items()` | Implemented for damage, speed, stagger, reach, manifest strike/cooldown |
| Equip, quantity, consumable charges | inventory service | Implemented as data operations; HUD and player effect wiring pending |
| Inventory persistence | ConfigFile at user:// | Implemented; save/load runtime test pending |
| Hub dialogue sequences and station ids | `SHGDialogueController.gd` | Lifecycle translated; canonical station dialogue text import pending |
| Temporary subtitle, tap-to-advance, auto-advance, skip/cancel | `SHGDialogueSubtitle.gd` + controller | Transient presenter created; scene hookup/input integration pending |
| Voice asset status / synthesized fallback | Not activated | No supplied voice assets; no fabricated playback or paid TTS |
| Combo chaining, stamina, dodge, parry, finisher | Existing R0.6 controller | Existing source already implements core hooks; newer timing/rank/hitstop changes need a separate combat adapter and acceptance tests |
| Weapon registry / procedural Three.js weapons | Not ported | Requires Godot mesh/material assets; archive has no GLB/GLTF/BLEND/FBX/OBJ/USD assets |
| Divine Emperor visual transformation | Not ported | Existing R0.6 is a timed damage modifier only; visuals and authored animation remain unapproved/unavailable |

## Integrity and governance
- R0.6 archive remains unchanged and hash-pinned.
- New code is additive under `godot-r07/`.
- No protected files, main branch, production deployment, or Supabase schema are touched.
- Godot 4.3 import/runtime validation must pass before migration is marked validated.
- Physical iPhone acceptance requires an actual device run and evidence; CI emulation does not qualify.
- Kaggle T4 notebook requires user execution in Kaggle; no GPU result is claimed here.
