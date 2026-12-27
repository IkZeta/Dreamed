class_name SuperKStage
extends LifeStage
## Final de SuperK: ayudar a los demás. De niño, con una capa, levanta del suelo a otro que se ha caído; de joven reparte
## sopa a los que duermen en la calle; de mayor saca a un crío de un incendio y la plaza entera le
## aplaude. Luego llega a casa, y cena solo delante de sus medallas. La cámara sale por la ventana: en
## todas las demás hay una familia. Se van apagando, y la suya es la última.
## SuperK's ending: helping others. As a boy, in a cape, he helps up another who has fallen; as a teenager he hands
## out soup to those who sleep in the street; as a man he carries a child out of a fire and the whole
## square applauds him. Then he gets home, and has dinner alone in front of his medals. The camera
## leaves through the window: every other one has a family in it. They go dark, and his is the last.

const HELP := 20.0         # le tiende la mano / he holds out his hand
const FIND := 46.4         # encuentra al crío entre el humo / he finds the child in the smoke
const BEAM := 420.0
const SOUP := 35.4
const WIN := Vector2(800, 272)       # su ventana, en la fachada / his window, on the facade
const SEAT := 566.0
const FACADE := Vector2(-388.0, -204.0)     # dónde va la fachada, en el decorado del piso / where the facade goes, on the flat's set


func _plan() -> void:
	music = "music_ending_superk"
	line = "ENDING_SUPERK_LINE"
	length = 109.0
	reveal = 85.6
	reveal_len = 10.5
	reveal_zoom = 0.6
	reveal_at = Vector2(-4, 172)
	fading = [1.05, 0.78]
	loops = {"u_fire": "fire"}
	wet_scenes = ["u_snow"]
	scenes = [
		["s0", 13.0, 8.0, 300.0, Color(0.92, 0.88, 1.0)],
		["u_park", 27.4, 13.0, 150.0, Color(1.05, 1.03, 0.96)],
		["u_snow", 42.4, SOUP, 470.0, Color(0.78, 0.82, 1.02)],
		["u_fire", 56.4, 42.4, 60.0, Color(1.14, 0.84, 0.66)],
		["u_square", 68.6, 56.4, 150.0, Color(1.05, 1.02, 0.98)],
		["u_home", 999.0, 76.0, SEAT, Color(0.72, 0.78, 0.94)],
	]
	ages = [
		{"id": "kidpj", "at": -9.0, "stride": 11.0, "pace": 33.0, "lean": 0.02, "droop": 0.21},
		{"id": "caped", "at": 14.6, "stride": 12.0, "pace": 40.0, "lean": 0.03, "droop": -0.04},
		{"id": "volunteer", "at": 29.0, "stride": 17.0, "pace": 44.0, "lean": 0.04, "droop": 0.08},
		{"id": "rescuer", "at": 44.0, "stride": 22.0, "pace": 58.0, "lean": 0.08, "droop": 0.06},
		{"id": "medalled", "at": 58.4, "stride": 20.0, "pace": 50.0, "lean": 0.0, "droop": -0.02},
		{"id": "offduty", "at": 71.4, "stride": 18.0, "pace": 40.0, "lean": 0.05, "droop": 0.22},
	]
	stops = [[-5.0, 8.4], [19.4, 24.0], [33.6, 38.0], [46.0, 48.0], [50.4, 51.6], [61.4, 65.4], [75.8, 999.0]]


## SuperK volando a su lado, tumbado en el aire / SuperK flying beside him, stretched out in the air
func _flying(ci: CanvasItem, dx: float, y: float, tint: Color, sc := 1.0, face := 1.0) -> void:
	var a := 1.12 + 0.05 * sin(t * 2.0)
	var at := Vector2(_hx() + dx, y + 5.0 * sin(t * 2.4) + _y())
	# La cabeza queda en "at": los pies, detrás / His head ends up at "at": his feet, behind
	var feet := at - Vector2(sin(a) * face, -cos(a)) * 176.0 * sc
	LifeRig.draw(ci, "superk", feet, {"tilt": a, "face": face, "size": sc, "mv": 0.0, "t": t, "lean": 0.0, "nod": -0.86, "flail": 0.9, "tint": tint, "eyes": ""})


