class_name KeywordPad
extends Node
## Tarjetas de palabras clave con mando: manteniendo L2/LT se abre la primera palabra clave de lo
## que está seleccionado y L1/LB - R1/RB pasan de una a otra; al soltar L2 se cierra.
## Keyword cards with a gamepad: holding L2/LT opens the first keyword of whatever is selected and
## L1/LB - R1/RB move between them; releasing L2 closes it.

const HOLD := 0.5          # cuánto hay que apretar el gatillo / how far the trigger has to go in
const RELEASE := 0.3

var _held := false
var _ids: Array[String] = []
var _i := 0
var _from: Control


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS


func _input(event: InputEvent) -> void:
	if event is InputEventJoypadMotion and (event as InputEventJoypadMotion).axis == JOY_AXIS_TRIGGER_LEFT:
		var v := (event as InputEventJoypadMotion).axis_value
		if not _held and v >= HOLD:
			_held = true
			_open()
		elif _held and v <= RELEASE:
			_held = false
			_close()
		return
	if not _held or not event is InputEventJoypadButton or not event.pressed:
		return
	var b := (event as InputEventJoypadButton).button_index
	if b == JOY_BUTTON_LEFT_SHOULDER or b == JOY_BUTTON_RIGHT_SHOULDER:
		# Mientras L2 está apretado, L1/R1 son solo para las tarjetas / While L2 is held, L1/R1 are only for the cards
		get_viewport().set_input_as_handled()
		if _ids.size() > 1:
			_i = wrapi(_i + (1 if b == JOY_BUTTON_RIGHT_SHOULDER else -1), 0, _ids.size())
			_show()


func _process(_delta: float) -> void:
	# Si la selección cambia con L2 apretado, la tarjeta pasa a la nueva carta
	# If the selection changes while L2 is held, the card moves to the new one
	if _held and get_viewport().gui_get_focus_owner() != _from:
		_open()


func _open() -> void:
	_from = get_viewport().gui_get_focus_owner()
	_ids = Keywords.ids_for(_from) if _from and _from.is_visible_in_tree() else ([] as Array[String])
	_i = 0
	if _ids.is_empty():
		Keywords.hide_tip()
		return
	_show()


func _show() -> void:
	if not is_instance_valid(_from):
		return
	Keywords.tip_node(get_tree()).show_one(_ids, _i, _from.get_global_rect())


func _close() -> void:
	_ids.clear()
	_from = null
	Keywords.hide_tip()
