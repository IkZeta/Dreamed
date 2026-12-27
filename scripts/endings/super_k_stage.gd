class_name SuperKStage
extends LifeStage
## Final de SuperK: ayudar a los demás. De niño, con una capa, devuelve un globo; de joven reparte
## sopa a los que duermen en la calle; de mayor saca a un crío de un incendio y la plaza entera le
## aplaude. Luego llega a casa, y cena solo delante de sus medallas. La cámara sale por la ventana: en
## todas las demás hay una familia. Se van apagando, y la suya es la última.
## SuperK's ending: helping others. As a boy, in a cape, he returns a balloon; as a teenager he hands
## out soup to those who sleep in the street; as a man he carries a child out of a fire and the whole
## square applauds him. Then he gets home, and has dinner alone in front of his medals. The camera
## leaves through the window: every other one has a family in it. They go dark, and his is the last.

const BALLOON := 21.0
const GIVEN := BALLOON + 1.9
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
	stops = [[-5.0, 8.4], [19.8, 23.4], [33.6, 38.0], [49.0, 51.4], [61.4, 65.4], [75.8, 999.0]]


## SuperK volando a su lado, tumbado en el aire / SuperK flying beside him, stretched out in the air
func _flying(ci: CanvasItem, dx: float, y: float, tint: Color, sc := 1.0, face := 1.0) -> void:
	var a := 1.12 + 0.05 * sin(t * 2.0)
	var at := Vector2(_hx() + dx, y + 5.0 * sin(t * 2.4) + _y())
	# La cabeza queda en "at": los pies, detrás / His head ends up at "at": his feet, behind
	var feet := at - Vector2(sin(a) * face, -cos(a)) * 176.0 * sc
	LifeRig.draw(ci, "superk", feet, {"tilt": a, "face": face, "size": sc, "mv": 0.0, "t": t, "lean": 0.0, "nod": -0.86, "flail": 0.9, "tint": tint, "eyes": ""})


## SuperK flotando a su lado, de pie en el aire / SuperK hovering beside him, upright in the air
func _hover(ci: CanvasItem, dx: float, up: float, sc: float, tint: Color) -> void:
	_friend(ci, "superk", dx, tint, {"mv": 0.0, "size": sc, "y": GY - 9.0 - up + 4.0 * sin(t * 2.4), "lean": 0.1 * _go(t) + 0.02, "droop": -0.02, "flail": 0.12 + 0.05 * sin(t * 2.0)})


## Quién tiene el globo y dónde / Who's holding the balloon, and where
func _balloon(ci: CanvasItem, x: float) -> void:
	var free := Vector2(lerpf(516.0 - x, _hx() + 46.0, smoothstep(17.6, BALLOON, t)), lerpf(150.0, 128.0, smoothstep(17.6, 19.4, t)) + 4.0 * sin(t * 2.0))
	var his := _hand("caped", free + Vector2(0, 60)) - Vector2(0, 60)
	var kid := _hand("owner", Vector2(516.0 - x, 200.0)) - Vector2(0, 60)
	var p := free.lerp(his, smoothstep(BALLOON - 0.5, BALLOON, t)).lerp(kid, smoothstep(GIVEN - 0.25, GIVEN + 0.1, t))
	_spin(ci, "u_balloon", p.x, p.y, 0.05 * sin(t * 1.6))


