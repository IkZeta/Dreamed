class_name LifeEnding
extends CanvasLayer
## La cinemática de un final: enmarca su LifeStage a baja resolución con franjas de cine, música, la
## opción de saltarla y la frase con la que se cierra.
## An ending's cutscene: frames its LifeStage at low resolution with cinema bars, music, the option to
## skip it and the line it closes with.

signal finished

const SHRINK := 3
const BAR := 84.0

var stage: LifeStage
var _mat: ShaderMaterial
var _hint: Label
var _asked := -10.0
var _t := 0.0
var _closing := false


func _init(what: LifeStage) -> void:
	stage = what


func _ready() -> void:
	LifeRig.preload_all()
	layer = 35
	process_mode = Node.PROCESS_MODE_ALWAYS
	var black := ColorRect.new()
	black.color = Color.BLACK
	black.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(black)
	black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var view := PixelView.wrap(stage, SHRINK)
	_mat = ShaderMaterial.new()
	_mat.shader = preload("res://assets/shaders/life.gdshader")
	view.material = _mat
	add_child(view)
	view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	# Franjas de cine / Cinema bars
	for top in [true, false]:
		var bar := ColorRect.new()
		bar.color = Color.BLACK
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(bar)
		bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE if top else Control.PRESET_BOTTOM_WIDE)
		if top:
			bar.offset_bottom = BAR
		else:
			bar.offset_top = -BAR
	_hint = UITheme.label("ENDING_SKIP", 16, Color(UITheme.ASH, 0.8), "caps")
	_hint.modulate.a = 0.0
	add_child(_hint)
	_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 28)
	_hint.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_hint.grow_vertical = Control.GROW_DIRECTION_BEGIN
	Audio.play_music(stage.music, 0.4)


func _exit_tree() -> void:
	Audio.stop_loops()
	LifeRig.free_all()


func _process(delta: float) -> void:
	_t += delta
	if _closing:
		return
	stage.advance(delta)
	look()
	_hint.modulate.a = move_toward(_hint.modulate.a, 1.0 if _t - _asked < 2.5 else 0.0, delta * 4.0)
	if stage.t >= stage.length:
		_close()


## Los colores se apagan con los años / Colours fade with the years
func look() -> void:
	_mat.set_shader_parameter("sat", lerpf(stage.fading[0], stage.fading[1], clampf(stage.t / minf(stage.reveal, stage.length), 0.0, 1.0)))
	_mat.set_shader_parameter("fade", stage.fade())


## Se pide dos veces, para no perdérselo por un botón pulsado sin querer
## Asked twice, so it isn't missed because of an accidental press
func _unhandled_input(event: InputEvent) -> void:
	var press: bool = event.is_action_pressed("ui_accept") or event.is_action_pressed("ui_cancel") or event.is_action_pressed("interact")
	if not press or _closing:
		return
	get_viewport().set_input_as_handled()
	if _t - _asked < 2.5:
		_close()
	_asked = _t


## La última frase, y se acaba / The last line, and it's over
func _close() -> void:
	_closing = true
	Audio.stop_loops()
	_hint.modulate.a = 0.0
	var l := UITheme.label(stage.line, 36, UITheme.BONE, "italic")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.modulate.a = 0.0
	add_child(l)
	l.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	l.grow_vertical = Control.GROW_DIRECTION_BOTH
	var from := stage.fade()
	var tw := create_tween()
	tw.tween_method(func(f: float) -> void: _mat.set_shader_parameter("fade", f), from, 1.0, 1.0 * (1.0 - from) + 0.01)
	tw.tween_property(l, "modulate:a", 1.0, 1.2)
	tw.tween_interval(2.4)
	tw.tween_property(l, "modulate:a", 0.0, 1.2)
	tw.tween_callback(func() -> void: finished.emit())
