class_name LonelyEnding
extends CanvasLayer
## Final solitario (ninguna amistad al máximo). Un primer plano, de medio torso para arriba, que no se
## separa de Kroker: se levanta cabizbajo y echa a andar, y ya no para. El mundo se funde a su
## alrededor —la ducha, el colegio, la pista, su cama, la calle bajo la lluvia, la oficina, su
## cumpleaños, el parque en otoño y en invierno— y él se funde de una edad a la siguiente sin dejar de
## andar, siempre solo entre gente que va acompañada. Al final solo queda niebla, y de pronto el suelo
## se acaba. Entonces, por primera vez, la cámara se aleja: era su velatorio, y no ha venido nadie.
## Todo es función del tiempo (Stage.t): se puede saltar a cualquier punto.
## Lonely ending (no friendship at its maximum). A close-up, from mid torso up, that never leaves
## Kroker: he gets up downcast and starts walking, and never stops. The world dissolves around him
## —the shower, school, the track, his bed, the street in the rain, the office, his birthday, the park
## in autumn and in winter— and he dissolves from one age into the next without breaking step, always
## alone among people who have company. In the end only fog is left, and suddenly the ground runs out.
## Then, for the first time, the camera pulls away: it was his own wake, and nobody came.
## Everything is a function of time (Stage.t): it can jump to any point.

signal finished

const SHRINK := 3
const BAR := 84.0

var stage: Stage
var _mat: ShaderMaterial
var _hint: Label
var _asked := -10.0
var _t := 0.0
var _closing := false


func _ready() -> void:
	LifeRig.preload_all()
	layer = 35
	process_mode = Node.PROCESS_MODE_ALWAYS
	var black := ColorRect.new()
	black.color = Color.BLACK
	black.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(black)
	black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stage = Stage.new()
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
	Audio.play_music("music_ending_alone", 0.4)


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
	if stage.t >= Stage.END:
		_close()


## Los colores se apagan con los años / Colours fade with the years
func look() -> void:
	_mat.set_shader_parameter("sat", lerpf(1.0, 0.42, clampf(stage.t / Stage.FALL, 0.0, 1.0)))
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


## "No vino nadie." y se acaba / "Nobody came." and it's over
func _close() -> void:
	_closing = true
	Audio.stop_loops()
	_hint.modulate.a = 0.0
	var l := UITheme.label("ENDING_ALONE_NOBODY", 36, UITheme.BONE, "italic")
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


## Un nodo que pinta lo que le digan / A node that paints whatever it's told
class Painter extends Node2D:
	var paint: Callable

	func _init(p: Callable) -> void:
		paint = p

	func _draw() -> void:
		paint.call(self)


