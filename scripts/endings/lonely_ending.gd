class_name LonelyEnding
extends CanvasLayer
## Final solitario (ninguna amistad al máximo): Kroker se levanta cabizbajo y un travelling le sigue
## por toda su vida — la ducha, clase, el recreo, el trabajo, un cumpleaños sin nadie, dormir y
## volver a levantarse — mientras crece y envejece, siempre solo. Acaba en un cementerio, donde el
## suelo se termina en una fosa: es su propio velatorio, y no ha venido nadie.
## Toda la escena es una función del tiempo (Stage.t), así que se puede saltar a cualquier punto.
## Lonely ending (no friendship at its maximum): Kroker gets up downcast and a tracking shot follows
## him through his whole life — the shower, class, break time, work, a birthday with nobody, sleeping
## and getting up again — as he grows and ages, always alone. It ends in a cemetery, where the ground
## runs out into a grave: it's his own wake, and nobody has come.
## The whole scene is a function of time (Stage.t), so it can jump to any point.

signal finished

const SHRINK := 4
const BAR := 84.0

var stage: Stage
var _mat: ShaderMaterial
var _hint: Label
var _asked := -10.0
var _t := 0.0
var _closing := false


func _ready() -> void:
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
	Audio.play_music("music_ending_alone", 0.6)


func _process(delta: float) -> void:
	_t += delta
	if _closing:
		return
	stage.advance(delta)
	# Los colores se apagan con la vida / Colours fade with life
	_mat.set_shader_parameter("sat", lerpf(0.9, 0.18, stage.life()))
	_mat.set_shader_parameter("fade", stage.fade())
	_hint.modulate.a = move_toward(_hint.modulate.a, 1.0 if _t - _asked < 2.5 else 0.0, delta * 4.0)
	if stage.t >= stage.length:
		_close()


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