## SuperK flotando a su lado, de pie en el aire / SuperK hovering beside him, upright in the air
func _hover(ci: CanvasItem, dx: float, up: float, sc: float, tint: Color, more := {}) -> void:
	var o := {"mv": 0.0, "size": sc, "y": GY - 9.0 - up + 4.0 * sin(t * 2.4), "lean": 0.1 * _go(t) + 0.02, "droop": -0.02, "reach2": 0.4, "reach2_to": Vector2(-14.0, 40.0)}
	o.merge(more, true)
	_friend(ci, "superk", dx, tint, o)


## El que se ha caído: dónde está, y cuánto se ha levantado ya / The one who fell: where he is, and how far up he's got
const FELL := 466.0


func _up() -> float:
	return _key(t, [[HELP + 1.0, 0.0], [HELP + 1.5, 0.35], [HELP + 2.1, 1.0]])


## Donde se agarran las dos manos / Where the two hands clasp
func _grip(x: float) -> Vector2:
	return _at(FELL - 27.0 - x, lerpf(250.0, 212.0, _up()))


func _fallen(ci: CanvasItem, x: float) -> void:
	var up := _up()
	var hold := _key(t, [[HELP + 0.35, 0.0], [HELP + 0.8, 1.0], [HELP + 2.4, 1.0], [HELP + 2.8, 0.0]])
	var o := {"key": "fallen", "mv": 0.0, "face": -1.0, "size": 0.94, "y": 299.0, "sit": 1.0 - up, "flat": 1.0 - up, "seat": 13.0,
		"torso": _key(t, [[HELP + 0.9, 0.1], [HELP + 1.4, 0.42], [HELP + 2.1, 0.08], [HELP + 2.4, 0.0]]),
		"nod": _key(t, [[HELP - 0.8, 0.5], [HELP - 0.2, -0.3], [HELP + 0.9, -0.24], [HELP + 1.6, 0.1], [HELP + 2.3, -0.16]]),
		"eyes": "_sad" if t < HELP + 1.7 else ("_laugh" if t > HELP + 2.3 and t < HELP + 4.4 else ""), "reach": 1.0, "reach2": 1.0,
		"reach2_to": Vector2(14.0, 26.0).lerp(Vector2(10.0, 34.0), up), "hand": "fist" if hold > 0.7 else "open"}
	# Se frota la rodilla; luego le da la mano; de pie, se sacude y dice adiós / He rubs his knee; then takes the hand; once up, he dusts himself off and waves
	var rest := _at(FELL - 26.0 - x, 268.0 + 4.0 * sin(t * 6.0)) if t < HELP + 1.5 else (_at(FELL - 8.0 - x, 246.0 + 5.0 * sin(t * 13.0)) if t < HELP + 3.4 else _at(FELL - 20.0 - x + 6.0 * sin(t * 9.0), 172.0))
	o["reach_at"] = rest.lerp(_grip(x), hold)
	o["t"] = t
	LifeRig.draw(ci, "kid_a", _at(FELL - x, 299.0), o)