## La vida entera, a baja resolución / A whole life, at low resolution
class Stage extends Control:
	const GY := 304.0          # línea de los pies / the feet line
	const XF := 2.6            # segundos de cada fundido / seconds each dissolve takes
	const FALL := 132.5
	const REVEAL := 135.2      # la cámara se aleja, con el clímax de la música / the camera pulls away, on the music's climax
	const Z := 2.5             # lo cerca que va el plano; igual que EndingParts.D, así el dibujo sale nítido / how close the shot is; same as EndingParts.D, so the art stays crisp
	const END := 155.6

	## Escenas: nombre, cuándo acaba, y en qué momento Kroker está en qué punto del decorado
	## Scenes: name, when it ends, and at what moment Kroker stands at which point of the set
	const SCENES := [
		["s0", 19.0, 8.0, 300.0, Color(0.92, 0.88, 1.0)],
		["s1", 29.5, 23.5, 640.0, Color(0.9, 1.0, 1.02)],
		["s2", 41.0, 29.5, 170.0, Color(1.0, 1.0, 0.96)],
		["s3", 52.0, 41.0, 260.0, Color(0.98, 0.98, 1.0)],
		["s4", 66.0, 56.5, 412.0, Color(0.74, 0.74, 0.92)],
		["s5", 79.0, 66.0, 120.0, Color(0.74, 0.78, 0.92)],
		["s6", 90.0, 79.0, 60.0, Color(0.92, 1.0, 1.0)],
		["s7", 101.5, 95.0, 662.0, Color(1.04, 0.94, 0.84)],
		["s8a", 110.5, 101.5, 170.0, Color(1.04, 0.94, 0.86)],
		["s8w", 119.0, 101.5, 170.0, Color(0.9, 0.94, 1.02)],
		["s9", 999.0, FALL, 1474.0, Color(0.7, 0.73, 0.82)],
	]
	## Edades: cuándo acaba de fundirse, zancada, paso (px/s), espalda, cabeza caída, qué lleva
	## Ages: when it finishes dissolving in, stride, pace (px/s), back, drooping head, what he carries
	const AGES := [
		{"id": "kidpj", "at": -9.0, "stride": 11.0, "pace": 33.0, "lean": 0.02, "droop": 0.21, "hold": ""},
		{"id": "kidwet", "at": 20.2, "stride": 11.0, "pace": 33.0, "lean": 0.02, "droop": 0.23, "hold": ""},
		{"id": "kid", "at": 30.6, "stride": 11.5, "pace": 34.0, "lean": 0.03, "droop": 0.21, "hold": "strap"},
		{"id": "teen", "at": 42.2, "stride": 17.0, "pace": 44.0, "lean": 0.05, "droop": 0.22, "hold": "pocket"},
		{"id": "suit", "at": 61.4, "stride": 22.0, "pace": 58.0, "lean": 0.02, "droop": 0.19, "hold": "case"},
		{"id": "forty", "at": 86.0, "stride": 21.0, "pace": 54.0, "lean": 0.03, "droop": 0.2, "hold": "case"},
		{"id": "mid", "at": 92.0, "stride": 18.0, "pace": 44.0, "lean": 0.04, "droop": 0.21, "hold": ""},
		{"id": "old", "at": 112.0, "stride": 13.0, "pace": 30.0, "lean": 0.09, "droop": 0.2, "hold": "cane"},
	]
	const HEAD_R := {"kidpj": 36.0, "kidwet": 36.0, "kid": 36.0, "teen": 32.0, "suit": 28.0, "forty": 28.0, "mid": 27.5, "old": 27.0}
	## Ratos en que se para: desde, hasta / Moments when he stops: from, to
	const STOPS := [[-5.0, 8.4], [17.6, 24.0], [56.0, 64.7], [94.8, 99.4], [FALL, 999.0]]
	const HZ := 60.0
	const BED := 134.0         # (la de adolescente, 96 más allá, bajo la ventana / the teenager's, 96 further, under the window)
	const BED2 := 230.0        # origen de la cama en el decorado / the bed's origin on the set
	const TABLE := 744.0
	const SHOWER := 640.0
	const GRAVE := 1560.0

	var t := 0.0
	var _dist := PackedFloat32Array()    # cuánto ha andado / how far he has walked
	var _phase := PackedFloat32Array()   # por dónde va el paso / where in the step he is
	var _back: Array[CanvasGroup] = []
	var _front: Array[CanvasGroup] = []
	var _hero: Array[CanvasGroup] = []
	var _crowd: Array[Painter] = []
	var _near: Array[Painter] = []
	var _last_g := 0.0
	var _done := {}
	var _loop := ""

	func _init() -> void:
		var d := 0.0
		var g := 0.12
		for i in int((END + 2.0) * HZ):
			var at := i / HZ
			_dist.append(d)
			_phase.append(g)
			var v: float = _mix(at, "pace") * _go(at)
			d += v / HZ
			g += v / LifeRig.cycle_len(_mix(at, "stride")) / HZ

	func _ready() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE
		for i in 2:
			_back.append(_group(_paint_back.bind(i)))
			_crowd.append(_people(_back[i], _paint_crowd.bind(i), Color(0.17, 0.18, 0.24), Color(0.4, 0.42, 0.52)))
		for i in 2:
			_hero.append(_group(_paint_hero.bind(i)))
		for i in 2:
			_front.append(_group(_paint_front.bind(i)))
			_near.append(_people(_front[i], _paint_near.bind(i), Color(0.04, 0.04, 0.06), Color(0.1, 0.1, 0.14)))

	## Cada escena y cada edad se pinta entera en su grupo, y es el grupo el que se funde: así, a
	## medio fundido, no se transparentan las piezas entre sí
	## Each scene and each age is painted whole in its group, and it's the group that dissolves: so,
	## mid-dissolve, the parts don't show through one another
	func _group(paint: Callable) -> CanvasGroup:
		var g := CanvasGroup.new()
		g.fit_margin = 60.0
		add_child(g)
		g.add_child(Painter.new(paint))
		return g

	func _people(parent: Node, paint: Callable, dark: Color, lite: Color) -> Painter:
		var p := Painter.new(paint)
		var m := ShaderMaterial.new()
		m.shader = preload("res://assets/shaders/crowd.gdshader")
		m.set_shader_parameter("dark", dark)
		m.set_shader_parameter("lite", lite)
		p.material = m
		parent.add_child(p)
		return p

	# --- El guion / The script -----------------------------------------------------------

	func _scene_at(at: float) -> int:
		for i in SCENES.size():
			if at < float(SCENES[i][1]) + XF * 0.5:
				return i
		return SCENES.size() - 1

	## 0 → 1 mientras se funde a la escena siguiente / 0 → 1 while it dissolves into the next scene
	func _scene_k(i: int) -> float:
		var e: float = SCENES[i][1]
		return smoothstep(e - XF * 0.5, e + XF * 0.5, t)

	## Edad de la que viene, edad a la que va y cuánto lleva / Age he's leaving, age he's reaching and how far along
	func _age_at(at: float) -> Array:
		for i in range(AGES.size() - 1, 0, -1):
			var e: float = AGES[i]["at"]
			if at >= e:
				return [i, i, 0.0]
			if at > e - XF:
				return [i - 1, i, smoothstep(e - XF, e, at)]
		return [0, 0, 0.0]

	func _mix(at: float, key: String) -> float:
		var a := _age_at(at)
		return lerpf(AGES[a[0]][key], AGES[a[1]][key], a[2])

	## 1 andando, 0 parado / 1 walking, 0 standing
	func _go(at: float) -> float:
		var k := 1.0
		for s: Array in STOPS:
			var hard: float = 0.15 if s[0] == FALL else 0.9
			k = minf(k, maxf(1.0 - smoothstep(float(s[0]) - hard, float(s[0]), at), smoothstep(float(s[1]), float(s[1]) + 0.9, at)))
		return k

	func _table(arr: PackedFloat32Array, at: float) -> float:
		var f := clampf(at * HZ, 0.0, arr.size() - 1.001)
		return lerpf(arr[int(f)], arr[int(f) + 1], f - floorf(f))

	func _hx() -> float:
		return _r(size.x * 0.45)

	## Punto del decorado i que cae en el borde izquierdo de la pantalla / Point of set i at the left edge of the screen
	func _left(i: int) -> float:
		var s: Array = SCENES[i]
		var x: float = float(s[3]) + _table(_dist, t) - _table(_dist, float(s[2])) - _hx()
		if s[0] == "s9":
			x -= smoothstep(REVEAL + 7.0, END, t) * 300.0     # la cámara vuelve por las sillas vacías / the camera drifts back over the empty chairs
		return x

	## Redondeo al píxel de la vista, no al de la escena: de cerca, uno de la escena son varios
	## Rounds to the view's pixel, not the scene's: up close, one of the scene's is several
	func _r(v: float) -> float:
		return roundf(v * Z) / Z

	## La cámara: va pegada a su cuello, sin enseñar nada por debajo de medio torso, y solo se aleja al final
	## The camera: it sticks to his neck, showing nothing below mid torso, and only pulls away at the end
	func _camera() -> Transform2D:
		var o := _pose(0, minf(t, FALL - 0.06))
		var bones: Array = o["bones"]
		# Le sigue con un poco de retraso, como quien lleva la cámara al hombro
		# It follows with a slight delay, as if someone were carrying the camera
		var neck := Vector2.ZERO
		for k in 6:
			var p := _pose(0, clampf(t - k * 0.09, 0.0, FALL - 0.06))
			neck += (p["at"] + LifeRig.neck_rest(p["id"], p)) / 6.0
		var lie := _key(t, [[3.5, 1.0], [5.6, 0.0], [57.5, 0.0], [59.0, 1.0], [62.1, 1.0], [63.7, 0.0]])
		var low := size.y - 28.0
		var zoom := Z
		var at := Vector2(size.x * 0.44, low - float(bones[0]) * 0.5 * Z)
		if t < 9.5:
			at = at.lerp(Vector2(size.x * 0.52, low - 74.0), lie)
		elif t > 56.0 and t < 65.0:
			zoom = lerpf(Z, 1.9, lie)
			at = at.lerp(Vector2(size.x * 0.46, low - 46.0), lie)
		# En la ducha se abre un poco, para que se vea caer el agua / In the shower it opens up a little, so the falling water shows
		var wet := smoothstep(17.7, 18.9, t) * (1.0 - smoothstep(24.6, 27.4, t))
		zoom -= 0.5 * wet
		at.y = lerpf(at.y, low - 44.0, wet)
		if t > REVEAL:
			var k := smoothstep(0.0, 1.0, clampf((t - REVEAL) / 9.0, 0.0, 1.0))
			zoom = Z * pow(0.5, k)
			neck = neck.lerp(Vector2(_hx() + 46.0, 232.0 + _y()), k)
			at = at.lerp(Vector2(size.x * 0.5, 180.0 + _y()), k)
		var jolt := t - FALL - 1.35
		if jolt > 0.0 and jolt < 0.5:
			at.y += sin(jolt * 60.0) * 5.0 * (1.0 - jolt * 2.0)
		return Transform2D(0.0, Vector2(zoom, zoom), 0.0, (at - neck * zoom).round())

	## La niebla que esconde dónde está / The fog hiding where he is
	func _fog() -> float:
		return 1.0 - smoothstep(REVEAL + 0.2, REVEAL + 5.0, t)

	func fade() -> float:
		return maxf(1.0 - smoothstep(0.3, 2.6, t), smoothstep(END - 2.6, END - 0.2, t))

	func advance(delta: float) -> void:
		t += delta
		_sounds()
		refresh()

	func refresh() -> void:
		var i := _scene_at(t)
		var k := _scene_k(i)
		var a := _age_at(t)
		for q in 2:
			for g: CanvasGroup in [_back[q], _front[q]]:
				g.visible = q == 0 or k > 0.0
				g.self_modulate.a = 1.0 if q == 0 and g == _back[q] else (1.0 - k if q == 0 else k)
			_hero[q].visible = (q == 0 or float(a[2]) > 0.0) and t < FALL + 1.6
		# El de debajo se va cuando el de encima ya está: nunca se ve a través de él
		# The one underneath leaves once the one on top is in: you never see through him
		_hero[0].self_modulate.a = 1.0 - smoothstep(0.55, 1.0, float(a[2]))
		_hero[1].self_modulate.a = smoothstep(0.0, 0.6, float(a[2]))
		var cam := _camera()
		# A mitad de camino los píxeles no casan: se suaviza / Halfway through the pixels don't line up: it's smoothed
		var soft := TEXTURE_FILTER_LINEAR if cam.get_scale().x < Z - 0.01 else TEXTURE_FILTER_NEAREST
		for arr: Array in [_back, _front, _hero]:
			for g: CanvasGroup in arr:
				g.transform = cam
				g.texture_filter = soft
				for c in g.get_children():
					(c as Node2D).queue_redraw()

	func jump(to: float) -> void:
		t = to
		refresh()

	# --- Sonido / Sound ------------------------------------------------------------------

	func _once(id: String, at: float, sound: String, db: float, pitch := 1.0) -> void:
		if t >= at and t < at + 0.5 and not _done.has(id):
			_done[id] = true
			Audio.play(sound, db, 0.04, pitch)

	func _sounds() -> void:
		var g := _table(_phase, t)
		if int(g * 2.0) != int(_last_g * 2.0) and _go(t) > 0.3:
			var wet: bool = SCENES[_scene_at(t)][0] in ["s1", "s5", "s9"]
			Audio.play("land", -25.0, 0.12, 1.15 if wet else 0.8)
		_last_g = g
		_once("up", 3.9, "blanket", -12.0, 0.85)
		_once("off", 6.4, "blanket", -16.0, 1.0)
		_once("bell", 30.5, "bell", -20.0, 0.9)
		_once("ball", 35.9, "pillow", -14.0, 1.5)
		_once("sit", 56.9, "blanket", -14.0, 0.8)
		_once("lie", 58.75, "blanket", -12.0, 0.75)
		_once("up2", 62.3, "blanket", -14.0, 0.85)
		_once("hop", 8.3, "land", -17.0, 0.8)
		_once("tuck", 59.0, "blanket", -15.0, 1.0)
		_once("puff", 97.0, "puff", -12.0, 0.8)
		_once("trip", FALL + 0.1, "hole_fall", -12.0, 0.65)
		_once("thud", FALL + 1.35, "land", -4.0, 0.5)
		_once("cane", FALL + 1.75, "wood_clack", -14.0, 0.9)      # el bastón, contra el suelo / the cane, hitting the ground
		_once("cane2", FALL + 1.93, "wood_clack", -21.0, 1.05)
		var loops := {"s1": "amb_rain", "s2": "amb_school", "s5": "amb_rain", "s9": "amb_rain"}
		var want: String = loops.get(SCENES[_scene_at(t)][0], "")
		if want != _loop:
			if _loop != "":
				Audio.set_loop(_loop, false)
			_loop = want
			if want != "":
				Audio.set_loop(want, true, -16.0)

	# --- Dibujo / Drawing ----------------------------------------------------------------

	func _y() -> float:
		return size.y - 360.0

	## Capa que se repite, con su profundidad / A repeating layer, with its depth
	func _layer(ci: CanvasItem, tex_name: String, x: float, depth := 1.0, loop := true, mod := Color.WHITE) -> void:
		var tx := LifeRig.tex(tex_name)
		var dim := tx.get_size() / EndingParts.D
		var top: float = EndingParts.AT[tex_name].y / EndingParts.D
		var at := -_r(x * depth)
		if loop:
			at = fposmod(at, dim.x) - dim.x
		while at < size.x:
			if at + dim.x > 0.0:
				ci.draw_texture_rect(tx, Rect2(at, top + _y(), dim.x, dim.y), false, mod)
			at += dim.x
			if not loop:
				break

	func _prop(ci: CanvasItem, prop: String, x: float, y := GY, mod := Color.WHITE, sc := Vector2.ONE) -> void:
		ci.draw_set_transform(Vector2(_r(x), _r(y + _y())), 0.0, sc / EndingParts.D)
		ci.draw_texture(LifeRig.tex(prop), EndingParts.AT[prop], mod)
		ci.draw_set_transform(Vector2.ZERO)

	func _glow(ci: CanvasItem, x: float, y: float, w: float, h: float, col: Color) -> void:
		ci.draw_texture_rect(DreamBackground.soft_texture(), Rect2(x - w * 0.5, y - h * 0.5 + _y(), w, h), false, col)

	func _px(ci: CanvasItem, x: float, y: float, w: float, h: float, col: Color) -> void:
		ci.draw_rect(Rect2(_r(x), _r(y + _y()), w, h), col)

	func _which(q: int) -> int:
		return mini(_scene_at(t) + q, SCENES.size() - 1)

	func _paint_back(ci: CanvasItem, q: int) -> void:
		var i := _which(q)
		var id: String = SCENES[i][0]
		var x := _left(i)
		ci.draw_rect(Rect2(Vector2.ZERO, size), Color("0c0a10"))
		match id:
			"s0":
				_layer(ci, "s0_mid", x, 1.0, false)
				_prop(ci, "bed_front", BED - x)
				for k in 40:      # motas en la luz / motes in the light
					var f := fposmod(t * 0.03 + k * 0.137, 1.0)
					_px(ci, 380 + (k * 37) % 190 - x + sin(t * 0.6 + k) * 6.0, 80 + f * 200, 0.8, 0.8, Color(1, 0.9, 0.75, 0.7 * sin(f * PI)))
			"s1":
				_layer(ci, "s1_mid", x)
				for k in 3:
					_glow(ci, 106 + k * 130 - x, 104, 110, 100, Color(1, 1, 1, 0.05 + 0.03 * sin(t * 1.3 + k)))
				_prop(ci, "shower_head", SHOWER + 2.0 - x, 98)
				_shower(ci, x, true)
			"s2":
				_layer(ci, "s2_mid", x)
			"s3":
				_layer(ci, "s3_far", x, 0.3)
				_layer(ci, "s3_mid", x)
			"s4":
				_window_sky(ci, 300.0 - x)
				_layer(ci, "s4_mid", x)
				_prop(ci, "bed_front", BED2 - x)
				if not _in_bed():
					_quilt(ci, "quilt_teen", BED2 - x, 30.0, 0.0, 1.0)
			"s5":
				_layer(ci, "s5_mid", x)
				_rain(ci, 200, 0.25, 7.0, 0.7)
			"s6":
				_layer(ci, "s6_mid", x)
				# Un fluorescente que parpadea / A flickering fluorescent tube
				if fposmod(t * 1.7, 3.0) < 0.14:
					ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.08, 0.1, 0.22))
			"s7":
				_layer(ci, "s7_mid", x)
				var cx := TABLE - x
				_lamp(ci, cx)
				for c: float in [-52.0, 6.0, 60.0]:
					_prop(ci, "chair", cx + c, 268)
				_prop(ci, "table", cx, 274)
				var lit := 1.0 - smoothstep(97.0, 97.15, t)
				if lit > 0.0:
					var fl := sin(t * 19.0) + sin(t * 31.0) * 0.5
					var lean := smoothstep(96.6, 97.0, t) * 4.0
					_glow(ci, cx, 150, 260, 210, Color(1.0, 0.76, 0.4, (0.34 + 0.02 * fl)))
					_px(ci, cx - 2 + lean, 141 - fl * 0.6, 4, 8 + fl * 0.6, Color("f09a34"))
					_px(ci, cx - 1 + lean, 139 - fl * 0.6, 2, 4, Color("f0b850"))
					_px(ci, cx - 1 + lean * 0.5, 144, 2, 4, Color("fff4c8"))
				else:
					for k in 7:
						var f := (t - 97.0) * 0.5 - k * 0.09
						if f > 0.0 and f < 1.0:
							_px(ci, cx + sin(f * 8.0 + k) * 5.0 * f, 146 - f * 74.0, 2, 3, Color(0.85, 0.87, 0.95, 0.55 * (1.0 - f)))
			"s8a", "s8w":
				_layer(ci, id + "_far", x, 0.32)
				_layer(ci, id + "_mid", x)
			"s9":
				if t < REVEAL:      # todavía no se sabe dónde está / it isn't known yet where he is
					_layer(ci, "s9_fog", x, 0.5)
					_mist(ci, x, 0.7, 150.0, 0.16)
					return
				_layer(ci, "s9_far", x, 0.3)
				_layer(ci, "s9_mid", x, 1.0, false)
				_prop(ci, "headstone", GRAVE - x, 290)
				_prop(ci, "mound", GRAVE + 250 - x, 300)
				_prop(ci, "wreath", GRAVE - 92 - x, 296)
				_prop(ci, "easel", GRAVE + 116 - x, 298)
				# Su retrato: la única cara conocida / His portrait: the only familiar face
				ci.draw_set_transform(Vector2(_r(GRAVE + 111 - x), 236 + _y()), 0.0, Vector2(0.72, 0.72) / EndingParts.D)
				ci.draw_texture(LifeRig.tex("head_old"), EndingParts.AT["head_old"])
				ci.draw_set_transform(Vector2.ZERO)
				_px(ci, GRAVE + 91 - x, 233, 50, 19, Color("4c4a4c"))
				_px(ci, GRAVE + 100 - x, 231, 22, 4, Color("7a5048"))
				_prop(ci, "ribbon", GRAVE + 116 - x, 298)
				var low := smoothstep(118.0, END, t)
				for c: float in [82.0, 158.0]:
					_prop(ci, "candle", GRAVE + c - x, 302, Color.WHITE, Vector2(1.0, 1.0 - 0.5 * low))
					var fy := 302.0 - 26.0 * (1.0 - 0.5 * low)
					_glow(ci, GRAVE + c - x, fy - 4, 110, 90, Color(1.0, 0.75, 0.4, 0.26 + 0.03 * sin(t * 13.0 + c)))
					_px(ci, GRAVE + c - x - 1, fy - 6 + sin(t * 17.0 + c) * 0.7, 2, 6, Color("f0a83c"))
				for k in 8:
					_prop(ci, "folding", 1052 + k * 54 - x, 296)
				_prop(ci, "pit", GRAVE - x, GY)
				_mist(ci, x, 0.5, 250.0, 0.16)
				if _fog() > 0.0:
					_layer(ci, "s9_fog", x, 0.5, true, Color(1, 1, 1, _fog()))

	func _lamp(ci: CanvasItem, cx: float) -> void:
		var dim := 1.0 - 0.8 * smoothstep(97.1, 98.2, t)
		ci.draw_line(Vector2(cx, 0), Vector2(cx, 84 + _y()), Color("15121c"), 2.0)
		ci.draw_colored_polygon(PackedVector2Array([Vector2(cx - 32, 108 + _y()), Vector2(cx - 13, 84 + _y()), Vector2(cx + 13, 84 + _y()), Vector2(cx + 32, 108 + _y())]), Color("15121c"))
		ci.draw_colored_polygon(PackedVector2Array([Vector2(cx - 29, 106 + _y()), Vector2(cx - 12, 86 + _y()), Vector2(cx + 12, 86 + _y()), Vector2(cx + 29, 106 + _y())]), Color("a87a3e"))
		ci.draw_line(Vector2(cx - 26, 104 + _y()), Vector2(cx - 11, 87 + _y()), Color("d8aa60"), 2.0)
		_px(ci, cx - 12, 106, 24, 4, Color("fff0c0", dim))
		_glow(ci, cx, 150, 420, 330, Color(1.0, 0.82, 0.5, 0.28 * dim))

	## El cielo tras la ventana: los años pasan en unos segundos / The sky behind the window: years go by in seconds
	func _window_sky(ci: CanvasItem, x: float) -> void:
		var r := Rect2(x, 40 + _y(), 156, 136)
		var d := _daylight()
		var top := Color("141a38").lerp(Color("6e8cc0"), d)
		var low := Color("3a3a66").lerp(Color("e0c8b8"), d)
		ci.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([top, top, low, low]))
		for k in 16:
			ci.draw_rect(Rect2(x + (k * 41) % 150, 46 + (k * 29) % 90 + _y(), 1, 1), Color(1, 1, 1, 0.8 * (1.0 - d)))
		var a := _days() * TAU
		for s: Array in [[a, Color("ffe8a8"), 11.0], [a + PI, Color("e8ecf4"), 8.0]]:
			var p := Vector2(x + 78 - cos(float(s[0]) - PI * 0.5) * 90.0, 170 + _y() - sin(float(s[0]) - PI * 0.5) * 104.0)
			if r.grow(-6).has_point(p):
				ci.draw_circle(p.round(), s[2], s[1])
		for k in 5:
			ci.draw_rect(Rect2(x + k * 34, 150 - (k * 17) % 30 + _y(), 30, 60), Color("20243e").lerp(Color("5a6484"), d))

	## Vueltas de sol mientras duerme / Turns of the sun while he sleeps
	func _days() -> float:
		return 0.12 + smoothstep(58.6, 62.2, t) * 6.38

	func _daylight() -> float:
		return clampf(0.5 - cos(_days() * TAU) * 0.75, 0.0, 1.0)

	func _in_bed() -> bool:
		return t > 57.6 and t < 63.6

	## El chorro: por detrás de él y por delante. Se corta en su cabeza, salpica y arrastra la espuma
	## The jet: behind him and in front. It breaks on his head, splashes and washes the foam away
	func _shower(ci: CanvasItem, x: float, behind: bool) -> void:
		var on := 1.0 - smoothstep(23.6, 24.1, t)
		var sx := SHOWER + 2.0 - x
		if on > 0.0:
			for k in 240:
				if (k % 2 == 0) != behind:
					continue
				var f := fposmod(t * 2.9 + k * 0.618, 1.0)
				var side := ((k * 7) % 41 - 20) / 20.0
				var px := side * (21.0 + f * 24.0)
				var stop := 1.0 if behind or absf(px) > 37.0 else (0.27 + 0.2 * side * side)
				if f < stop:
					var a := Vector2(sx + px, 101.0 + f * 130.0 + _y())
					ci.draw_line(a, a + Vector2(side * 2.4, 13.0), Color(0.88, 0.96, 1.0, (0.5 if behind else 0.75) * on), 1.0)
		if behind:
			return
		if on > 0.0:
			for k in 40:      # la corona de salpicaduras / the crown of splashes
				var f := fposmod(t * 2.4 + k * 0.21, 1.0)
				var a := -PI * (0.04 + 0.92 * fposmod(k * 0.37, 1.0))
				_px(ci, sx + cos(a) * (30.0 + f * 24.0), 146 + sin(a) * (24.0 + f * 15.0) + f * f * 44.0, 1.5, 1.5, Color(0.94, 0.99, 1.0, 0.9 * (1.0 - f) * on))
		# La espuma, que se va deshaciendo y le resbala / The foam, dissolving and sliding down
		var foam := 1.0 - smoothstep(20.6, 23.2, t)
		if foam > 0.0:
			_prop(ci, "foam", sx + 4.0, 146.0 + 6.0 * (1.0 - foam), Color(1, 1, 1, minf(1.0, foam * 1.6)), Vector2(1.0, 0.45 + 0.55 * foam))
			for k in 5:
				var f := fposmod(t * 0.55 + k * 0.2, 1.0)
				ci.draw_circle(Vector2(sx - 34.0 + k * 15.0 + sin(k * 3.0) * 3.0, 138.0 + f * 66.0 + _y()), 2.6 * (1.0 - f * 0.5), Color(0.95, 0.98, 1.0, 0.9 * foam))
		for k in 9:           # y el agua le corre por la cara / and the water runs down his face
			var f := fposmod(t * 1.1 + k * 0.29, 1.0)
			_px(ci, sx - 22 + k * 7.0 + sin(f * 5.0 + k) * 1.5, 150 + f * 50.0, 1.0, 5, Color(0.92, 0.98, 1.0, 0.7 * on))

	func _rain(ci: CanvasItem, n: int, slant: float, len_px: float, speed: float) -> void:
		for k in n:
			var f := fposmod(t * speed * (1.0 + (k % 5) * 0.08) + k * 0.618, 1.0)
			var px := fposmod(k * 73.3 - f * 360.0 * slant - _table(_dist, t) * 0.9, size.x + 60.0) - 30.0
			var a := Vector2(px, f * 400.0 - 40.0 + _y())
			ci.draw_line(a, a + Vector2(-slant * len_px * 1.4, len_px * 1.6), Color(0.75, 0.82, 0.93, 0.34), 0.8)

	func _splashes(ci: CanvasItem) -> void:
		for k in 34:
			var f := fposmod(t * 1.9 + k * 0.37, 1.0)
			var px := fposmod(k * 57.0 + floorf(t * 1.9 + k * 0.37) * 131.0 - _table(_dist, t), size.x)
			var py := 296.0 + (k * 13) % 34
			_px(ci, px - f * 3.0, py, 1 + f * 6.0, 1, Color(0.8, 0.87, 0.96, 0.5 * (1.0 - f)))
			if f < 0.5:
				_px(ci, px, py - 3.0 * sin(f * TAU), 1, 1, Color(0.9, 0.95, 1.0, 0.7))

	func _mist(ci: CanvasItem, x: float, depth: float, y: float, a: float) -> void:
		for k in 9:
			var px := fposmod(k * 190.0 - x * depth + t * (6.0 + k % 3 * 3.0), size.x + 500.0) - 250.0
			_glow(ci, px, y + (k % 3) * 16, 420, 90, Color(0.75, 0.79, 0.86, a))

	# --- Los demás, siempre acompañados / Everyone else, always with company -------------------

	func _person(ci: CanvasItem, who: String, head: int, x: float, o: Dictionary) -> void:
		if x < -160.0 or x > size.x + 160.0:
			return
		o["head"] = "head_crowd%d" % head
		o["t"] = t + x * 0.01 + head
		o["droop"] = o.get("droop", 0.02)
		LifeRig.draw(ci, who, Vector2(_r(x), float(o.get("y", GY - 6.0)) + _y()), o)

	## Gente que anda: "v" es su velocidad en el mundo (negativa, hacia la izquierda)
	## Walking people: "v" is their speed in the world (negative, towards the left)
	func _walker(ci: CanvasItem, i: int, who: String, head: int, wx: float, t0: float, v: float, o: Dictionary) -> void:
		var stride: float = o.get("stride", 21.0)
		o["stride"] = stride
		o["phase"] = absf(v) * t / LifeRig.cycle_len(stride) + wx * 0.013
		o["face"] = -1.0 if v < 0.0 else 1.0
		_person(ci, who, head, wx + v * (t - t0) - _left(i), o)

	func _paint_crowd(ci: CanvasItem, q: int) -> void:
		var i := _which(q)
		var x := _left(i)
		match String(SCENES[i][0]):
			"s2":
				# Corrillos en las taquillas / Little groups by the lockers
				for g: Array in [[70.0, "kid", 0, "teen", 1], [330.0, "teen", 2, "kid", 1], [560.0, "kid", 2, "kid", 0], [830.0, "teen", 1, "teen", 0]]:
					_person(ci, g[1], g[2], g[0] - x, {"mv": 0.0, "hold": "talk", "y": 294.0, "size": 0.96})
					_person(ci, g[3], g[4], float(g[0]) + 62.0 - x, {"mv": 0.0, "face": -1.0, "y": 294.0, "size": 0.96})
				_walker(ci, i, "kid", 1, 700, 30.0, -40.0, {"stride": 14.0, "y": 298.0})
				_walker(ci, i, "teen", 2, 752, 30.0, -40.0, {"stride": 17.0, "y": 298.0, "hold": "talk"})
			"s3":
				# Le adelantan corriendo, de dos en dos / They run past him, two by two
				for g: Array in [[-60.0, 41.5, 150.0], [-420.0, 41.5, 165.0], [-980.0, 41.5, 172.0]]:
					for p in 2:
						_walker(ci, i, "teen", (p + int(g[2])) % 3, float(g[0]) - p * 52.0, g[1], g[2], {"stride": 32.0, "run": 1.0, "lean": 0.24, "y": 292.0 + p * 3.0, "size": 0.94})
			"s5":
				for g: Array in [[560.0, -46.0, 0, 2], [900.0, -52.0, 1, 0], [-160.0, 84.0, 2, 1], [1240.0, -44.0, 0, 2]]:
					_walker(ci, i, "suit", g[2], g[0], 66.0, g[1], {"hold": "umbrella", "y": 294.0, "size": 0.97})
					_walker(ci, i, "forty", g[3], float(g[0]) + 40.0, 66.0, g[1], {"y": 295.0, "size": 0.95})
			"s6":
				for g: Array in [[232.0, 0, 2], [494.0, 1, 0], [752.0, 2, 1]]:
					_person(ci, "suit", g[1], float(g[0]) - x, {"mv": 0.0, "hold": "talk", "y": 292.0, "size": 0.96})
					_person(ci, "forty", g[2], float(g[0]) + 66.0 - x, {"mv": 0.0, "face": -1.0, "hold": "phone", "y": 292.0, "size": 0.94})
				_walker(ci, i, "suit", 2, 640, 80.0, -56.0, {"hold": "case", "y": 298.0})
			"s8a":
				_couple(ci, 380.0 - x, 1, 2)
				# Una familia que viene de frente / A family coming the other way
				_walker(ci, i, "suit", 0, 520, 102.0, -30.0, {"stride": 19.0, "y": 296.0})
				_walker(ci, i, "kid", 1, 572, 102.0, -30.0, {"stride": 11.0, "y": 298.0, "size": 0.72, "droop": -0.2})
				_walker(ci, i, "forty", 2, 622, 102.0, -30.0, {"stride": 19.0, "y": 296.0, "size": 0.95})
			"s8w":
				_couple(ci, 700.0 - x, 0, 2)
				# Una pareja de ancianos, del brazo / An old couple, arm in arm
				_walker(ci, i, "old", 0, 900, 112.0, -18.0, {"stride": 13.0, "lean": 0.16, "y": 297.0})
				_walker(ci, i, "old", 2, 930, 112.0, -18.0, {"stride": 13.0, "lean": 0.16, "y": 297.0, "size": 0.94})

	## Una pareja parada, muy juntos / A couple standing still, very close
	func _couple(ci: CanvasItem, x: float, a: int, b: int) -> void:
		_person(ci, "suit", a, x - 25.0, {"mv": 0.0, "hold": "talk", "y": 298.0, "droop": 0.1, "size": 1.0})
		_person(ci, "suit", b, x + 25.0, {"mv": 0.0, "hold": "phone", "face": -1.0, "y": 298.0, "droop": -0.08, "size": 0.93})

	## Muy cerca de la cámara, sombras que cruzan / Right by the camera, shadows crossing
	func _paint_near(ci: CanvasItem, q: int) -> void:
		var i := _which(q)
		match String(SCENES[i][0]):
			"s2":
				_walker(ci, i, "teen", 0, 820, 33.0, -90.0, {"stride": 26.0, "y": 372.0, "size": 1.5})
				_walker(ci, i, "kid", 1, 900, 33.0, -90.0, {"stride": 24.0, "y": 372.0, "size": 1.5})
			"s5":
				_walker(ci, i, "suit", 0, 1700, 67.0, -110.0, {"stride": 28.0, "y": 392.0, "size": 1.55, "hold": "case"})
				_walker(ci, i, "forty", 1, 1790, 67.0, -110.0, {"stride": 28.0, "y": 392.0, "size": 1.5})
			"s6":
				_walker(ci, i, "suit", 1, 1010, 80.0, -100.0, {"stride": 28.0, "y": 388.0, "size": 1.5})

	func _paint_front(ci: CanvasItem, q: int) -> void:
		var i := _which(q)
		var x := _left(i)
		match String(SCENES[i][0]):
			"s0":
				# Respira debajo; al incorporarse le resbala hasta el regazo, y luego lo aparta
				# It breathes over him; as he sits up it slides to his lap, and then he pushes it aside
				var up := _key(t, [[3.7, 0.0], [4.7, 0.7], [6.3, 0.7], [6.9, 1.0]])
				_quilt(ci, "quilt_kid", BED - x, 36.0, (9.0 + sin(t * 2.1) * 0.8) * (1.0 - up), up)
			"s1":
				_shower(ci, x, false)
				_prop(ci, "shower_glass", SHOWER - x, 203)
				for k in 9:
					var f := fposmod(t * 0.11 + k * 0.111, 1.0)
					_glow(ci, 540 + (k * 67) % 220 - x + sin(t * 0.5 + k) * 20.0, 310 - f * 260.0, 190 + f * 130.0, 130 + f * 60.0, Color(0.9, 0.96, 0.98, 0.3 * sin(f * PI)))
			"s2":
				# Una bola de papel, por la espalda / A paper ball, from behind
				var b := (t - 35.0) / 0.9
				if b > 0.0 and b < 1.9:
					var p := Vector2(lerpf(-20.0, _hx() - 26.0, b), 150.0 - sin(b * PI) * 60.0 - 8.0 * b) if b < 1.0 else Vector2(_hx() - 26.0 - (b - 1.0) * 46.0, 142.0 + (b - 1.0) * (b - 1.0) * 196.0)
					_px(ci, p.x - 5, p.y - 5, 11, 11, Color("15121c"))
					_px(ci, p.x - 4, p.y - 4, 9, 9, Color("e4e0d4"))
					_px(ci, p.x - 2, p.y - 1, 5, 1, Color("a8a498"))
					_px(ci, p.x, p.y - 3, 1, 5, Color("a8a498"))
			"s3":
				for k in 14:
					var f := fposmod(t * 0.35 + k * 0.071, 1.0)
					_px(ci, size.x * (1.1 - f * 1.3) + sin(k) * 40.0, 120 + (k * 31) % 190 + sin(f * 9.0 + k) * 8.0, 5, 1, Color(1, 1, 1, 0.22))
			"s4":
				if _in_bed():
					var o := _key(t, [[58.5, 0.0], [59.3, 1.0], [62.1, 1.0], [62.9, 0.3], [63.5, 0.0]])
					_quilt(ci, "quilt_teen", BED2 - x, lerpf(32.0, 28.0, smoothstep(59.0, 61.4, t)), (9.0 + sin(t * 3.0) * 0.8) * o, 1.0 - o)
				var n := 0.42 * (1.0 - _daylight())
				ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.05, 0.16, n))
				if _daylight() > 0.4:     # la luz de la ventana barre el cuarto / the window's light sweeps the room
					var sx := 378.0 - x
					var dx := cos(_days() * TAU) * 160.0
					var al := (_daylight() - 0.4) * 0.22
					ci.draw_polygon(PackedVector2Array([Vector2(sx - 66, 50 + _y()), Vector2(sx + 66, 50 + _y()), Vector2(sx + 60 + dx, 350 + _y()), Vector2(sx - 110 + dx, 350 + _y())]), PackedColorArray([Color(1, 0.86, 0.66, al), Color(1, 0.86, 0.66, al), Color(1, 0.86, 0.66, 0), Color(1, 0.86, 0.66, 0)]))
			"s5":
				_splashes(ci)
				_rain(ci, 260, 0.3, 11.0, 1.25)
			"s6":
				# Las hojas del calendario vuelan / The calendar's pages fly away
				for k in 9:
					var f := fposmod((t - 80.0) * 0.17 + k * 0.111, 1.0)
					var p := Vector2(size.x * (1.08 - f * 1.25), 60 + (k * 53) % 180 + sin(f * 11.0 + k) * 22.0 + _y())
					ci.draw_set_transform(p, sin(f * 9.0 + k) * 0.9, Vector2(1.0, 0.35 + 0.65 * absf(cos(f * 14.0 + k))))
					ci.draw_rect(Rect2(-11, -13, 22, 26), Color("15121c"))
					ci.draw_rect(Rect2(-10, -12, 20, 24), Color("e8e4d8"))
					ci.draw_rect(Rect2(-10, -12, 20, 6), Color("b04a4a"))
					for r in 3:
						for c in 4:
							ci.draw_rect(Rect2(-8 + c * 4, -3 + r * 4, 2, 2), Color("8a8678"))
					ci.draw_set_transform(Vector2.ZERO)
			"s7":
				var dk := smoothstep(97.0, 97.7, t) * 0.5
				ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.04, 0.12, dk))
				_glow(ci, 480 - x, 120, 260, 260, Color(0.6, 0.7, 1.0, 0.24 * dk * 2.0))
			"s8a":
				for k in 90:
					var f := fposmod(t * (0.1 + 0.02 * (k % 4)) + k * 0.093, 1.0)
					var p := Vector2(fposmod(k * 61.0 - x * 0.9 - f * 70.0 + sin(f * 9.0 + k) * 26.0, size.x + 40) - 20, -10 + f * 340)
					var c: Color = [Color("d88838"), Color("a8442c"), Color("e0a040")][k % 3]
					var wd := 2.0 + 3.0 * absf(cos(t * 3.0 + k))
					_px(ci, p.x, p.y, wd, 3, c)
					_px(ci, p.x + 1, p.y + 3, maxf(1.0, wd - 2.0), 1, c.darkened(0.3))
			"s8w":
				for k in 260:
					var near := k % 5 == 0
					var f := fposmod(t * (0.17 if near else 0.1) + k * 0.618, 1.0)
					var p := Vector2(fposmod(k * 47.0 - x * (1.2 if near else 0.7) + sin(f * 7.0 + k) * 16.0, size.x + 20) - 10, -10 + f * 360)
					var s := 2.0 if near else 0.8 + 0.4 * (k % 2)
					_px(ci, p.x, p.y, s, s, Color(1, 1, 1, 0.9 if near else 0.7))
			"s9":
				_rain(ci, 300, 0.12, 12.0, 1.15)
				if t < REVEAL:
					var f := t - FALL - 0.2
					if f > 0.0 and f < 2.2:      # al tropezar se le escapa el bastón / the cane slips from his hand as he trips
						ci.draw_set_transform(Vector2(_hx() + 60.0 + 30.0 * f, 176.0 - 205.0 * f + 235.0 * f * f + _y()), -1.35 + 4.6 * f, Vector2.ONE / EndingParts.D)
						ci.draw_texture(LifeRig.tex("cane"), EndingParts.AT["cane"], SCENES[i][4])
						ci.draw_set_transform(Vector2.ZERO)
					_mist(ci, x, 1.1, 190.0, 0.13)
					return
				ci.draw_texture_rect(LifeRig.tex("pit_front"), Rect2(_r(GRAVE - 104 - x), GY - 12 + _y(), 208, 72), false, Color(1, 1, 1, 1.0 - _fog()))
				for k in 8:
					_prop(ci, "folding", 1028 + k * 54 - x, 326, Color(0.86, 0.86, 0.9, 1.0 - _fog()))
				# Su bastón, delante de la fosa: lo único que queda de él / His cane, in front of the pit: all that's left of him
				ci.draw_set_transform(Vector2(_r(GRAVE - 52 - x), _r(325 + _y())), -0.09, Vector2.ONE / EndingParts.D)
				ci.draw_texture(LifeRig.tex("cane"), EndingParts.AT["cane"], Color(0.95, 0.95, 1.0, 1.0 - _fog()))
				ci.draw_set_transform(Vector2.ZERO)
				_splashes(ci)
				_mist(ci, x, 1.1, 316.0, 0.12)
				_layer(ci, "near_trees", x, 1.5, true, Color(1, 1, 1, 1.0 - _fog()))

	# --- Kroker ---------------------------------------------------------------------------

	func _bones(a: Array) -> Array:
		var p: Array = EndingParts.BONES[AGES[a[0]]["id"]]
		var n: Array = EndingParts.BONES[AGES[a[1]]["id"]]
		var out := []
		for i in 5:
			out.append(lerpf(p[i], n[i], a[2]))
		return out

	## Valor de una curva de puntos [momento, valor], con entradas y salidas suaves
	## Value of a curve of [moment, value] points, easing in and out
	func _key(at: float, pts: Array) -> float:
		if at <= pts[0][0]:
			return pts[0][1]
		for i in range(1, pts.size()):
			if at < pts[i][0]:
				return lerpf(pts[i - 1][1], pts[i][1], smoothstep(float(pts[i - 1][0]), float(pts[i][0]), at))
		return pts[-1][1]

	## Cómo está en el momento la edad q del fundido (0, la que se va; 1, la que llega). Las dos
	## comparten esqueleto mientras se funden: crece de una a otra sin perder el paso
	## How age q of the dissolve (0, the leaving one; 1, the arriving one) stands at moment "now". Both
	## share a skeleton while they dissolve: he grows from one into the other without breaking step
	func _pose(q: int, now: float) -> Dictionary:
		var a := _age_at(now)
		var age: Dictionary = AGES[a[q]]
		var id: String = age["id"]
		var bones := _bones(a)
		var r := lerpf(HEAD_R[AGES[a[0]]["id"]], HEAD_R[AGES[a[1]]["id"]], a[2])
		var at := Vector2(_hx(), GY + _y())
		var o := {"id": id, "bones": bones, "hscale": r / float(HEAD_R[id]), "phase": _table(_phase, now), "mv": _go(now), "stride": _mix(now, "stride"),
			"lift": 6.0, "lean": _mix(now, "lean"), "droop": _mix(now, "droop"), "hold": age["hold"], "t": now}
		var shut := fposmod(now, 4.3) < 0.16 or fposmod(now, 11.0) < 0.5
		var sit := 0.0
		var lie := 0.0
		var bare := false
		var up: float = _mix(now, "lean")                     # de pie / standing
		var hang: float = up * 0.5 + _mix(now, "droop")       # la cabeza, de pie / his head, standing
		const FLAT := -PI / 2.0
		if now < 8.6:
			# Abre los ojos y se queda mirando al techo; levanta la cabeza, se incorpora y la deja caer.
			# Se pone las gafas, suspira, se arrastra hasta el borde y baja de un saltito
			# He opens his eyes and stares at the ceiling; lifts his head, sits up and lets it drop. He puts
			# his glasses on, sighs, scoots to the edge and hops down
			lie = 1.0 - smoothstep(7.0, 7.9, now)
			sit = 1.0 - smoothstep(7.95, 8.35, now)
			o["torso"] = _key(now, [[3.5, FLAT], [4.0, -1.2], [4.7, 0.2], [5.1, 0.1], [6.2, 0.12], [6.55, 0.02], [7.0, 0.2], [7.2, 0.08], [7.5, 0.24], [7.72, 0.1], [8.0, 0.3], [8.4, -0.02], [8.6, up]])
			o["nod"] = _key(now, [[3.0, FLAT], [3.7, -1.1], [4.3, -0.45], [4.75, 0.12], [5.15, 0.42], [5.5, 0.34], [5.9, 0.16], [6.25, 0.2], [6.55, 0.04], [7.1, 0.36], [7.9, 0.24], [8.25, 0.34], [8.6, hang]])
			at.x -= (300.0 - _lying(r, bones)) * _key(now, [[6.75, 1.0], [7.15, 0.7], [7.25, 0.7], [7.65, 0.36], [7.75, 0.36], [8.3, 0.0]])
			at.y += _key(now, [[6.2, 0.0], [6.55, -2.6], [6.95, 0.8], [7.15, 0.0], [7.9, 0.0], [8.05, -4.0], [8.33, 2.6], [8.55, 0.0]])
			at.y += sin(now * 2.1) * 0.5 * (1.0 - smoothstep(3.0, 3.6, now))
			o["reach"] = _key(now, [[5.1, 0.0], [5.7, 1.0], [5.86, 1.0], [6.25, 0.0]])
			o["specs"] = now > 5.15 and now < 5.8
			bare = now < 5.8
			shut = now < 2.1 or (now > 2.3 and now < 2.42) or (now > 5.62 and now < 5.9) or (now > 6.35 and now < 7.0)
		elif now > 56.0 and now < 64.8:
			# Se deja caer en el borde, se quita las gafas y se echa hacia atrás; la cabeza llega la última.
			# Pasan los años. Se incorpora siendo otro, se pone las gafas y se levanta a pulso
			# He drops onto the edge, takes his glasses off and leans back; his head gets there last. Years go
			# by. He sits up as someone else, puts his glasses on and pushes himself up
			var away := _key(now, [[56.4, 0.0], [56.95, 0.12], [57.6, 0.12], [58.05, 0.6], [58.6, 1.0], [62.75, 1.0], [63.15, 0.62], [63.25, 0.62], [63.75, 0.12], [63.95, 0.12], [64.5, 0.0]])
			lie = smoothstep(57.6, 58.5, now) * (1.0 - smoothstep(62.9, 63.7, now))
			sit = maxf(smoothstep(56.4, 56.95, now) * (1.0 - smoothstep(63.95, 64.5, now)) - lie, 0.0)
			o["torso"] = _key(now, [[56.1, up], [56.65, 0.3], [57.05, 0.08], [57.6, 0.14], [58.1, -0.75], [58.35, -0.95], [58.8, -1.62], [58.98, FLAT], [61.95, FLAT], [62.35, -1.15], [62.95, 0.2], [63.25, 0.1], [63.7, 0.14], [64.0, 0.4], [64.45, -0.02], [64.7, up]])
			o["nod"] = _key(now, [[56.1, hang], [56.7, 0.12], [57.0, 0.4], [57.3, 0.2], [57.6, 0.34], [58.1, -0.3], [58.4, -0.55], [58.88, -1.66], [59.05, FLAT], [61.75, FLAT], [62.15, -1.1], [62.6, -0.35], [62.98, 0.12], [63.25, 0.38], [63.5, 0.18], [63.8, 0.26], [64.15, 0.02], [64.45, 0.3], [64.7, hang]])
			if now > 59.05 and now < 61.75:      # da vueltas mientras duerme / he tosses in his sleep
				o["nod"] += sin((now - 59.05) / 2.7 * TAU * 2.0) * 0.07
			at.x += lerpf(0.0, _lying(r, bones) - 316.0, away)
			at.y += _key(now, [[56.8, 0.0], [57.0, 3.4], [57.2, -1.2], [57.4, 0.0], [58.75, 0.0], [58.88, 2.6], [59.05, 0.0], [63.9, 0.0], [64.05, 2.0], [64.4, -1.6], [64.65, 0.0]])
			o["reach"] = _key(now, [[56.98, 0.0], [57.25, 1.0], [57.36, 1.0], [57.75, 0.0], [62.95, 0.0], [63.3, 1.0], [63.42, 1.0], [63.75, 0.0]])
			o["specs"] = (now > 57.32 and now < 57.8) or (now > 63.0 and now < 63.38)
			bare = now > 57.32 and now < 63.38
			shut = (now > 57.2 and now < 57.45) or (now > 58.3 and now < 61.8) or (now > 63.2 and now < 63.45) or now > 64.6
			o["hold"] = "" if now > 56.3 and now < 64.6 else o["hold"]
		elif now > 94.0 and now < 100.0:
			# Se inclina a soplar la vela / He leans in to blow out the candle
			var b := smoothstep(96.0, 96.8, now) * (1.0 - smoothstep(97.3, 98.4, now))
			o["lean"] += 0.16 * b
			o["droop"] -= 0.12 * b
			shut = (now > 95.3 and now < 96.0) or (now > 98.2 and now < 99.0)
		elif now > 34.8 and now < 37.0:
			o["droop"] += 0.2 * smoothstep(35.88, 35.95, now) * (1.0 - smoothstep(35.95, 36.8, now))
		o["eye"] = Vector2(0.81 * r, -0.95 * r - 6.0)
		if sit > 0.0 or lie > 0.0:
			o["sit"] = sit
			o["lie"] = lie
			o["seat"] = lerpf(58.0, 70.0, clampf(-float(o.get("torso", 0.0)) / (PI * 0.5), 0.0, 1.0))
		if now > FALL - 0.05:
			# Pisa donde ya no hay suelo, y desaparece del plano / He steps where there's no ground left, and drops out of the shot
			var f := now - FALL
			var trip := smoothstep(0.0, 0.5, f)
			var drop := maxf(0.0, f - 0.45)
			at += Vector2(10.0 * trip, 5.0 * trip + 520.0 * drop * drop)
			o["tilt"] = 0.07 * trip + 0.22 * smoothstep(0.4, 1.0, f)
			o["flail"] = smoothstep(0.12, 0.5, f)
			o["mv"] = 1.0 - trip * 0.4
			o["phase"] = _table(_phase, now) + 0.3 * trip
			o["droop"] = lerpf(o["droop"], -0.12, trip)
			shut = false
		# En la cama va sin gafas y en la ducha también / In bed he wears no glasses, nor in the shower
		if id == "kidwet":
			shut = now < 24.6
		if id == "kidwet":
			o["eyes"] = "_sleep" if shut else ""
		else:
			o["eyes"] = ("_sleep" if shut else "_bare") if bare and EndingParts.AT.has("head_%s_bare" % id) else ("_blink" if shut else "")
		o["at"] = at
		return o

	## Dónde quedan las caderas tumbado: la cabeza cabe en la almohada, sin tocar el cabecero
	## Where his hips lie: his head fits on the pillow, clear of the headboard
	func _lying(r: float, bones: Array) -> float:
		return BED - 42.0 + r * 2.3 + float(bones[0])

	## El edredón, desde el pecho hasta los pies de la cama; "back" es cuánto está retirado
	## The quilt, from his chest to the foot of the bed; "back" is how far it's folded away
	func _quilt(ci: CanvasItem, prop: String, bed: float, r: float, lie_y: float, back: float) -> void:
		var from := lerpf(-46.0 + r * 2.3, 60.0, back)
		_prop(ci, prop, bed + from, GY - lie_y, Color.WHITE, Vector2((207.0 - from) / 172.0 * (1.0 - 0.25 * back), 1.0))

	func _paint_hero(ci: CanvasItem, q: int) -> void:
		var i := _scene_at(t)
		var tint: Color = (SCENES[i][4] as Color).lerp(SCENES[mini(i + 1, SCENES.size() - 1)][4], _scene_k(i))
		if t > 90.0 and t < 103.0:
			tint = tint.lerp(Color(0.55, 0.58, 0.78), smoothstep(97.0, 97.8, t) * (1.0 - smoothstep(100.4, 102.6, t)))
		if t > 53.0 and t < 66.0:
			tint = tint.lerp(Color(1.02, 0.94, 0.9), _daylight() * 0.8 * smoothstep(58.4, 59.0, t) * (1.0 - smoothstep(64.0, 66.0, t)))
		var o := _pose(q, t)
		o["tint"] = tint
		LifeRig.draw(ci, o["id"], o["at"], o)
