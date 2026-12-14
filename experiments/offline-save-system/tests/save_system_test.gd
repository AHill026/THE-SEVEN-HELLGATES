extends SceneTree

const SaveManager = preload("res://scripts/save_manager.gd")


func _initialize() -> void:
	call_deferred("_run_tests")


func _run_tests() -> void:
	var manager = SaveManager.new()
	root.add_child(manager)

	if not manager.delete_save():
		_fail("Could not clear the isolated test save files.")

	var first_save: Dictionary = {
		"player": {"level": 1, "health": 100},
		"inventory": ["starter_sword"]
	}
	if not manager.save_game(first_save):
		_fail("Initial save failed: " + manager.last_error)
	if manager.load_game() != first_save:
		_fail("Loaded data did not match the initial save.")
	if not manager.has_save():
		_fail("has_save() did not detect the saved game.")

	var second_save: Dictionary = {
		"player": {"level": 2, "health": 75},
		"inventory": ["starter_sword", "limbo_crest"]
	}
	if not manager.save_game(second_save):
		_fail("Second save failed: " + manager.last_error)
	if manager.load_game() != second_save:
		_fail("The newest save was not loaded.")

	# Simulate a damaged primary save. The previous valid save must be recovered.
	var primary := FileAccess.open(SaveManager.SAVE_PATH, FileAccess.WRITE)
	if primary == null:
		_fail("Could not open primary save for the corruption-recovery test.")
	primary.store_string("{ this is not valid JSON")
	primary.close()

	if manager.load_game() != first_save:
		_fail("Backup recovery did not restore the previous valid save.")
	if not manager.last_error.contains("recovered"):
		_fail("Backup recovery did not report its recovery status.")

	if not manager.delete_save():
		_fail("Save cleanup failed: " + manager.last_error)
	if manager.has_save():
		_fail("Save files still exist after delete_save().")

	print("PASS: initial save and load")
	print("PASS: overwrite and latest-save selection")
	print("PASS: corrupt-primary backup recovery")
	print("PASS: delete and cleanup")
	print("SHG_OFFLINE_SAVE_TESTS: ALL PASS")
	quit(0)


func _fail(message: String) -> void:
	push_error("SHG_OFFLINE_SAVE_TESTS: " + message)
	quit(1)
