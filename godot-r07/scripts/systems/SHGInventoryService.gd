## SHG R0.7 inventory translation layer.
## Data-first catalog; deliberately independent of the R0.6 player controller.
class_name SHGInventoryService
extends Node

signal inventory_changed
signal item_equipped(slot: String, item_id: String)
signal consumable_used(item_id: String, effect: String, amount: float)

const CATEGORIES := ["Weapons", "Armor", "Relics & Artifacts", "Talismans & Runes", "Consumables", "Materials", "Progression"]
const ITEMS := {
	"weapon_ashen_blade": {"name":"Ashen Blade", "category":"Weapons", "slot":"weapon", "damage":34.0, "attack_speed":1.0, "stagger":24.0, "reach":2.2, "manifest_strike":0.0, "manifest_cooldown":0.0},
	"weapon_ruinous_harvester": {"name":"Ruinous Harvester", "category":"Weapons", "slot":"weapon", "damage":42.0, "attack_speed":0.78, "stagger":38.0, "reach":2.8, "manifest_strike":1.0, "manifest_cooldown":8.0},
	"armor_sovereign_crusader": {"name":"Sovereign Crusader Plate", "category":"Armor", "slot":"armor"},
	"armor_ashen_crusader": {"name":"Ashen Crusader Habit", "category":"Armor", "slot":"armor"},
	"armor_runic_eclipse": {"name":"Runic Eclipse Vestments", "category":"Armor", "slot":"armor"},
	"armor_crimson_oath": {"name":"Crimson Oath Vanguard", "category":"Armor", "slot":"armor"},
	"armor_divine_emperor": {"name":"Divine Emperor Regalia", "category":"Armor", "slot":"armor"},
	"relic_sovereign_seal": {"name":"Broken Sovereign Seal", "category":"Relics & Artifacts", "slot":"relic"},
	"rune_abyssal_cyan": {"name":"Abyssal Cyan Cross-Seal", "category":"Talismans & Runes", "slot":"rune"},
	"rune_crimson_wrath": {"name":"Crimson Wrath Brand", "category":"Talismans & Runes", "slot":"rune"},
	"rune_imperial_gold": {"name":"Imperial Gold Sigil", "category":"Talismans & Runes", "slot":"rune"},
	"rune_astral_violet": {"name":"Astral Violet Cipher", "category":"Talismans & Runes", "slot":"rune"},
	"consumable_ashen_vessel": {"name":"Sanctified Ashen Vessel", "category":"Consumables", "effect":"health", "amount":35.0, "max_charges":5},
	"consumable_wrath_censer": {"name":"Sovereign Wrath Censer", "category":"Consumables", "effect":"wrath", "amount":25.0, "max_charges":3},
	"consumable_vigor_draught": {"name":"Vigor Cinder Draught", "category":"Consumables", "effect":"stamina", "amount":40.0, "max_charges":3},
	"material_hellgate_ember": {"name":"Hellgate Embers", "category":"Materials"},
	"material_memory_fragment": {"name":"Recovered Memory Fragments", "category":"Materials"}
}

var quantities: Dictionary = {}
var equipped: Dictionary = {"weapon":"weapon_ashen_blade"}
var charges: Dictionary = {}
var save_path := "user://shg_inventory.cfg"

func _ready() -> void:
	_seed_inventory()
	load_inventory()

func _seed_inventory() -> void:
	for item_id in ITEMS:
		quantities[item_id] = 1 if ITEMS[item_id].category != "Consumables" else 0
	for item_id in ["consumable_ashen_vessel", "consumable_wrath_censer", "consumable_vigor_draught"]:
		charges[item_id] = int(ITEMS[item_id].max_charges)

func get_items(category: String = "") -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for item_id in ITEMS:
		var item: Dictionary = ITEMS[item_id].duplicate(true)
		if category.is_empty() or item.category == category:
			item["id"] = item_id
			item["quantity"] = int(quantities.get(item_id, 0))
			item["charges"] = int(charges.get(item_id, 0))
			result.append(item)
	return result

func add_item(item_id: String, amount: int = 1) -> bool:
	if not ITEMS.has(item_id) or amount <= 0: return false
	quantities[item_id] = int(quantities.get(item_id, 0)) + amount
	inventory_changed.emit()
	return true

func equip(item_id: String) -> bool:
	if not ITEMS.has(item_id): return false
	var item: Dictionary = ITEMS[item_id]
	if not item.has("slot") or int(quantities.get(item_id, 0)) <= 0: return false
	equipped[item.slot] = item_id
	item_equipped.emit(item.slot, item_id)
	inventory_changed.emit()
	return true

func compare_items(first_id: String, second_id: String) -> Dictionary:
	if not ITEMS.has(first_id) or not ITEMS.has(second_id): return {}
	var metrics := ["damage", "attack_speed", "stagger", "reach", "manifest_strike", "manifest_cooldown"]
	var comparison := {}
	for metric in metrics:
		comparison[metric] = {"first":float(ITEMS[first_id].get(metric, 0.0)), "second":float(ITEMS[second_id].get(metric, 0.0))}
	return comparison

func use_consumable(item_id: String) -> Dictionary:
	if not ITEMS.has(item_id) or ITEMS[item_id].category != "Consumables": return {}
	var available := int(charges.get(item_id, 0))
	if available <= 0: return {}
	charges[item_id] = available - 1
	var item: Dictionary = ITEMS[item_id]
	consumable_used.emit(item_id, str(item.effect), float(item.amount))
	inventory_changed.emit()
	return {"effect":str(item.effect), "amount":float(item.amount), "remaining":available - 1}

func load_inventory() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(save_path) != OK: return
	quantities = cfg.get_value("inventory", "quantities", quantities)
	equipped = cfg.get_value("inventory", "equipped", equipped)
	charges = cfg.get_value("inventory", "charges", charges)

func save_inventory() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("inventory", "quantities", quantities)
	cfg.set_value("inventory", "equipped", equipped)
	cfg.set_value("inventory", "charges", charges)
	var err := cfg.save(save_path)
	if err != OK: push_warning("SHG inventory save failed: %s" % error_string(err))
