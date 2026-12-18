## SHG R0.7 transient subtitle presenter.
## UI is shown only while a dialogue line is active, then fades away.
class_name SHGDialogueSubtitle
extends CanvasLayer

@export var controller_path: NodePath
@export var fade_duration := 0.22
var controller: SHGDialogueController
var panel: PanelContainer
var speaker_label: Label
var body_label: Label
var fade_tween: Tween

func _ready() -> void:
	controller = get_node_or_null(controller_path) as SHGDialogueController
	_build_ui()
	visible = false
	if controller:
		controller.line_changed.connect(_show_line)
		controller.dialogue_finished.connect(_hide_line)
		controller.dialogue_cancelled.connect(_hide_line)

func _build_ui() -> void:
	panel = PanelContainer.new()
	panel.anchor_left = 0.12
	panel.anchor_right = 0.88
	panel.anchor_top = 0.76
	panel.anchor_bottom = 0.94
	panel.offset_left = 0
	panel.offset_right = 0
	panel.offset_top = 0
	panel.offset_bottom = 0
	add_child(panel)
	var stack := VBoxContainer.new()
	panel.add_child(stack)
	speaker_label = Label.new()
	speaker_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body_label = Label.new()
	body_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	stack.add_child(speaker_label)
	stack.add_child(body_label)

func _show_line(line: Dictionary) -> void:
	if fade_tween and fade_tween.is_running(): fade_tween.kill()
	speaker_label.text = str(line.get("speaker", line.get("character", "")))
	body_label.text = str(line.get("text", ""))
	modulate.a = 0.0
	visible = true
	fade_tween = create_tween()
	fade_tween.tween_property(self, "modulate:a", 1.0, fade_duration)

func _hide_line(_sequence_id: String) -> void:
	if fade_tween and fade_tween.is_running(): fade_tween.kill()
	fade_tween = create_tween()
	fade_tween.tween_property(self, "modulate:a", 0.0, fade_duration)
	fade_tween.finished.connect(func(): visible = false)
