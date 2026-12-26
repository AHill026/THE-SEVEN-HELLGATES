## SHG R0.7 immersive hub dialogue controller.
## One line at a time; never creates a persistent dialogue panel.
class_name SHGDialogueController
extends Node

signal line_changed(line: Dictionary)
signal dialogue_finished(sequence_id: String)
signal dialogue_cancelled(sequence_id: String)

enum Phase { IDLE, ENTERING, ACTIVE, EXITING }
const DEFAULT_DURATION := 3.8
var phase: Phase = Phase.IDLE
var sequence: Dictionary = {}
var line_index := -1
var elapsed := 0.0
var auto_advance := true

func start_dialogue(data: Dictionary) -> bool:
	if not data.has("id") or not data.has("lines") or data.lines.is_empty(): return false
	if phase != Phase.IDLE: cancel_dialogue()
	sequence = data.duplicate(true)
	line_index = -1
	phase = Phase.ENTERING
	_advance()
	return true

func _process(delta: float) -> void:
	if phase != Phase.ACTIVE: return
	elapsed += delta
	if auto_advance and elapsed >= float(_current_line().get("duration_sec", DEFAULT_DURATION)):
		_advance()

func advance() -> void:
	if phase == Phase.ACTIVE: _advance()

func _advance() -> void:
	line_index += 1
	var lines: Array = sequence.get("lines", [])
	if line_index >= lines.size():
		var finished_id := str(sequence.get("id", ""))
		phase = Phase.EXITING
		sequence.clear()
		line_index = -1
		phase = Phase.IDLE
		dialogue_finished.emit(finished_id)
		return
	elapsed = 0.0
	phase = Phase.ACTIVE
	line_changed.emit(_current_line())

func _current_line() -> Dictionary:
	var lines: Array = sequence.get("lines", [])
	if line_index < 0 or line_index >= lines.size(): return {}
	return lines[line_index]

func cancel_dialogue() -> void:
	if phase == Phase.IDLE: return
	var cancelled_id := str(sequence.get("id", ""))
	sequence.clear()
	line_index = -1
	elapsed = 0.0
	phase = Phase.IDLE
	dialogue_cancelled.emit(cancelled_id)

func skip() -> void:
	if bool(sequence.get("skippable", true)): cancel_dialogue()
