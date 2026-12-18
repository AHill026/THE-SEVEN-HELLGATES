extends Node

func _ready() -> void:
	var inventory := $Inventory as SHGInventoryService
	var dialogue := $Dialogue as SHGDialogueController
	assert(inventory.get_items().size() >= 7, "Inventory catalog should expose the categories' item set")
	assert(inventory.equip("weapon_ruinous_harvester"), "Known weapon should equip")
	var comparison := inventory.compare_items("weapon_ashen_blade", "weapon_ruinous_harvester")
	assert(not comparison.is_empty() and comparison.has("damage"), "Weapon comparison metrics missing")
	var use_result := inventory.use_consumable("consumable_ashen_vessel")
	assert(not use_result.is_empty() and use_result.remaining == 4, "Consumable charge did not decrement")
	inventory.save_inventory()
	assert(dialogue.start_dialogue({"id":"smoke", "skippable":true, "lines":[{"speaker":"Azrael","text":"The gate remembers.","duration_sec":0.1}]}), "Dialogue failed to start")
	dialogue.advance()
	assert(dialogue.phase == SHGDialogueController.Phase.IDLE, "Dialogue did not complete")
	print("[SHG-R07] inventory/dialogue smoke assertions passed")
	get_tree().quit(0)