## El decorado y la vida entera, a baja resolución / The set and a whole life, at low resolution
class Stage extends Control:
	const H := 360.0
	const GAP := 64.0       # ancho del tabique entre decorados / width of the partition between sets
	const FEET := 308.0
	const S := 0.5

	const SETS := [["bed_a", 440], ["bath", 330], ["class", 460], ["yard", 480], ["bed_b", 440], ["bus", 420], ["office", 480],
		["kitchen", 420], ["bed_c", 440], ["park", 460], ["cemetery", 900]]

	## Cada edad: cara, ropa, piernas recortadas, alto y ancho del cuerpo, tamaño de la cabeza y encorvamiento
	## Each age: face, clothes, trimmed legs, body height and width, head size and stoop
	const AGES := [
		{"head": "kid", "wear": "pj", "cut": 15.0, "sy": 0.82, "sx": 0.9, "hs": 1.0, "stoop": 0.03},
		{"head": "kid", "wear": "life_kid", "cut": 15.0, "sy": 0.82, "sx": 0.9, "hs": 1.0, "stoop": 0.03, "bag": true},
		{"head": "teen", "wear": "life_teen", "cut": 7.0, "sy": 0.92, "sx": 0.94, "hs": 0.96, "stoop": 0.06},
		{"head": "adult", "wear": "life_suit", "cut": 0.0, "sy": 1.04, "sx": 1.0, "hs": 0.9, "stoop": 0.05, "tie": true},
		{"head": "mid", "wear": "life_home", "cut": 0.0, "sy": 1.02, "sx": 1.08, "hs": 0.92, "stoop": 0.07},
		{"head": "old", "wear": "life_old", "cut": 6.0, "sy": 0.94, "sx": 1.0, "hs": 0.94, "stoop": 0.16, "cane": true},
	]

	var t := 0.0
	var length := 0.0
	var _x0: Array[float] = []        # dónde empieza cada decorado / where each set starts
	var _segs: Array[Dictionary] = []
	var _cam := 0.0
	var _sounds := {}
	var _build_x := 0.0
	var _grave := 0.0

	func _init() -> void:
		var x := 0.0
		for s: Array in SETS:
			_x0.append(x)
			x += float(s[1]) + GAP
		# --- El guion: andar hasta un sitio y hacer algo allí / The script: walk to a place and do something there ---
		_build_x = 190.0
		_act("wake", 6.0, 0, 0)
		_walk(1, 190, 105, 0)
		_act("shower", 3.4, 1, 0, 1)
		_walk(2, 350, 118, 1)
		_act("class", 3.4, 2, 1)
		_walk(3, 112, 118, 1, 2)
		_act("yard", 3.8, 3, 2)
		_walk(4, 190, 120, 2)
		_act("sleep", 3.2, 4, 2, 3)
		_act("wake", 2.4, 4, 3)
		_walk(5, 215, 124, 3)
		_act("bus", 3.0, 5, 3)
		_walk(6, 238, 124, 3)
		_act("office", 4.0, 6, 3)
		_walk(7, 214, 112, 3, 4)
		_act("dinner", 5.0, 7, 4)
		_walk(8, 190, 100, 4)
		_act("sleep", 3.6, 8, 4, 5)
		_act("wake", 3.0, 8, 5)
		_walk(9, 250, 74, 5)
		_act("park", 4.0, 9, 5)
		_walk(10, 700, 66, 5)
		_grave = _x0[10] + 730.0
		_act("fall", 1.8, 10, 5)
		_act("after", 11.0, 10, 5)
		_cam = 200.0

	func _walk(scene: int, x: float, speed: float, age: int, age_to := -1) -> void:
		var to := _x0[scene] + x
		var secs := (to - _build_x) / speed
		_segs.append({"do": "walk", "t0": length, "t1": length + secs, "x0": _build_x, "x1": to, "age": age, "age_to": age if age_to < 0 else age_to, "scene": scene, "speed": speed})
		length += secs
		_build_x = to

	func _act(what: String, secs: float, scene: int, age: int, age_to := -1) -> void:
		_segs.append({"do": what, "t0": length, "t1": length + secs, "x0": _build_x, "x1": _build_x, "age": age, "age_to": age if age_to < 0 else age_to, "scene": scene, "speed": 0.0})
		length += secs

	func _ready() -> void:
		mouse_filter = MOUSE_FILTER_IGNORE

	func seg() -> Dictionary:
		for s in _segs:
			if t < float(s["t1"]):
				return s
		return _segs[-1]

	func _u(s: Dictionary) -> float:
		return clampf((t - float(s["t0"])) / (float(s["t1"]) - float(s["t0"])), 0.0, 1.0)

	## Cuánto ha pasado de vida (0..1) / How much of life has gone by (0..1)
	func life() -> float:
		return clampf(t / (length - 11.0), 0.0, 1.0)

	func fade() -> float:
		return maxf(1.0 - t / 1.6, clampf((t - (length - 2.2)) / 2.0, 0.0, 1.0))

	func _hero_x() -> float:
		var s := seg()
		return lerpf(float(s["x0"]), float(s["x1"]), _u(s))

	func advance(delta: float) -> void:
		t += delta
		var s := seg()
		var goal := _hero_x() + (40.0 if s["do"] == "walk" else 10.0)
		if s["do"] == "after":
			# La cámara se va hacia atrás, por las sillas vacías, hasta la puerta / The camera drifts back, over the empty chairs, to the gate
			var k := _u(s)
			var e := smoothstep(0.1, 0.9, k)
			_cam = lerpf(_grave - 10.0, _x0[10] + 262.0, e)
		elif s["do"] == "fall":
			_cam = lerpf(_cam, _grave - 10.0, minf(1.0, delta * 2.5))
		else:
			_cam = lerpf(_cam, goal, minf(1.0, delta * 3.2))
		_cam = clampf(_cam, size.x * 0.5, _x0[10] + 900.0 - size.x * 0.5)
		_play(s, _u(s))
		queue_redraw()

	## Coloca la escena en un momento dado (para las capturas) / Puts the scene at a given moment (for captures)
	func jump(to: float) -> void:
		t = to
		_cam = _hero_x() + 20.0
		advance(0.0001)

	## Un sonido una sola vez / A sound just once
	func _once(id: String, sound: String, db: float, pitch := 1.0) -> void:
		if not _sounds.has(id):
			_sounds[id] = true
			Audio.play(sound, db, 0.05, pitch)

	func _play(s: Dictionary, u: float) -> void:
		var key := "%s%d" % [s["do"], s["scene"]]
		match s["do"]:
			"wake":
				if u > 0.4: _once(key, "blanket", -14.0, 0.85)
			"sleep":
				if u > 0.12: _once(key, "blanket", -14.0, 0.75)
			"class":
				_once(key, "bell", -20.0, 0.9)
			"office":
				if fmod(t, 0.22) < 0.02: Audio.play("typing", -24.0, 0.2)
			"dinner":
				if u > 0.68: _once(key, "puff", -14.0, 0.8)
			"fall":
				if u > 0.25: _once(key, "hole_fall", -14.0, 0.7)
				if u > 0.75: _once(key + "b", "land", -8.0, 0.55)
			"walk":
				var step := int(_phase(s) / PI)
				if _sounds.get("step", -1) != step:
					_sounds["step"] = step
					Audio.play("land", -30.0, 0.1, 0.8)

	func _phase(s: Dictionary) -> float:
		return (_hero_x() - float(s["x0"])) * (0.115 if float(s["speed"]) > 80.0 else 0.15)

	# --- Dibujo / Drawing ---------------------------------------------------------

	func _spr(sprite: String, at: Vector2, flip := false, mod := Color.WHITE) -> void:
		draw_set_transform(Vector2(roundf(at.x - _cam + size.x * 0.5), roundf(at.y + size.y - H)), 0.0, Vector2(-1.0 if flip else 1.0, 1.0))
		Sprites.draw(self, sprite, mod)
		draw_set_transform(Vector2.ZERO)

	func _seen(x: float, w: float) -> bool:
		var left := _cam - size.x * 0.5
		return x + w > left - 10.0 and x < left + size.x + 10.0

	func _rect(x: float, y: float, w: float, h: float, col: Color) -> void:
		draw_rect(Rect2(roundf(x - _cam + size.x * 0.5), roundf(y + size.y - H), w, h), col)

	func _glow(x: float, y: float, w: float, h: float, col: Color) -> void:
		draw_texture_rect(DreamBackground.soft_texture(), Rect2(x - w * 0.5 - _cam + size.x * 0.5, y - h * 0.5 + size.y - H, w, h), false, col)

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color("0c0a10"))
		var s := seg()
		for i in SETS.size():
			if _seen(_x0[i], float(SETS[i][1])):
				_spr("life_" + SETS[i][0], Vector2(_x0[i], 0))
				_behind(i, s)
		_draw_hero(s)
		for i in SETS.size():
			if _seen(_x0[i], float(SETS[i][1])):
				_front(i, s)
			# Tabiques negros: detrás de ellos pasan los años / Black partitions: years go by behind them
			var gx := _x0[i] + float(SETS[i][1])
			if _seen(gx, GAP):
				_rect(gx, 0, GAP, H, Color("0c0a10"))
				_rect(gx, 0, 3, H, Color("2a2632"))
				_rect(gx + GAP - 3, 0, 3, H, Color("2a2632"))
		_night(s)

	## La gente, siempre en pareja o en grupo, y siempre a lo suyo / People, always in pairs or groups, and always minding their own business
	func _who(sprite: String, i: int, x: float, y := 300.0, flip := false, talk := 0.0) -> void:
		var bob := roundf(maxf(0.0, sin(t * 3.2 + x)) * talk)
		_spr("life_" + sprite, Vector2(_x0[i] + x, y - bob), flip)

	func _behind(i: int, s: Dictionary) -> void:
		var x := _x0[i]
		match SETS[i][0]:
			"class":
				for d: float in [84.0, 206.0]:
					_who("kid_a", i, d - 14, 304, false, 2.0)
					_who("kid_b", i, d + 16, 304, true, 2.0)
					_spr("life_desk", Vector2(x + d, 302))
			"yard":
				_spr("life_bench", Vector2(x + 112, 304))
				var kids := [Vector2(214, 304), Vector2(262, 298), Vector2(318, 306), Vector2(366, 299)]
				for k in 4:
					_who("kid_a" if k % 2 == 0 else "kid_b", i, kids[k].x, kids[k].y, k > 1, 4.0)
				# Se pasan la pelota entre ellos / They pass the ball among themselves
				var u := t / 0.9
				var a: Vector2 = kids[int(u) * 7 % 4]
				var b: Vector2 = kids[(int(u) + 1) * 7 % 4]
				var f := fmod(u, 1.0)
				var p := a.lerp(b, f) + Vector2(0, -46.0 - sin(f * PI) * 34.0)
				_rect(x + p.x - 4, p.y - 4, 9, 9, Color("17141f"))
				_rect(x + p.x - 3, p.y - 3, 7, 7, Color("b0603e"))
			"bus":
				_who("umbrella", i, 52, 304)
				_who("woman", i, 82, 304, true, 1.0)
				_who("man", i, 350, 304, false, 1.0)
				_who("umbrella", i, 386, 304, true)
			"office":
				_who("woman", i, 392, 300, false, 2.0)
				_who("man", i, 424, 300, true, 2.0)
				# Las horas vuelan en el reloj / The hours fly by on the clock
				var spin := t * 5.0 if s["do"] == "office" else t * 0.3
				for h: Array in [[spin, 12.0], [spin / 12.0, 8.0]]:
					var c := Vector2(x + 290 - _cam + size.x * 0.5, 128 + size.y - H)
					draw_line(c, c + Vector2.from_angle(float(h[0]) - PI / 2.0) * float(h[1]), Color("17141f"), 1.5)
			"kitchen":
				for c: float in [122.0, 160.0, 268.0, 306.0]:
					_spr("life_chair", Vector2(x + c, 302))
			"park":
				_spr("life_parkbench", Vector2(x + 250, 304))
				_who("man", i, 376, 302, false, 1.0)
				_who("kid_b", i, 402, 306, false, 3.0)
				_who("woman", i, 428, 302, true, 1.0)
			"cemetery":
				_spr("life_headstone", Vector2(x + 730, 300))
				HubDecor.tiny(self, Vector2(roundf(x + 719 - _cam + size.x * 0.5), 256 + size.y - H), "KROKER", Color("3a3c44"))
				_rect(x + 716, 266, 28, 1, Color("5a5e66"))
				_spr("life_dirt", Vector2(x + 830, 306))
				for k in 11:
					_spr("life_foldchair", Vector2(x + 176 + k * 36, 300))
				_spr("life_wreath", Vector2(x + 604, 302))
				_spr("life_portrait", Vector2(x + 646, 302))
				_spr("life_pit", Vector2(x + 730, 310))

	func _front(i: int, s: Dictionary) -> void:
		var x := _x0[i]
		var here: bool = int(s["scene"]) == i
		var u := _u(s) if here else 0.0
		match SETS[i][0]:
			"bath":
				if here and s["do"] == "shower":
					for k in 26:
						var f := fposmod(t * 2.6 + k * 0.137, 1.0)
						_rect(x + 176 + (k * 13) % 58, 108 + f * 184, 1, 7, Color("c8dce8", 0.6))
				_spr("life_curtain", Vector2(x, 0), false, Color(1, 1, 1, 0.82))
				if here and s["do"] == "shower":
					for k in 5:
						var f := fposmod(t * 0.22 + k * 0.2, 1.0)
						_glow(x + 160 + k * 24 + sin(t + k) * 8.0, 250 - f * 170, 70 + f * 50, 50 + f * 40, Color("dfe8ee", 0.22 * sin(f * PI)))
			"class":
				_spr("life_desk", Vector2(x + 350, 312))
			"bus":
				_rain(x, 420)
			"office":
				_spr("life_workdesk", Vector2(x + 238, 314))
				_glow(x + 212, 250, 90, 70, Color("a8c8d8", 0.12 + 0.05 * sin(t * 9.0)))
			"kitchen":
				_spr("life_table", Vector2(x + 214, 314))
				var out: bool = t > _time_of("dinner", 0.68)
				if not out:
					var fl := sin(t * 17.0) * 1.0
					_glow(x + 214.5, 244, 130, 110, Color("ffd890", 0.2 + 0.03 * fl))
					_rect(x + 213, 246 - fl * 0.5, 3, 4 + fl * 0.5, Color("f0a83c"))
					_rect(x + 214, 247, 1, 3, Color("fff0c0"))
				else:
					var since := t - _time_of("dinner", 0.68)
					for k in 5:
						var f := since * 0.6 - k * 0.12
						if f > 0.0 and f < 1.0:
							_rect(x + 214 + sin(f * 7.0) * 3.0, 246 - f * 40.0, 2, 2, Color("c8c8d0", 0.6 * (1.0 - f)))
			"park":
				for k in 3:
					var peck := 1.0 if sin(t * 4.0 + k * 2.1) > 0.6 else 0.0
					_spr("life_pigeon", Vector2(x + 188 + k * 18 - (k % 2) * 4, 318 + (k % 2) * 6 + peck), k == 1)
				for k in 12:
					var f := fposmod(t * 0.12 + k * 0.083, 1.0)
					_rect(x + fposmod(k * 71.0 + f * 90.0 + sin(f * 12.0 + k) * 14.0, 440.0), 120 + f * 200, 3, 2, Color("a8784a") if k % 2 else Color("8a5a3a"))
			"cemetery":
				_spr("life_pitfront", Vector2(x + 730, 312))
				# Dos velas que se consumen junto al retrato / Two candles burning down by the portrait
				var low := clampf((t - (length - 11.0)) / 9.0, 0.0, 1.0)
				for c: float in [624.0, 668.0]:
					var hgt := roundf(14.0 - low * 8.0)
					_rect(x + c - 1, 309 - hgt, 5, hgt + 1, Color("17141f"))
					_rect(x + c, 310 - hgt, 3, hgt, Color("d8d4c8"))
					if low < 0.96:
						_glow(x + c + 1, 306 - hgt, 60, 50, Color("ffd890", 0.16))
						_rect(x + c + 1, 306 - hgt + sin(t * 15.0 + c) * 0.6, 1, 3, Color("f0b04a"))
				for k in 11:
					_spr("life_foldchair", Vector2(x + 160 + k * 36, 326))
				# El bastón se queda en el borde / The cane is left on the edge
				if t > _time_of("fall", 0.45):
					var cx := x + 690 - _cam + size.x * 0.5
					var cy := 314 + size.y - H
					draw_line(Vector2(cx - 24, cy), Vector2(cx + 14, cy + 3), Color("17141f"), 4.0)
					draw_line(Vector2(cx - 24, cy), Vector2(cx + 14, cy + 3), Color("8a6a4a"), 2.0)
				if s["do"] == "fall" and u > 0.7:
					for k in 9:
						var a := -PI * (k + 0.5) / 9.0
						var r := (u - 0.7) / 0.3 * 26.0
						_rect(x + 730 + cos(a) * r * 1.8, 312 + sin(a) * r, 3, 3, Color("8a7a64", 1.0 - (u - 0.7) / 0.3))
				_rain(x, 900)
				# Una hoja que rueda entre las sillas, lo único que se mueve / A leaf tumbling between the chairs, the only thing that moves
				if s["do"] == "after":
					var lx := x + 640 - u * 520.0
					_rect(lx, 316 - absf(sin(u * 40.0)) * 9.0, 3, 2, Color("9a6e48"))

	func _time_of(what: String, k: float) -> float:
		for q in _segs:
			if q["do"] == what:
				return lerpf(float(q["t0"]), float(q["t1"]), k)
		return INF

	func _rain(x: float, w: float) -> void:
		for k in int(w / 7.0):
			var f := fposmod(t * 1.7 + k * 0.618, 1.0)
			var px := x + fposmod(k * 47.0 - f * 40.0, w)
			_rect(px, -10 + f * 340, 1, 9, Color("b8c4d8", 0.32))
			if f > 0.93:
				_rect(px - 2, 312 + (k * 7) % 22, 5, 1, Color("b8c4d8", 0.35))

	## Al dormir, los días y las noches pasan volando / While he sleeps, days and nights fly by
	func _night(s: Dictionary) -> void:
		var a := 0.0
		var u := _u(s)
		if s["do"] == "sleep":
			a = clampf((u - 0.15) * 6.0, 0.0, 1.0) * (0.42 + 0.34 * cos((u - 0.3) * TAU * 4.0))
		elif s["do"] == "wake" and int(s["scene"]) != 0:
			a = 0.3 * clampf(1.0 - u * 3.0, 0.0, 1.0)
		elif s["do"] == "wake":
			a = lerpf(0.45, 0.0, u)
		if a > 0.0:
			draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.03, 0.12, a))

	# --- Kroker a lo largo de los años / Kroker over the years ------------------------------

	func _draw_hero(s: Dictionary) -> void:
		var u := _u(s)
		var x := _hero_x()
		var age := int(s["age"])
		if s["do"] == "walk" and int(s["age_to"]) != age and x > _x0[int(s["scene"])] - GAP * 0.5:
			age = int(s["age_to"])     # cambia al pasar tras el tabique / he changes while passing behind the partition
		var bed := _x0[int(s["scene"])]
		var era := String(SETS[int(s["scene"])][0])
		match s["do"]:
			"walk":
				if u > 0.0:
					_quilts()
					_hero(Vector2(x, FEET), age, {"walk": _phase(s), "moving": 1.0})
			"wake", "sleep":
				var k := u
				if s["do"] == "sleep":
					# Al revés: se sienta y se tumba, y al despertar tiene más años / Backwards: he sits and lies down, and wakes up older
					k = 1.0 - clampf(u / 0.3, 0.0, 1.0)
					if u > 0.55:
						age = int(s["age_to"])
				if k < 0.34:
					var br := sin(t * 1.6) * 0.6
					_hero(Vector2(bed + (128.0 if age < 2 else (132.0 if age == 5 else 146.0)), 268 + br), age, {"rot": -PI / 2.0, "shut": true, "up": true})
					_quilts()
				elif k < 0.8:
					# Sentado al borde, con la cabeza colgando / Sitting on the edge, head hanging
					_quilts()
					var r := smoothstep(0.34, 0.46, k)
					_hero(Vector2(bed + 122, FEET - 2 - 10.0 * (1.0 - r)), age, {"sit": true, "droop": 0.14 * r, "shut": k > 0.55 and k < 0.62})
				else:
					_quilts()
					var g := smoothstep(0.8, 1.0, k)
					_hero(Vector2(bed + lerpf(122.0, 190.0, g), FEET), age, {"walk": g * 9.0, "moving": sin(g * PI)})
			"shower":
				_quilts()
				if u > 0.88:
					age = int(s["age_to"])
				_hero(Vector2(x, FEET - 8.0 * sin(clampf(minf(u, 1.0 - u) * 8.0, 0.0, 1.0) * PI / 2.0)), age, {"droop": 0.12, "shut": u > 0.1 and u < 0.85})
			"class":
				_hero(Vector2(x, FEET + 2), age, {"sit": true, "drop": 6.0, "droop": 0.1, "shut": u > 0.5 and u < 0.56, "nobag": true})
			"yard":
				# Mira un momento a los demás y vuelve a bajar la cabeza / He looks at the others for a moment, then lowers his head again
				var look := smoothstep(0.25, 0.35, u) * (1.0 - smoothstep(0.6, 0.72, u))
				_hero(Vector2(x, FEET), age, {"sit": true, "droop": lerpf(0.1, -0.1, look)})
			"bus":
				_hero(Vector2(x, FEET), age, {"droop": 0.08, "shut": u > 0.6 and u < 0.68})
			"office":
				_hero(Vector2(x, FEET + 2), age, {"sit": true, "drop": 10.0, "droop": 0.05, "type": true})
			"dinner":
				var blow := smoothstep(0.55, 0.66, u) * (1.0 - smoothstep(0.7, 0.8, u))
				_hero(Vector2(x, FEET + 2), age, {"sit": true, "drop": 0.0, "droop": 0.08 + blow * 0.1, "shut": u > 0.4 and u < 0.66})
			"park":
				_hero(Vector2(x, FEET), age, {"sit": true, "droop": 0.1, "shut": u > 0.7})
			"fall":
				# Le falta el suelo: tropieza y cae / The ground runs out: he stumbles and falls
				var w := smoothstep(0.0, 0.28, u)
				var f := clampf((u - 0.25) / 0.45, 0.0, 1.0)
				if f < 1.0:
					_hero(Vector2(lerpf(x, _grave, w * 0.75 + f * 0.25), FEET + f * f * 130.0), age, {"rot": 0.25 * w + f * 1.0, "walk": w * 4.0, "moving": 1.0 - f, "nocane": u > 0.25, "flail": w})
			_:
				pass

	## Los edredones de las camas a la vista, siempre por delante del colchón / The quilts of the beds in view, always in front of the mattress
	func _quilts() -> void:
		for i in [0, 4, 8]:
			if _seen(_x0[i], 440.0):
				_spr("life_quilt_" + String(SETS[i][0]).right(1), Vector2(_x0[i], 0))

	func _part(kind: String, wear: String) -> String:
		return "hk_kroker_%s_bat" % kind if wear == "pj" else "%s_%s" % [kind, wear]

	## "at" son los pies. Siempre cabizbajo: la cabeza cae hacia delante y los hombros también
	## "at" is his feet. Always downcast: his head drops forward and so do his shoulders
	func _hero(at: Vector2, age: int, o: Dictionary) -> void:
		var a: Dictionary = AGES[age]
		var sit: bool = o.get("sit", false)
		var walk: float = o.get("walk", 0.0)
		var moving: float = o.get("moving", 0.0)
		var wear: String = a["wear"]
		var cut: float = float(a["cut"])
		var sy: float = a["sy"]
		var sx: float = a["sx"]
		var drop: float = o.get("drop", 26.0) if sit else 0.0        # sentado: las caderas bajan / sitting: the hips go down
		var stoop: float = 0.0 if o.get("up", false) else float(a["stoop"])
		var bob := -absf(sin(walk)) * 3.0 * moving
		var pos := Vector2(at.x - _cam + size.x * 0.5, at.y + size.y - H)
		if not o.has("rot"):
			pos = pos.round()
			draw_colored_polygon(_oval(pos + Vector2(0, 0), Vector2(20, 4)), Color(0, 0, 0, 0.28))
		var base := Transform2D(float(o.get("rot", 0.0)), pos) * Transform2D(0.0, Vector2(S, S), 0.0, Vector2.ZERO) * Transform2D(0.0, Vector2(-100, -288 + bob))
		var hip := 227.0 + cut + drop
		var leg := base * Transform2D(0.0, Vector2(0.9 * sx, sy), 0.0, Vector2(100.0 * (1.0 - 0.9 * sx), 288.0 * (1.0 - sy)))
		# De cintura para arriba, encorvado hacia delante / From the waist up, stooped forward
		var pivot := Vector2(100, 288.0 - (288.0 - hip) * sy)
		var bend := base * Transform2D(stoop + 0.02 * sin(t * 1.5), pivot) * Transform2D(0.0, -pivot)
		var up := bend * Transform2D(0.0, Vector2(sx, sy), 0.0, Vector2(100.0 * (1.0 - sx), 288.0 * (1.0 - sy) + (cut + drop) * sy))
		var swing := sin(walk) * 0.36 * moving
		for side: Array in [["l", 87.0, swing], ["r", 113.0, -swing]]:
			var p := Vector2(float(side[1]), 227.0 + cut + drop)
			var lift := maxf(0.0, (-1.0 if side[0] == "l" else 1.0) * sin(walk + 0.4)) * 5.0 * moving
			draw_set_transform_matrix(leg * Transform2D(float(side[2]), p + Vector2(0, -lift)) * Transform2D(0.0, -p))
			Sprites.draw_below(self, _part("leg_" + side[0], wear), 222.0 + cut + drop)
		draw_set_transform_matrix(up)
		if a.get("bag", false) and not o.get("nobag", false):
			draw_rect(Rect2(58, 172, 26, 48), Color("17141f"))
			draw_rect(Rect2(61, 175, 22, 42), Color("7a4a50"))
			draw_rect(Rect2(61, 196, 22, 4), Color("5e383e"))
		Sprites.draw(self, _part("torso", wear))
		if a.get("tie", false):
			draw_colored_polygon(PackedVector2Array([Vector2(97, 176), Vector2(103, 176), Vector2(105, 206), Vector2(100, 212), Vector2(95, 206)]), Color("17141f"))
			draw_colored_polygon(PackedVector2Array([Vector2(98, 177), Vector2(102, 177), Vector2(103.5, 205), Vector2(100, 209), Vector2(96.5, 205)]), Color("7a4048"))
		# Brazos caídos; tecleando, hacia delante / Arms hanging; typing, held forward
		var arm_l := -swing * (0.5 if swing < 0.0 else 0.15) - 0.05
		var arm_r := swing * (0.5 if swing < 0.0 else 0.15) + 0.05
		if o.get("type", false):
			arm_l = -0.55 + sin(t * 22.0) * 0.05
			arm_r = 0.55 + cos(t * 19.0) * 0.05
		if o.has("flail"):
			arm_l = 1.9 * float(o["flail"])
			arm_r = -1.9 * float(o["flail"])
		var cane: bool = a.get("cane", false) and not o.get("nocane", false) and not o.get("up", false)
		if cane:
			arm_r = -0.42 + sin(walk) * 0.12 * moving
		for side: Array in [["l", 79.0, arm_l], ["r", 121.0, arm_r]]:
			var p := Vector2(float(side[1]), 184)
			draw_set_transform_matrix(up * Transform2D(float(side[2]), p) * Transform2D(0.0, -p))
			Sprites.draw(self, _part("arm_" + side[0], wear))
		if cane:
			var hand := up * (Vector2(121, 184) + Vector2(5, 53.3).rotated(arm_r))
			draw_set_transform_matrix(Transform2D.IDENTITY)
			var foot := Vector2(hand.x + 3.0 + sin(walk) * 4.0 * moving, pos.y + 1.0)
			draw_line(hand + Vector2(0, -3), foot, Color("17141f"), 4.0)
			draw_line(hand + Vector2(0, -3), foot, Color("8a6a4a"), 2.0)
			draw_rect(Rect2(hand + Vector2(-4, -5), Vector2(8, 3)), Color("17141f"))
		# Cabeza / Head
		var hs: float = a["hs"]
		var droop: float = 0.0 if o.get("up", false) else 0.13 + float(o.get("droop", 0.0))
		var neck := Vector2(100, 172)
		var hy := (288.0 - 184.0) * (1.0 - sy) + (cut + drop) * sy + droop * 34.0
		draw_set_transform_matrix(bend * Transform2D(0.0, Vector2(droop * 22.0, hy)) * Transform2D(droop, Vector2(hs, hs), 0.0, neck) * Transform2D(0.0, -neck))
		var shut: bool = o.get("shut", false) or fposmod(t, 3.9) < 0.14
		Sprites.draw(self, "life_head_" + String(a["head"]) + ("_blink" if shut else ""))
		draw_set_transform_matrix(Transform2D.IDENTITY)

	func _oval(c: Vector2, r: Vector2) -> PackedVector2Array:
		var pts := PackedVector2Array()
		for i in 16:
			pts.append(c + Vector2.from_angle(TAU * i / 16.0) * r)
		return pts