func _paint_back(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"u_park", "u_snow", "u_square":
			_layer(ci, id, x)
			if id == "u_snow":
				for b: float in [430.0, 1080.0]:
					_prop(ci, "u_barrel", b - x, 236, Color(0.9, 0.86, 0.96))
					for k in 7:
						var f := fposmod(t * 1.6 + k * 0.143, 1.0)
						_glow(ci, b - x + sin(k * 2.3 + t * 3.0) * 11.0 * (1.0 - f), 182.0 - f * 36.0, 24.0 * (1.0 - f) + 5.0, 30.0 * (1.0 - f) + 5.0, Color(1.0, 0.62 + 0.3 * (1.0 - f), 0.2, 0.75 * (1.0 - f)))
					_glow(ci, b - x, 180, 230, 190, Color(1.0, 0.66, 0.3, 0.34 + 0.05 * sin(t * 13.0)))
		"u_fire":
			_layer(ci, id, x)
			_flames(ci, x, 0.8, 262.0, 0.75)
		"u_home":
			_layer(ci, id, x, 1.0, false)
			_prop(ci, "u_table", SEAT + 74.0 - x, GY, Color(0.86, 0.88, 0.96))
			if t > 79.0:          # el humo de la cena / the steam from dinner
				for k in 4:
					var f := fposmod(t * 0.4 + k * 0.25, 1.0)
					_glow(ci, SEAT + 84.0 + sin(f * 6.0 + k) * 5.0 - x, 208.0 - f * 34.0, 16, 22, Color(0.9, 0.94, 1.0, 0.24 * sin(f * PI)))


func _flames(ci: CanvasItem, x: float, depth: float, base: float, a: float) -> void:
	for k in 60:
		var f := fposmod(t * (1.0 + (k % 5) * 0.16) + k * 0.371, 1.0)
		var px := fposmod(k * 43.0 - x * depth, size.x + 60.0) - 30.0
		_glow(ci, px + sin(f * 7.0 + k) * 8.0, base - f * (70.0 + (k * 13) % 50), 44.0 * (1.0 - f) + 6.0, 56.0 * (1.0 - f) + 8.0, Color(1.0, 0.75 - 0.45 * f, 0.18, a * (1.0 - f)))


func _paint_crowd(ci: CanvasItem, id: String, x: float, i: int) -> void:
	match id:
		"u_park":              # el dueño del globo / the balloon's owner
			_person(ci, "kid", 1, 536.0 - x, {"mv": 0.0, "face": -1.0, "y": 297.0 - 6.0 * absf(sin(t * 6.0)) * smoothstep(BALLOON + 1.4, BALLOON + 1.8, t), "size": 0.8, "droop": -0.2, "key": "owner", "reach": smoothstep(18.0, 19.0, t), "reach_to": Vector2(22.0, _key(t, [[18.0, -20.0], [GIVEN - 0.4, -20.0], [GIVEN, 2.0], [GIVEN + 0.8, -14.0]]))})
			for g: Array in [[250.0, 0], [790.0, 2], [846.0, 0]]:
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
			_hover(ci, -84.0, 0.0, 0.78, Color(1.05, 1.03, 0.96))
			if t >= GIVEN + 0.4:
				_balloon(ci, x)
		"u_snow":              # ya casi no le hace falta / he hardly needs him any more
			var a := 1.0 - smoothstep(38.6, 41.4, t)
			_hover(ci, -88.0, 150.0 * (1.0 - a), 0.92, Color(0.78, 0.82, 1.02, a))


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"u_park":              # el globo: se escapa, lo coge, lo devuelve / the balloon: it gets away, he grabs it, he gives it back
			if t < GIVEN + 0.4:
				_balloon(ci, x)
		"u_snow":
			_flakes(ci, x, 220, Color(1, 1, 1, 0.9))
		"u_fire":
			_flames(ci, x, 1.3, 236.0, 0.8)
			for k in 60:       # pavesas / embers
				var f := fposmod(t * (0.3 + 0.05 * (k % 4)) + k * 0.093, 1.0)
				_px(ci, fposmod(k * 61.0 - x * 1.1 + sin(f * 9.0 + k) * 22.0, size.x + 40) - 20, 240.0 - f * 240.0, 1.8, 1.8, Color(1.0, 0.8 - 0.4 * f, 0.3, 1.0 - f))
			_smoke(ci, x)
			# Cae una viga / A beam comes down
			var f := t - 48.8
			if f > 0.0 and f < 3.0:
				var y := minf(-20.0 + 420.0 * f * f, 150.0)
				ci.draw_set_transform(Vector2(_hx() + 142.0, y + _y()), 0.5 - 0.1 * minf(f, 1.0), Vector2.ONE)
				ci.draw_rect(Rect2(-90, -9, 180, 18), Color("15121c", 1.0 - smoothstep(2.4, 3.0, f)))
				ci.draw_rect(Rect2(-88, -7, 176, 14), Color("3a1a12", 1.0 - smoothstep(2.4, 3.0, f)))
				for k in 12:
					ci.draw_rect(Rect2(-84 + k * 14, -5 + (k * 5) % 8, 7, 2), Color(1.0, 0.6, 0.2, 1.0 - smoothstep(2.4, 3.0, f)))
				ci.draw_set_transform(Vector2.ZERO)
			# El crío, abrazado a su cuello / The child, arms round his neck
			var o := _pose(0, t)
			var a := smoothstep(44.4, 46.0, t)
			if a > 0.0:
				var at: Vector2 = o["at"]
				LifeRig.draw(ci, "kid", at + Vector2(-33.0, -86.0 + 2.0 * sin(_table(_phase, t) * TAU * 2.0)), {"head": "head_crowd1", "mv": 0.0, "size": 0.62, "lean": 0.3, "nod": 0.3, "flail": 0.4, "t": t, "tint": Color(0.36, 0.26, 0.3, a)})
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
		if now > BALLOON - 1.0 and now < BALLOON + 2.8:
			o["reach"] = _key(now, [[BALLOON - 0.9, 0.0], [BALLOON, 1.0], [BALLOON + 1.9, 1.0], [BALLOON + 2.7, 0.0]])
			o["reach_to"] = Vector2(lerpf(44.0, 52.0, smoothstep(BALLOON + 1.2, BALLOON + 1.9, now)), lerpf(-24.0, 4.0, smoothstep(BALLOON + 1.2, BALLOON + 1.9, now)))
			o["nod"] = _key(now, [[BALLOON - 1.0, 0.0], [BALLOON - 0.4, -0.3], [BALLOON + 1.0, -0.24], [BALLOON + 1.8, 0.1], [BALLOON + 2.8, -0.05]])
	elif now > 32.0 and now < 38.8:              # un vaso de sopa / a cup of soup
		o["reach"] = _key(now, [[32.2, 0.0], [33.4, 0.7], [SOUP - 0.7, 0.7], [SOUP, 1.0], [SOUP + 0.6, 1.0], [SOUP + 1.6, 0.0]])
		o["reach_to"] = Vector2(lerpf(30.0, 50.0, smoothstep(SOUP - 0.7, SOUP, now)), 6.0)
		if now < SOUP + 0.3:
			o["item"] = "u_cup"
			o["item_fix"] = 0.0
		o["nod"] = _key(now, [[32.0, 0.1], [SOUP, 0.16], [SOUP + 1.4, 0.0], [38.0, 0.0], [38.8, 0.1]])
	elif now > 44.0 and now < 56.6:              # con el crío a cuestas / with the child on his back
		o["reach"] = smoothstep(44.4, 46.0, now) * (1.0 - smoothstep(55.8, 56.6, now))
		o["reach_to"] = Vector2(16.0, 8.0)
		if now > 48.7 and now < 52.0:            # se agacha y tose / he ducks and coughs
			var k := _key(now, [[48.7, 0.0], [49.1, 1.0], [50.8, 0.8], [52.0, 0.0]])
			o["torso"] = float(o["lean"]) + 0.2 * k + 0.03 * sin(now * 17.0) * k
			o["nod"] = 0.1 + 0.24 * k + 0.05 * sin(now * 17.0) * k
			o["at"].y += 9.0 * k
			o["shut"] = now > 48.9 and now < 50.4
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


func _light(c: Color) -> Color:
	if t > 42.0 and t < 57.0:
		c = c * lerpf(1.0, 0.92 + 0.12 * sin(t * 17.0) * sin(t * 7.0), 0.8)
		c.a = 1.0
	if t > 69.0:
		c = c.lerp(Color(0.5, 0.56, 0.8), 0.4 * smoothstep(103.0, 105.0, t))
	return c


func _noises() -> void:
	_once("swoosh", 14.2, "flap", -18.0, 0.8)
	_once("pop", BALLOON, "rubber", -20.0, 1.2)
	_once("thanks", BALLOON + 1.9, "chime", -20.0, 1.0)
	_once("cup", SOUP + 0.2, "pin", -24.0, 0.7)
	_once("siren", 42.0, "siren", -20.0, 0.9)
	_once("beam", 49.25, "crack", -9.0, 0.6)
	_once("beam2", 49.3, "land", -8.0, 0.5)
	for k in 9:
		_once("clap%d" % k, 57.6 + k * 1.1, "stampede", -25.0, 1.7)
	_once("door", 70.0, "pillow", -16.0, 0.6)
	_once("sit", 76.8, "blanket", -16.0, 0.7)
	for k in 6:
		_once("off%d" % k, 97.4 + k * 1.05, "ui_click", -24.0, 0.8)
