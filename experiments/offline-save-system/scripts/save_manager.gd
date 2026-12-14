extends Node
class_name SHGSaveManager

## Local, offline-first save storage for THE SEVEN HELLGATES.
## Save files live in the game's user:// directory on the player's device.

const SAVE_VERSION: int = 1
const SAVE_PATH: String = "user://shg_save.json"
const BACKUP_PATH: String = "user://shg_save.backup.json"
const TEMP_PATH: String = "user://shg_save.tmp"

var last_error: String = ""


func save_game(payload: Dictionary) -> bool:
	last_error = ""
	var document: Dictionary = {
		"schema_version": SAVE_VERSION,
		"saved_at_unix": int(Time.get_unix_time_from_system()),
		"payload": payload.duplicate(true)
	}
	var file := FileAccess.open(TEMP_PATH, FileAccess.WRITE)
	if file == null:
		last_error = "Could not open temporary save file: %s" % error_string(FileAccess.get_open_error())
		return false

	file.store_string(JSON.stringify(document, "\t"))
	file.flush()
	var write_error: Error = file.get_error()
	file.close()
	if write_error != OK:
		last_error = "Writing the temporary save failed: %s" % error_string(write_error)
		_remove_if_exists(TEMP_PATH)
		return false

	var save_absolute: String = ProjectSettings.globalize_path(SAVE_PATH)
	var backup_absolute: String = ProjectSettings.globalize_path(BACKUP_PATH)
	var temp_absolute: String = ProjectSettings.globalize_path(TEMP_PATH)

	if FileAccess.file_exists(SAVE_PATH):
		var backup_error: Error = DirAccess.copy_absolute(save_absolute, backup_absolute)
		if backup_error != OK:
			last_error = "Could not preserve the previous save: %s" % error_string(backup_error)
			_remove_if_exists(TEMP_PATH)
			return false

		var remove_error: Error = DirAccess.remove_absolute(save_absolute)
		if remove_error != OK:
			last_error = "Could not replace the previous save: %s" % error_string(remove_error)
			_remove_if_exists(TEMP_PATH)
			return false

	var rename_error: Error = DirAccess.rename_absolute(temp_absolute, save_absolute)
	if rename_error != OK:
		last_error = "Could not finalize the new save: %s" % error_string(rename_error)
		if FileAccess.file_exists(BACKUP_PATH) and not FileAccess.file_exists(SAVE_PATH):
			DirAccess.copy_absolute(backup_absolute, save_absolute)
		_remove_if_exists(TEMP_PATH)
		return false

	return true


func load_game() -> Dictionary:
	last_error = ""
	var payload: Variant = _read_payload(SAVE_PATH)
	if payload is Dictionary:
		return payload

	payload = _read_payload(BACKUP_PATH)
	if payload is Dictionary:
		last_error = "Primary save was invalid; recovered the previous backup."
		return payload

	last_error = "No valid local save was found."
	return {}


func delete_save() -> bool:
	last_error = ""
	var save_ok: bool = _remove_if_exists(SAVE_PATH)
	var backup_ok: bool = _remove_if_exists(BACKUP_PATH)
	var temp_ok: bool = _remove_if_exists(TEMP_PATH)
	if not save_ok or not backup_ok or not temp_ok:
		last_error = "One or more local save files could not be deleted."
		return false
	return true


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH) or FileAccess.file_exists(BACKUP_PATH)


func _read_payload(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		return null
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		return null
	var source: String = file.get_as_text()
	file.close()

	var document: Variant = JSON.parse_string(source)
	if not (document is Dictionary):
		return null
	if int(document.get("schema_version", -1)) != SAVE_VERSION:
		return null
	var payload: Variant = document.get("payload")
	if not (payload is Dictionary):
		return null
	return payload


func _remove_if_exists(path: String) -> bool:
	if not FileAccess.file_exists(path):
		return true
	var absolute_path: String = ProjectSettings.globalize_path(path)
	return DirAccess.remove_absolute(absolute_path) == OK