func _paint_back(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"u_park", "u_snow", "u_square":
			_layer(ci, id, x)
			if id == "u_park":     # el camino de tierra, para cuando se abre el plano / the dirt path, for when the shot opens up
				_px(ci, -20, 269, size.x + 40, 14, Color("4a9048"))
				_px(ci, -20, 283, size.x + 40, 120, Color("d0ac7c"))
				_px(ci, -20, 283, size.x + 40, 2.4, Color("a8845a"))
				for k in 60:
					_px(ci, fposmod(k * 53.0 - x, size.x + 40.0) - 20.0, 288.0 + (k * 29) % 60, 2.0 + k % 4, 1.4, Color("b8946a") if k % 3 else Color("e4c69a"))
				for k in 40:
					_px(ci, fposmod(k * 37.0 - x, size.x + 40.0) - 20.0, 278.0 + k % 4, 1.4, 6.0, Color("5aa850"))
			if id == "u_snow":
				for b: float in [430.0, 1080.0]:
					_prop(ci, "u_barrel", b - x, 236, Color(0.9, 0.86, 0.96))
					for k in 7:
						var f := fposmod(t * 1.6 + k * 0.143, 1.0)
						_glow(ci, b - x + sin(k * 2.3 + t * 3.0) * 11.0 * (1.0 - f), 182.0 - f * 36.0, 24.0 * (1.0 - f) + 5.0, 30.0 * (1.0 - f) + 5.0, Color(1.0, 0.62 + 0.3 * (1.0 - f), 0.2, 0.75 * (1.0 - f)))
					_glow(ci, b - x, 180, 230, 190, Color(1.0, 0.66, 0.3, 0.34 + 0.05 * sin(t * 13.0)))
		"u_fire":
			_layer(ci, id, x)
			_px(ci, -20, 268, size.x + 40, 130, Color("2a120e"))
			for k in 5:
				_px(ci, -20, 272.0 + k * k * 4.0 + k * 7.0, size.x + 40, 1.6, Color("160a0a"))
			for k in 9:            # al fondo / at the back
				_fire(ci, fposmod(k * 71.0 - x * 0.9, size.x + 120.0) - 60.0, 242.0 + 28.0 * _low(), 58.0 + (k * 17) % 30, 56.0 + (k * 23) % 40, k, 0.8)
		"u_home":
			_layer(ci, id, x, 1.0, false)
			_prop(ci, "u_table", SEAT + 74.0 - x, GY, Color(0.86, 0.88, 0.96))
			if t > 79.0:          # el humo de la cena / the steam from dinner
				for k in 4:
					var f := fposmod(t * 0.4 + k * 0.25, 1.0)
					_glow(ci, SEAT + 84.0 + sin(f * 6.0 + k) * 5.0 - x, 208.0 - f * 34.0, 16, 22, Color(0.9, 0.94, 1.0, 0.24 * sin(f * PI)))


## Una llamarada: tres lenguas, una dentro de otra, que se retuercen / A blaze: three tongues, one inside another, writhing
func _fire(ci: CanvasItem, px: float, base: float, w: float, h: float, seed_: int, a := 1.0) -> void:
	const C := ["c8321c", "f0742a", "ffc84a"]
	_glow(ci, px, base - h * 0.4, w * 3.2, h * 2.6, Color(1.0, 0.45, 0.14, 0.3 * a))
	for q in 3:
		var k := 1.0 - q * 0.29
		for n in 3:            # la del centro, más alta / the middle one, taller
			var hh := h * k * (1.0 if n == 1 else 0.64) * (0.82 + 0.18 * sin(t * (7.0 + n * 1.7) + seed_ * 2.1 + n) + 0.08 * sin(t * 17.0 + seed_ + n * 3.0))
			var ww := w * k * 0.34
			var cx := px + (n - 1) * w * 0.3 * k
			var pts := PackedVector2Array()
			for e in 9:
				var f := e / 8.0
				var bend := sin(t * 6.0 + seed_ + n * 1.3 - f * 3.2) * w * 0.13 * f
				pts.append(Vector2(cx + bend - ww * pow(1.0 - f, 0.62) * (1.0 + 0.24 * sin(f * 7.0 - t * 8.0 + seed_)), base - hh * f + _y()))
			for e in range(7, -1, -1):
				var f := e / 8.0
				var bend := sin(t * 6.0 + seed_ + n * 1.3 - f * 3.2) * w * 0.13 * f
				pts.append(Vector2(cx + bend + ww * pow(1.0 - f, 0.62) * (1.0 + 0.24 * sin(f * 6.0 - t * 8.0 + seed_ + 2.0)), base - hh * f + _y()))
			ci.draw_colored_polygon(pts, Color(Color(String(C[q])), a))


## El crío: hecho un ovillo hasta que llega; luego, en sus brazos / The child: curled up until he arrives; then, in his arms
const LOST := 291.0


## Cuánto se agacha por la viga / How far he ducks because of the beam
func _duck(now: float) -> float:
	return _key(now, [[50.2, 0.0], [50.5, 1.0], [51.4, 0.6], [52.4, 1.0], [54.0, 1.0], [54.6, 0.0]])


func _child_at() -> Vector2:
	var k := _key(t, [[FIND + 0.7, 0.0], [FIND + 1.5, 1.0]])
	var x := _left(3)
	var bob := 2.0 * sin(_table(_phase, t) * TAU * 2.0) * _go(t)
	return Vector2(LOST - x, 299.0).lerp(Vector2(_hx() + 40.0 + 8.0 * _duck(t), 254.0 + bob + 34.0 * _duck(t)), k)


func _child(ci: CanvasItem) -> void:
	var k := _key(t, [[FIND + 0.6, 0.0], [FIND + 1.4, 1.0]])
	var p := _child_at()
	var x := p.x
	LifeRig.draw(ci, "kid_a", p + Vector2(0, _y()), {"key": "saved", "face": -1.0, "size": 0.8, "mv": 0.0, "t": t, "sit": lerpf(1.0, 0.75, k), "seat": lerpf(14.0, 40.0, k), "torso": lerpf(0.42, 0.1, k), "nod": _key(t, [[FIND - 0.6, 0.7], [FIND, -0.1], [FIND + 0.9, -0.1], [FIND + 1.7, 0.42]]) + 0.03 * sin(t * 9.0),
		"eyes": "_blink" if k > 0.9 and fposmod(t, 2.6) < 1.5 else "_sad", "reach": 1.0, "reach2": 1.0, "reach_to": Vector2(20.0, 20.0).lerp(Vector2(30.0, -6.0), k), "reach2_to": Vector2(22.0, 16.0).lerp(Vector2(28.0, -14.0), k), "tint": Color(1.0, 0.8, 0.66)})


func _paint_crowd(ci: CanvasItem, id: String, x: float, i: int) -> void:
	match id:
		"u_park":              # el dueño del globo / the balloon's owner
			for g: Array in [[190.0, 1], [640.0, 2], [700.0, 3]]:
				_person(ci, "kid", g[1], float(g[0]) - x, {"mv": 0.0, "y": 295.0 - 4.0 * absf(sin(t * 4.0 + float(g[0]))), "flail": 0.4 + 0.4 * sin(t * 4.0 + float(g[0])), "size": 0.92})
		"u_snow":              # los que no tienen adónde ir / those with nowhere to go
			_person(ci, "old", 1, 542.0 - x, {"key": "homeless", "mv": 0.0, "face": -1.0, "y": 296.0, "lean": 0.12, "droop": 0.24 - 0.2 * smoothstep(SOUP - 0.6, SOUP + 0.4, t), "reach": smoothstep(SOUP - 0.6, SOUP + 0.1, t), "reach_to": Vector2(_key(t, [[SOUP + 0.5, 19.0], [SOUP + 1.4, 13.0]]), _key(t, [[SOUP + 0.5, 34.0], [SOUP + 2.0, 6.0]]))})
			for g: Array in [[318.0, 0, 1.0], [384.0, 2, 1.0], [492.0, 0, -1.0], [820.0, 2, 1.0], [890.0, 1, -1.0]]:
				_person(ci, "old", g[1], float(g[0]) - x, {"mv": 0.0, "face": g[2], "y": 300.0, "lean": 0.16, "droop": 0.26 + 0.03 * sin(t + float(g[0])), "size": 0.94, "reach": 0.8, "reach_to": Vector2(30.0, 16.0)})
		"u_square":            # todos aplauden / everyone applauds
			for k in 12:
				var px := 210.0 + k * 58.0
				var c := absf(sin(t * 8.0 + k * 1.3))
				_person(ci, ["suit", "forty", "teen", "old"][k % 4], k % 3, px - x, {"mv": 0.0, "face": -1.0 if px - x > _hx() else 1.0, "y": 294.0 + (k % 2) * 4.0, "reach": 1.0, "reach_to": Vector2(30.0 + 8.0 * c, -4.0 - 10.0 * float(k % 3 == 0)), "droop": -0.08, "size": 0.9 + 0.05 * (k % 3)})


func _paint_pal(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	if id == "u_snow" and t >= SOUP + 0.3:       # y se lo queda entre las manos / and he keeps it in his hands
		var p := _hand("homeless", Vector2(-200.0, 0.0))
		_spin(ci, "u_cup", p.x, p.y, 0.0)
	match id:
		"u_park":
			_fallen(ci, x)
			_hover(ci, -84.0, 0.0, 0.78, Color(1.05, 1.03, 0.96), {"eyes": "_laugh", "reach": 1.0, "reach_to": Vector2(46.0, -10.0), "hand": "fist"} if t > HELP + 2.3 and t < HELP + 4.0 else {})
		"u_fire":
			if t < FIND + 0.7:
				_child(ci)
		"u_snow":              # ya casi no le hace falta / he hardly needs him any more
			var a := 1.0 - smoothstep(38.6, 41.4, t)
			_hover(ci, -88.0, 150.0 * (1.0 - a), 0.92, Color(0.78, 0.82, 1.02, a))


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"u_snow":
			_flakes(ci, x, 220, Color(1, 1, 1, 0.9))
		"u_fire":
			for k in 6:            # delante, muy cerca / in front, very close
				_fire(ci, fposmod(k * 127.0 - x * 1.35, size.x + 160.0) - 80.0, 262.0 + 40.0 * _low(), 74.0, 50.0 + (k * 19) % 26, k + 20)
			for k in 60:       # pavesas / embers
				var f := fposmod(t * (0.3 + 0.05 * (k % 4)) + k * 0.093, 1.0)
				_px(ci, fposmod(k * 61.0 - x * 1.1 + sin(f * 9.0 + k) * 22.0, size.x + 40) - 20, 240.0 - f * 240.0, 1.8, 1.8, Color(1.0, 0.8 - 0.4 * f, 0.3, 1.0 - f))
			_smoke(ci, x)
			# Cae una viga delante de él y se queda atravesada; pasa por debajo / A beam comes down in front of him and jams across; he goes under it
			var f := t - 50.2
			if f > 0.0:
				var hit := clampf(f / 0.3, 0.0, 1.0)
				var shake := sin(f * 60.0) * 3.0 * exp(-maxf(f - 0.3, 0.0) * 9.0) * float(f > 0.3)
				ci.draw_set_transform(Vector2(BEAM - x, lerpf(-70.0, 104.0, hit * hit) + shake + _y()), -0.16 - 0.3 * (1.0 - hit), Vector2.ONE)
				ci.draw_rect(Rect2(-110, -11, 230, 22), Color("15121c"))
				ci.draw_rect(Rect2(-108, -9, 226, 18), Color("4a2416"))
				ci.draw_rect(Rect2(-108, -9, 226, 4), Color("7a3a1e"))
				for k in 15:
					ci.draw_rect(Rect2(-104 + k * 15, -3 + (k * 5) % 9, 9, 2), Color(1.0, 0.5 + 0.3 * sin(t * 6.0 + k), 0.16))
				ci.draw_set_transform(Vector2.ZERO)
				for k in 3:
					_fire(ci, BEAM - 60.0 + k * 58.0 - x, 98.0 - k * 9.0 + shake, 26.0, 26.0 + 6.0 * k, k + 40, smoothstep(0.3, 0.8, f))
				if f > 0.3 and f < 1.7:
					for k in 40:       # chispas / sparks
						var g := f - 0.3
						var a := k * 2.399
						var sp := 50.0 + (k * 37) % 110
						_px(ci, BEAM - 40.0 - x + cos(a) * sp * g, 112.0 + sin(a) * sp * g * 0.7 + 90.0 * g * g, 2, 2, Color(1.0, 0.75, 0.3, 1.0 - g / 1.4))
		"u_square":
			_confetti(ci, x, 120)
		"u_home":
			ci.draw_rect(Rect2(Vector2(-500, -400), size + Vector2(1000, 800)), Color(0.03, 0.05, 0.14, 0.26))
			_glow(ci, 848.0 - x, 130, 190, 170, Color(1.0, 0.86, 0.6, 0.2))
			_facade(ci, x)


func _smoke(ci: CanvasItem, x: float) -> void:
	for k in 12:
		var f := fposmod(t * 0.12 + k * 0.083, 1.0)
		_glow(ci, fposmod(k * 97.0 - x * 0.9 + 60.0 * f, size.x + 300.0) - 150.0, 90.0 - 50.0 * f + (k % 3) * 14.0, 240, 100, Color(0.08, 0.05, 0.07, 0.34 * sin(f * PI)))


## La fachada: solo existe cuando la cámara sale / The facade: it only exists once the camera leaves
func _facade(ci: CanvasItem, x: float) -> void:
	if t < reveal:
		return
	var a := smoothstep(reveal, reveal + 1.4, t)
	var at := Vector2(_r(SEAT - 566.0 + 410.0 - WIN.x - x), _r(76.0 - WIN.y + _y()))
	var tx := LifeRig.tex("u_facade")
	ci.draw_texture_rect(tx, Rect2(at, tx.get_size() / Z), false, Color(0.86, 0.88, 1.0, a))
	# Las demás ventanas, una a una / The other windows, one by one
	var order := 0
	for i in 5:
		for j in 4:
			if i == 2 and j == 1:
				continue
			var when := 97.0 + fposmod(order * 0.618, 1.0) * 6.4
			order += 1
			var off := smoothstep(when, when + 0.15, t)
			if off > 0.0:
				ci.draw_texture_rect(LifeRig.tex("u_dark"), Rect2(at + Vector2(40 + i * 380, 40 + j * 232), Vector2(300, 155)), false, Color(1, 1, 1, off))
			else:
				_glow(ci, at.x + 190.0 + i * 380.0, at.y - _y() + 118.0 + j * 232.0, 420, 260, Color(1.0, 0.8, 0.5, 0.12 * a))
	_flakes(ci, x, 260, Color(1, 1, 1, 0.8 * a), 0.07)
	# SuperK pasa de largo: hay otros a los que ayudar / SuperK flies past: there are others to help
	var f := (t - 94.0) / 7.0
	if f > 0.0 and f < 1.0:
		_flying(ci, -520.0 + 1100.0 * f, 40.0 - 90.0 * f, Color(0.72, 0.76, 1.0), 0.62)


func _act(o: Dictionary, now: float) -> void:
	if now > 13.6 and now < 27.6:                # juega a volar / he plays at flying
		o["droop"] = -0.06
		o["at"].y -= 3.0 * absf(sin(now * 4.0)) * _go(now)
		if now > HELP - 0.6 and now < HELP + 4.2:      # se agacha, le da la mano y tira de él / he crouches, takes his hand and pulls
			var x := _left(1)
			o["crouch"] = _key(now, [[HELP - 0.4, 0.0], [HELP + 0.3, 15.0], [HELP + 1.0, 17.0], [HELP + 1.9, 0.0]])
			o["torso"] = _key(now, [[HELP - 0.5, 0.03], [HELP + 0.3, 0.5], [HELP + 1.0, 0.54], [HELP + 1.5, 0.1], [HELP + 1.9, -0.1], [HELP + 2.5, 0.03]])
			o["nod"] = _key(now, [[HELP - 0.6, 0.0], [HELP + 0.2, 0.34], [HELP + 1.0, 0.3], [HELP + 1.9, 0.1], [HELP + 2.6, 0.06]])
			o["reach"] = _key(now, [[HELP - 0.3, 0.0], [HELP + 0.35, 1.0], [HELP + 2.4, 1.0], [HELP + 2.8, 0.0]])
			o["reach_at"] = _grip(x)
			o["hand"] = "fist" if now > HELP + 0.8 and now < HELP + 2.5 else "open"
			o["reach2"] = _key(now, [[HELP + 0.2, 0.0], [HELP + 0.6, 1.0], [HELP + 1.4, 1.0], [HELP + 2.0, 0.0]])
			o["reach2_to"] = Vector2(16.0, 34.0)
			o["mv"] = 0.0
			if now > HELP + 2.3 and now < HELP + 4.0:
				o["mouth"] = "laugh"
	elif now > 32.0 and now < 38.8:              # un vaso de sopa / a cup of soup
		o["reach"] = _key(now, [[32.2, 0.0], [33.4, 0.7], [SOUP - 0.7, 0.7], [SOUP, 1.0], [SOUP + 0.6, 1.0], [SOUP + 1.6, 0.0]])
		o["reach_to"] = Vector2(lerpf(30.0, 50.0, smoothstep(SOUP - 0.7, SOUP, now)), 6.0)
		if now < SOUP + 0.3:
			o["item"] = "u_cup"
			o["item_fix"] = 0.0
		o["nod"] = _key(now, [[32.0, 0.1], [SOUP, 0.16], [SOUP + 1.4, 0.0], [38.0, 0.0], [38.8, 0.1]])
	elif now > 44.0 and now < 56.6:              # con el crío a cuestas / with the child on his back
		# Se agacha, lo coge en brazos y sale; se cubre de la viga y pasa por debajo / He crouches, gathers him up and heads out; he shields them from the beam and ducks under it
		var got := _key(now, [[FIND + 0.1, 0.0], [FIND + 0.7, 1.0], [55.8, 1.0], [56.6, 0.0]])
		var duck := _duck(now)
		o["crouch"] = _key(now, [[FIND - 0.4, 0.0], [FIND + 0.5, 34.0], [FIND + 0.8, 34.0], [FIND + 1.7, 0.0]]) + 26.0 * duck
		o["torso"] = float(o["lean"]) + _key(now, [[FIND - 0.4, 0.0], [FIND + 0.5, 0.46], [FIND + 0.8, 0.44], [FIND + 1.6, -0.06], [FIND + 2.2, 0.06]]) + 0.2 * duck + 0.03 * sin(now * 16.0) * _key(now, [[48.4, 0.0], [48.7, 1.0], [49.5, 1.0], [49.9, 0.0]])
		o["nod"] = 0.06 + _key(now, [[FIND - 0.4, 0.0], [FIND + 0.4, 0.34], [FIND + 1.7, 0.06], [48.4, 0.04], [48.7, 0.26], [49.8, 0.04]]) + 0.16 * duck
		o["reach"] = got
		o["reach2"] = got
		var c := _child_at()
		o["reach_at"] = _at(c.x + 2.0, c.y - 34.0)
		o["reach2_at"] = _at(c.x + 8.0, c.y - 60.0)
		o["hand"] = "open"
		o["shut"] = (now > 50.35 and now < 51.1) or (now > 48.6 and now < 49.4)
		if now >= FIND + 0.7 and now < 57.7:
			o["carry"] = _child
	elif now > 60.8 and now < 66.0:              # saluda, le da algo de vergüenza / he waves, a bit embarrassed
		o["reach"] = _key(now, [[61.4, 0.0], [62.2, 1.0], [64.6, 1.0], [65.4, 0.0]])
		o["reach_to"] = Vector2(50.0 + 5.0 * sin(now * 8.0), -36.0 - 3.0 * cos(now * 8.0))
		o["nod"] = _key(now, [[60.8, -0.02], [62.0, -0.1], [64.0, -0.08], [65.2, 0.12], [66.0, -0.02]])
	if now > 75.4:                               # se sienta a cenar / he sits down to dinner
		var up: float = o["lean"]
		o["sit"] = smoothstep(76.2, 76.9, now)
		o["seat"] = 60.0
		o["torso"] = _key(now, [[75.8, up], [76.5, 0.28], [77.1, 0.06], [77.8, 0.08]]) + sin(now * 1.4) * 0.006
		o["at"].y += _key(now, [[76.6, 0.0], [76.95, 3.4], [77.2, -1.0], [77.5, 0.0]])
		o["nod"] = _key(now, [[75.6, 0.24], [76.4, 0.12], [77.2, 0.34], [78.4, 0.28], [79.6, -0.08], [81.6, -0.08], [82.6, 0.3]])
		for d: float in [83.2, 87.4, 91.6]:      # come despacio / he eats slowly
			if now > d and now < d + 3.0:
				o["reach"] = _key(now, [[d, 0.0], [d + 1.0, 1.0], [d + 1.5, 1.0], [d + 2.6, 0.0]])
				# Pincha, se lo lleva a la boca y mastica / He spears some, brings it to his mouth and chews
				o["reach_to"] = Vector2(_key(now, [[d + 0.3, 42.0], [d + 1.0, 49.0], [d + 1.6, 49.0], [d + 2.2, 42.0]]), _key(now, [[d + 0.3, 20.0], [d + 1.0, -1.0], [d + 1.6, -1.0], [d + 2.2, 20.0]]))
				o["item"] = "u_fork"
				o["item_fix"] = _key(now, [[d + 0.4, 0.5], [d + 1.0, -1.15], [d + 1.6, -1.15], [d + 2.2, 0.4]])
				o["nod"] += 0.1 * _key(now, [[d + 0.6, 0.0], [d + 1.1, 1.0], [d + 1.5, 1.0], [d + 1.9, 0.0]])
			if now > d + 1.5 and now < d + 3.6:
				o["nod"] += 0.022 * sin(now * 13.0)
		o["shut"] = fposmod(now, 4.6) < 0.18 or (now > 77.4 and now < 78.2)


func _low() -> float:
	return maxf(smoothstep(17.8, 19.6, t) * (1.0 - smoothstep(HELP + 2.0, HELP + 4.2, t)), smoothstep(FIND - 1.8, FIND - 0.2, t) * (1.0 - smoothstep(FIND + 0.9, FIND + 2.4, t)))


func _frame(c: Dictionary) -> void:
	# Se abre el plano para ver a los que están en el suelo / The shot opens up to show those on the ground
	var low := _low()
	c["zoom"] -= 0.85 * low
	c["at"].y = lerpf(c["at"].y, size.y * (0.5 if t < 30.0 else 0.4), low)
	c["zoom"] -= 0.3 * smoothstep(49.6, 50.4, t) * (1.0 - smoothstep(54.4, 56.0, t))
	var jolt := t - 50.5
	if jolt > 0.0 and jolt < 0.5:
		c["at"].y += sin(jolt * 70.0) * 5.0 * (1.0 - jolt / 0.5)


func _light(c: Color) -> Color:
	if t > 42.0 and t < 57.0:
		c = c * lerpf(1.0, 0.92 + 0.12 * sin(t * 17.0) * sin(t * 7.0), 0.8)
		c.a = 1.0
	if t > 69.0:
		c = c.lerp(Color(0.5, 0.56, 0.8), 0.4 * smoothstep(103.0, 105.0, t))
	return c


func _noises() -> void:
	_once("swoosh", 14.2, "flap", -18.0, 0.8)
	_once("clasp", HELP + 0.8, "fluff", -16.0, 1.1)
	_once("up2", HELP + 1.7, "flap", -20.0, 1.2)
	_once("thanks", HELP + 2.4, "chime", -20.0, 1.0)
	_once("lift", FIND + 0.7, "blanket", -14.0, 1.0)
	_once("cup", SOUP + 0.2, "pin", -24.0, 0.7)
	_once("siren", 42.0, "siren", -20.0, 0.9)
	_once("beam", 50.2, "crack", -9.0, 0.6)
	_once("beam2", 50.5, "land", -8.0, 0.5)
	for k in 9:
		_once("clap%d" % k, 57.6 + k * 1.1, "stampede", -25.0, 1.7)
	_once("door", 70.0, "pillow", -16.0, 0.6)
	_once("sit", 76.8, "blanket", -16.0, 0.7)
	for k in 6:
		_once("off%d" % k, 97.4 + k * 1.05, "ui_click", -24.0, 0.8)
