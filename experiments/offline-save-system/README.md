# SHG Offline Save System — R0.1

This folder is an isolated Godot 4.3 test harness for the first SHG persistence milestone. It is intentionally separate from the R0.6 ZIP and all protected release branches.

## Included

- `scripts/save_manager.gd`: versioned JSON save/load manager using Godot's `user://` storage.
- `tests/save_system_test.gd`: headless tests for initial save/load, overwrite, backup recovery after primary-file corruption, and deletion.
- `project.godot`: minimal test project configuration.

## Save format

The JSON document contains:
- `schema_version`: save-format version for future migrations.
- `saved_at_unix`: save timestamp.
- `payload`: game-owned player/progression data.

The manager writes to a temporary file, preserves the previous valid save as a backup, then replaces the primary save. If the primary save is unreadable or has an unsupported schema version, loading attempts the backup.

## Run locally

Open this folder in Godot 4.3, or run:

```sh
godot --headless --editor --path experiments/offline-save-system --quit
godot --headless --path experiments/offline-save-system --script res://tests/save_system_test.gd
```

## Integration boundary

This module is not yet wired into Azrael's gameplay controller or the R0.6 package. Integration requires inspecting the unpacked game project and defining the authoritative save payload (player stats, inventory, equipment, checkpoints, and progression). No cloud sync, account dependency, Google Cloud resource, Supabase schema, or paid service is included.

## Current guarantees and limits

- Offline operation: yes.
- Local JSON persistence: yes.
- Previous-save recovery: yes, for a valid backup.
- Save encryption or anti-cheat: no.
- Cloud synchronization: not included.
- iOS device validation: still required in Xogot or on a signed iOS build.
