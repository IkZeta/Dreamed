class_name SvinhoStage
extends LifeStage
## Final de Svinho: el fútbol. De niño se pasan el balón de cabeza en la plaza; de joven le ficha un
## ojeador; debuta en un estadio lleno y, a la carrera, le rompen la rodilla. El hospital, donde la tele
## sigue con el partido; la misma plaza bajo la lluvia. Al final es quien cuida el césped: chuta una
## vez más, en el estadio vacío, y el balón se para justo antes de la línea.
## Svinho's ending: football. As a boy they head the ball to each other in the square; as a teenager a
## scout signs him; he makes his debut in a packed stadium and, at full tilt, his knee is broken. The
## hospital, where the telly carries on with the match; the same square in the rain. In the end he's the
## one looking after the pitch: he takes one more shot, in the empty stadium, and the ball stops just
## short of the line.

const HIT := 54.0
const SHOT := 90.0
const GOAL := 704.0        # la línea de gol, en el decorado / the goal line, on the set
const SPOT := 420.0        # desde dónde chuta / where he shoots from


func _plan() -> void:
	music = "music_ending_svinho"
	line = "ENDING_SVINHO_LINE"
	length = 111.0
	reveal = SHOT + 0.5
	reveal_len = 8.0
	reveal_zoom = 1.0
	reveal_at = Vector2(150, 190)
	fading = [1.05, 0.6]
	wet_scenes = ["v_plaza1"]
	loops = {"v_plaza1": "amb_rain"}
	scenes = [
		["s0", 13.0, 8.0, 300.0, Color(0.92, 0.88, 1.0)],
		["v_plaza0", 27.4, 13.0, 200.0, Color(1.06, 1.02, 0.94)],
		["v_academy", 41.6, 35.0, 420.0, Color(1.02, 1.02, 1.0)],
		["v_stadium1", 56.6, 43.0, 120.0, Color(1.0, 1.02, 1.1)],
		["v_hospital", 71.4, 65.0, 440.0, Color(0.94, 1.0, 1.0)],
		["v_plaza1", 84.0, 78.0, 520.0, Color(0.72, 0.76, 0.88)],
		["v_stadium0", 999.0, 88.0, SPOT, Color(0.66, 0.72, 0.92)],
	]
	ages = [
		{"id": "kidpj", "at": -9.0, "stride": 11.0, "pace": 33.0, "lean": 0.02, "droop": 0.21},
		{"id": "striker", "at": 14.6, "stride": 12.0, "pace": 40.0, "lean": 0.0, "droop": -0.02},
		{"id": "youth", "at": 29.0, "stride": 18.0, "pace": 54.0, "lean": 0.04, "droop": 0.0},
		{"id": "pro", "at": 43.4, "stride": 22.0, "pace": 62.0, "lean": 0.04, "droop": -0.02},
		{"id": "injured", "at": 58.6, "stride": 12.0, "pace": 26.0, "lean": 0.1, "droop": 0.22},
		{"id": "keeper", "at": 83.4, "stride": 13.0, "pace": 28.0, "lean": 0.06, "droop": 0.2},
	]
	stops = [[-5.0, 8.4], [33.2, 37.4], [HIT + 0.3, 60.6, 0.12], [63.0, 67.4], [76.0, 80.4], [88.0, 999.0]]
	rushes = [[29.6, 32.8, 1.8], [45.0, HIT + 0.4, 2.9]]


func _paint_back(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	if id == "s0":
		return
	_layer(ci, id, x)
	match id:
		"v_hospital":
			# El partido sigue en la tele / The match goes on on the telly
			var r := Rect2(_r(447.0 - x), 73.0 + _y(), 106, 64)
			ci.draw_rect(r, Color("48aa56"))
			for k in 4:
				ci.draw_rect(Rect2(r.position + Vector2(k * 28, 22), Vector2(14, 42)), Color("3e9a4c"))
			ci.draw_rect(Rect2(r.position, Vector2(106, 22)), Color("3a4a78"))
			for k in 40:
				ci.draw_rect(Rect2(r.position + Vector2((k * 13) % 104, 3 + (k * 7) % 17), Vector2(2, 2)), [Color("e8b890"), Color("3a8aa8"), Color("e4ecf4")][k % 3])
			for k in 6:
				var px := 53.0 + sin(t * (0.9 + k * 0.2) + k * 1.9) * 44.0
				ci.draw_rect(Rect2(r.position + Vector2(px, 34 + (k * 5) % 20), Vector2(3, 7)), Color("3a8aa8") if k % 2 == 0 else Color("e8484a"))
			ci.draw_rect(Rect2(r.position + Vector2(53.0 + sin(t * 1.4) * 40.0, 48.0 + cos(t * 2.1) * 6.0), Vector2(2, 2)), Color.WHITE)
			_glow(ci, 500.0 - x, 105, 170, 130, Color(0.6, 1.0, 0.8, 0.2))
		"v_plaza1":
			_rain(ci, 200, 0.25, 7.0, 0.7)
		"v_stadium1":
			# Fogonazos en la grada / Flashes in the stands
			for k in 26:
				var f := fposmod(t * 1.7 + k * 0.391, 1.0)
				if f < 0.14 and not (t > HIT and t < HIT + 3.0):
					var c := floorf(t * 1.7 + k * 0.391)
					_glow(ci, fposmod(k * 83.0 + c * 137.0 - x, size.x), 40.0 + fposmod(k * 37.0 + c * 53.0, 150.0), 26, 26, Color(1, 1, 1, 0.95))
			_board(ci, x, true)
		"v_stadium0":
			_prop_goal(ci, x)
			_board(ci, x, false)


func _prop_goal(ci: CanvasItem, x: float) -> void:
	_prop(ci, "v_goal", GOAL - x, GY + 2.0, Color(0.7, 0.74, 0.9))
	ci.draw_line(Vector2(GOAL - x, GY + 3 + _y()), Vector2(GOAL + 16.0 - x, GY + 60 + _y()), Color(0.8, 0.9, 0.86, 0.5), 2.4)


## El marcador / The scoreboard
func _board(ci: CanvasItem, x: float, on: bool) -> void:
	var w := 1300.0
	for z in 3:
		var p := Vector2(fposmod(426.0 - x, w) - w + z * w, 34.0 + _y())
		if p.x > -150.0 and p.x < size.x:
			var c := Color("ffd860") if on else Color("3a4260")
			for d: Array in [[20.0, "1"], [92.0, "0" if t < 50.0 or not on else "1"]]:
				_digit(ci, p + Vector2(d[0], 10), d[1], 5.0, c)
			ci.draw_rect(Rect2(p + Vector2(64, 18), Vector2(5, 5)), c)
			ci.draw_rect(Rect2(p + Vector2(64, 30), Vector2(5, 5)), c)


func _digit(ci: CanvasItem, at: Vector2, n: String, s: float, c: Color) -> void:
	var g: Array = {"0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"]}[n]
	for y in 5:
		for x in 3:
			if g[y][x] == "1":
				ci.draw_rect(Rect2(at + Vector2(x, y) * s, Vector2(s - 0.6, s - 0.6)), c)


func _paint_crowd(ci: CanvasItem, id: String, x: float, i: int) -> void:
	match id:
		"v_plaza0":
			for g: Array in [[560.0, 0], [612.0, 2], [820.0, 1]]:
				_person(ci, "kid", g[1], float(g[0]) - x, {"mv": 0.0, "face": -1.0 if int(g[1]) != 0 else 1.0, "y": 296.0 - 5.0 * absf(sin(t * 5.0 + float(g[0]))), "flail": 0.5 + 0.4 * sin(t * 5.0 + float(g[0])), "size": 0.94, "droop": -0.06})
		"v_academy":           # los ojeadores / the scouts
			_person(ci, "suit", 0, 502.0 - x, {"mv": 0.0, "face": -1.0, "hold": "talk" if t < 34.0 else "", "y": 298.0, "size": 0.98, "reach": _key(t, [[34.0, 0.0], [34.8, 1.0], [36.2, 1.0], [36.9, 0.0]]), "reach_at": _at(_hx() + 43.0, 192.0 + 3.0 * sin(t * 9.0) * float(t > 34.8 and t < 36.2)), "key": "scout", "hand": "fist" if t > 34.7 and t < 36.4 else "open"})
			_person(ci, "forty", 2, 574.0 - x, {"mv": 0.0, "face": -1.0, "hold": "phone", "y": 298.0, "size": 0.95})
			for k in 3:
				_walker(ci, i, "teen", k, 120.0 - k * 90.0, 29.0, 112.0 + k * 9.0, {"stride": 30.0, "run": 1.0, "lean": 0.18, "y": 290.0, "size": 0.9})
		"v_stadium1":          # los defensas / the defenders
			if t < HIT + 3.4:
				for k in 3:
					var gap := lerpf(70.0 + k * 46.0, 40.0 + k * 40.0, smoothstep(46.0, HIT, t))
					var mv := 1.0 - smoothstep(HIT + 0.2, HIT + 1.0, t)
					_person(ci, "teen" if k == 1 else "suit", k, _hx() - gap, {"as": "rival_" + "abc"[k], "phase": _table(_phase, t) + 0.3 * k + maxf(0.0, t - HIT) * 0.6, "stride": 32.0, "run": mv, "mv": mv, "lean": 0.16, "y": 299.0})
		"v_hospital":
			_walker(ci, i, "forty", 2, 620.0, 60.0, -30.0, {"stride": 18.0, "y": 297.0})
			_person(ci, "suit", 1, 560.0 - x, {"mv": 0.0, "sit": 1.0, "seat": 58.0, "face": -1.0, "y": 298.0, "droop": 0.1})
		"v_plaza1":            # otros niños, otro balón / other kids, another ball
			for k in 3:
				_person(ci, "kid", k, 604.0 + k * 52.0 - x, {"mv": 0.0, "face": -1.0, "y": 297.0 - 3.0 * absf(sin(t * 4.0 + k * 2.0)), "flail": 0.3 + 0.3 * sin(t * 4.0 + k * 2.0) if t < 77.0 or t > 79.6 else 0.2, "droop": -0.1, "size": 0.94})


func _paint_pal(ci: CanvasItem, id: String, x: float, i: int) -> void:
	match id:
		"v_plaza0":
			# Anda de espaldas, de cara a él, y se van pasando el balón / He walks backwards, facing him, and they keep the ball going
			var j := _jump(false)
			_friend_small(ci, "svinho", 102.0, Color(1.06, 1.02, 0.94), {"face": -1.0, "phase": -_table(_phase, t), "y": GY - j[0], "crouch": j[1], "torso": j[2], "nod": j[3], "reach": 0.5, "reach_to": Vector2(20.0 + j[2] * 40.0, 16.0 - j[0]), "reach2": 0.5, "reach2_to": Vector2(24.0 - j[2] * 30.0, 12.0 - j[0]), "hand": "open", "hand2": "open", "stiff": 1.5,
				"eyes": "_laugh" if fposmod(t, 7.2) > 5.0 else ("_blink" if absf(j[4]) < 0.05 else "")})
		"v_academy":
			_friend(ci, "svinho", _arrive(i, -92.0), Color(1.02, 1.02, 1.0), {"run": _rush(t), "stride": _mix(t, "stride") * lerpf(1.0, 1.5, _rush(t)), "flail": 0.7 * smoothstep(35.0, 35.6, t) * (1.0 - smoothstep(37.0, 37.6, t)) * (0.7 + 0.3 * sin(t * 9.0))})
		"v_stadium1":          # corre a su lado hasta que ya no / he runs beside him until he doesn't
			var a := 1.0 - smoothstep(47.0, 50.0, t)
			if a > 0.0:
				_friend(ci, "svinho", _arrive(i, 94.0), Color(1.0, 1.02, 1.1, a), {"run": _rush(t), "stride": _mix(t, "stride") * lerpf(1.0, 1.5, _rush(t)), "lean": 0.08})
		"v_hospital", "v_plaza1":
			_crutch(ci)
		"v_stadium0":          # en la grada, él solo / in the stands, all alone
			var a := smoothstep(99.0, 101.0, t) * (1.0 - smoothstep(106.0, 108.4, t))
			if a > 0.0:
				LifeRig.draw(ci, "svinho", Vector2(610.0 - x, 224.0 + _y()), {"face": -1.0, "sit": 1.0, "mv": 0.0, "seat": 40.0, "size": 0.5, "t": t, "torso": 0.1, "nod": 0.2, "tint": Color(0.66, 0.74, 1.0, 0.75 * a)})


const TOUCH := 1.0         # lo que tarda el balón de uno a otro / how long the ball takes from one to the other


## Le toca a él darle en el momento par; al amigo, en el impar. Devuelve cuánto falta para (o hace de) su toque
## His touches fall on even beats; his friend's, on odd ones. Returns the time to (or since) his touch
func _beat_to(his: bool, now: float) -> float:
	return fposmod(now - (0.0 if his else TOUCH) + TOUCH, TOUCH * 2.0) - TOUCH


## El cabezazo: mira la pelota, se agacha, salta, le da con la frente y cae. [salto, agacharse, torso, cabeza, tiempo]
## The header: he watches the ball, dips, jumps, meets it with his forehead and lands. [jump, crouch, torso, head, time]
func _jump(his: bool, now := -1.0) -> Array:
	var d := _beat_to(his, t if now < 0.0 else now)
	return [_key(d, [[-0.2, 0.0], [0.0, 13.0], [0.24, 0.0]]), _key(d, [[-0.62, 0.0], [-0.24, 9.0], [-0.08, 0.0], [0.2, 0.0], [0.32, 6.0], [0.56, 0.0]]),
		_key(d, [[-0.6, 0.02], [-0.14, -0.15], [0.03, 0.15], [0.3, 0.08], [0.6, 0.02]]), _key(d, [[-0.8, -0.2], [-0.16, -0.42], [0.03, 0.02], [0.2, -0.04], [0.5, -0.26], [1.0, -0.2]]), d]


## Dónde está el balón en el último chut: rueda, y se queda a un palmo / Where the ball is on the last shot: it rolls, and stops a hand short
func _roll() -> float:
	return SPOT + 24.0 + (GOAL - 11.0 - SPOT - 24.0) * (1.0 - pow(1.0 - clampf((t - SHOT) / 12.6, 0.0, 1.0), 2.4))


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"v_plaza0":
			if t > 13.4:
				# De frente a frente, con su parábola / From forehead to forehead, on its parabola
				var f := fposmod(t, TOUCH) / TOUCH
				var mine := _beat_to(true, t) >= 0.0
				var a := _on_head("striker", "striker", Vector2(0.62, 1.0), Vector2(_hx() + 26.0, 80.0)) + Vector2(4, -7)
				var b := _on_head("pal_svinho", "svinho", Vector2(0.62, 1.0), Vector2(_hx() + 80.0, 80.0)) + Vector2(-4, -7)
				var p := a.lerp(b, f) if mine else b.lerp(a, f)
				var hit := maxf(0.0, 1.0 - minf(f, 1.0 - f) * 12.0)
				ci.draw_set_transform(Vector2(p.x, p.y - 4.0 * 34.0 * f * (1.0 - f) + _y()), 0.0, Vector2(1.0 + 0.1 * hit, 1.0 - 0.16 * hit))
				ci.draw_set_transform_matrix(Transform2D(0.0, Vector2(1.0 + 0.1 * hit, 1.0 - 0.18 * hit), 0.0, Vector2(p.x, p.y - 4.0 * 34.0 * f * (1.0 - f) + _y())) * Transform2D(t * 6.0 * (1.0 if mine else -1.0), Vector2.ONE * 0.9 / EndingParts.D, 0.0, Vector2.ZERO))
				ci.draw_texture(LifeRig.tex("v_ball"), EndingParts.AT["v_ball"], Color(1.04, 1.02, 0.96))
				ci.draw_set_transform_matrix(Transform2D.IDENTITY)
		"v_academy":
			var f := (t - 38.4) / 1.7      # un balonazo cruza el cielo / a ball flies across the sky
			if f > 0.0 and f < 1.0:
				_spin(ci, "v_ball", _hx() - 130.0 + 330.0 * f, 150.0 - 90.0 * sin(f * PI), t * 9.0)
		"v_stadium1":
			_confetti(ci, x, 60, smoothstep(44.0, 46.0, t) * (1.0 - smoothstep(HIT, HIT + 1.0, t)))
			# Una sombra que entra a destiempo, y ya no se ve nada más / A shadow coming in too late, and that's all we see
			var f := (t - HIT + 0.34) / 0.34
			if f > 0.0:
				LifeRig.draw(ci, "rival_c", Vector2(_hx() + lerpf(210.0, 46.0, minf(f, 1.0)), GY + 8.0 + _y()), {"face": -1.0, "phase": t * 1.9, "stride": 34.0, "run": 1.0, "lean": -0.2, "t": t, "size": 1.12, "tint": Color(0.1, 0.1, 0.16), "droop": 0.0, "reach": 0.8, "reach_to": Vector2(40.0, -10.0)})
		"v_plaza1":
			var f := t - 76.6              # el balón se les escapa y se lo devuelve / the ball gets away and he gives it back
			if f > 0.0 and f < 0.7:
				var h := _hand("injured", Vector2(_hx() + 46.0, 168.0))
				_spin(ci, "v_ball", lerpf(604.0 - x, h.x, f / 0.7), lerpf(168.0, h.y, f / 0.7) - 34.0 * sin(f / 0.7 * PI), f * 9.0, Color(0.8, 0.84, 0.94))
			var g := t - 79.7
			var from := _let_go("give", 79.7, "injured", Vector2(_hx() + 46.0, 168.0))
			if g > 0.0 and g < 0.8:
				_spin(ci, "v_ball", lerpf(from.x, 630.0 - x, g / 0.8), lerpf(from.y, 168.0, g / 0.8) - 40.0 * sin(g / 0.8 * PI), g * 9.0, Color(0.8, 0.84, 0.94))
			_splashes(ci)
			_rain(ci, 260, 0.3, 11.0, 1.25)
		"v_stadium0":
			if t > SHOT:
				var bx := _roll()
				_glow(ci, bx - x, GY + 3.0, 34, 9, Color(0, 0, 0, 0.5))
				_spin(ci, "v_ball", bx - x, GY - 9.0, (bx - SPOT) / 12.0, Color(0.86, 0.9, 1.0))
			# Un foco encendido, hasta que también se apaga / One floodlight on, until it goes off too
			var on := 1.0 - smoothstep(106.6, 106.8, t)
			_glow(ci, 560.0 - x, GY - 30.0, 560, 260, Color(0.8, 0.9, 1.0, 0.22 * on))
			_glow(ci, 95.0 - x, -54, 120, 80, Color(0.86, 0.94, 1.0, 0.7 * on))
			ci.draw_rect(Rect2(Vector2(-300, -300), size + Vector2(600, 600)), Color(0.0, 0.0, 0.03, 0.6 * (1.0 - on)))
			_mist(ci, x, 0.7, 290.0, 0.1)


## La muleta, bajo el brazo / The crutch, under his arm
func _crutch(ci: CanvasItem) -> void:
	var a := smoothstep(57.4, 59.0, t) * (1.0 - smoothstep(81.2, 83.0, t))
	if a <= 0.0:
		return
	var o := _pose(0, t)
	var g := _table(_phase, t)
	_spin(ci, "v_crutch", (o["at"] as Vector2).x + 21.0, 222.0 + 2.0 * sin(g * TAU * 2.0), 0.16 * sin(g * TAU) * _go(t) - 0.04, Color(_light(scenes[_scene_at(t)][4]), a))


## El golpe no se ve: negro de repente / The blow isn't shown: sudden black
func _black() -> float:
	return smoothstep(HIT, HIT + 0.03, t) * (1.0 - smoothstep(58.0, 60.4, t))


func _seen() -> bool:
	return t < HIT + 0.2 or t > 57.0


func _act(o: Dictionary, now: float) -> void:
	if now > 13.6 and now < 27.6:                # de cabeza / headers
		var j := _jump(true, now)
		var on := smoothstep(13.6, 14.4, now) * (1.0 - smoothstep(26.8, 27.6, now))
		o["at"].y -= float(j[0]) * on
		o["crouch"] = float(j[1]) * on
		o["torso"] = lerpf(o["lean"], j[2], on)
		o["nod"] = lerpf(float(o["droop"]), j[3], on)
		o["reach"] = 0.5 * on            # los brazos equilibran / his arms balance him
		o["reach_to"] = Vector2(18.0 + float(j[2]) * 60.0, 14.0 - float(j[0]))
		o["reach2"] = 0.5 * on
		o["reach2_to"] = Vector2(24.0 - float(j[2]) * 50.0, 12.0 - float(j[0]))
		o["stiff"] = 1.5
		o["shut"] = absf(j[4]) < 0.06
		if fposmod(now, 7.2) > 4.6 and fposmod(now, 7.2) < 6.4:
			o["mouth"] = "laugh"
	elif now > 33.0 and now < 37.6:              # le dan la mano / they shake his hand
		o["reach"] = _key(now, [[34.0, 0.0], [34.8, 1.0], [36.2, 1.0], [36.9, 0.0]])
		o["reach_at"] = _at(_hx() + 43.0, 192.0 + 3.0 * sin(now * 9.0) * float(now > 34.8 and now < 36.2))
		o["hand"] = "fist" if now > 34.7 and now < 36.4 else "open"
		o["nod"] = -0.02 + 0.06 * absf(sin(now * 3.0)) * float(o["reach"])
	elif now > 46.0 and now < HIT:               # a tope, mirando atrás de reojo / flat out, glancing back
		o["torso"] = 0.2 + 0.02 * sin(now * 9.0)
		o["nod"] = 0.06 + _key(now, [[49.6, 0.0], [50.0, -0.12], [50.8, -0.12], [51.2, 0.0]])
	elif now > 58.0 and now < 83.0:              # cojea / he limps
		var g := _table(_phase, now)
		o["torso"] = float(o["lean"]) + 0.07 * sin(g * TAU) * float(o["mv"])
		o["at"].y += 3.4 * maxf(0.0, sin(g * TAU)) * float(o["mv"])
		if now > 62.8 and now < 67.8:            # mira la tele / he watches the telly
			o["nod"] = _key(now, [[62.8, 0.25], [63.8, -0.12], [66.0, -0.12], [67.0, 0.34], [67.8, 0.25]])
			o["shut"] = o["shut"] or (now > 66.4 and now < 67.4)
		elif now > 75.8 and now < 81.0:          # tiene el balón en las manos otra vez / the ball's in his hands again
			o["reach"] = _key(now, [[76.7, 0.0], [77.25, 1.0], [79.9, 1.0], [80.5, 0.0]])
			o["reach_to"] = Vector2(_key(now, [[77.25, 46.0], [77.45, 36.0], [79.3, 38.0], [79.5, 30.0], [79.72, 54.0]]), _key(now, [[77.25, -2.0], [77.5, 14.0], [78.0, 9.0], [79.3, 9.0], [79.5, 16.0], [79.72, -8.0]]))
			o["stiff"] = 1.4
			o["nod"] = _key(now, [[76.4, 0.25], [77.4, 0.3], [79.0, 0.3], [79.8, 0.02], [81.0, 0.25]])
			if now > 77.28 and now < 79.7:
				o["item"] = "v_ball"
	elif now > 84.0:
		var up: float = o["lean"]
		if now < SHOT - 0.9:                     # entra con el balón bajo el brazo / he walks in with the ball
			o["reach"] = 1.0
			o["reach_to"] = Vector2(30.0, 14.0)
			o["item"] = "v_ball"
		else:                                    # lo suelta y le pega / he drops it and strikes
			o["reach"] = _key(now, [[SHOT - 0.9, 1.0], [SHOT - 0.6, 0.6], [SHOT, 0.0]])
			o["reach_to"] = Vector2(34.0, 20.0)
		o["torso"] = _key(now, [[SHOT - 0.8, up], [SHOT - 0.3, 0.26], [SHOT + 0.08, -0.26], [SHOT + 0.35, -0.2], [SHOT + 1.1, 0.04], [SHOT + 2.0, up]])
		o["nod"] = _key(now, [[87.4, 0.23], [88.4, 0.32], [89.0, -0.04], [SHOT - 0.4, 0.2], [SHOT + 0.3, 0.0], [102.0, 0.0], [104.0, 0.34]])
		o["at"].y += _key(now, [[SHOT - 0.4, 0.0], [SHOT, -3.0], [SHOT + 0.5, 1.6], [SHOT + 1.0, 0.0]])
		if now > SHOT - 0.35 and now < SHOT + 0.7:
			o["mv"] = 1.0
			o["phase"] = _key(now, [[SHOT - 0.35, 0.62], [SHOT + 0.1, 1.02], [SHOT + 0.7, 1.1]])
			o["stride"] = 30.0
		o["shut"] = fposmod(now, 4.3) < 0.16 or (now > 103.4 and now < 105.0)


func _light(c: Color) -> Color:
	if t > 106.6:
		c = c.lerp(Color(0.24, 0.26, 0.4), smoothstep(106.6, 106.8, t))
	return c


func fade() -> float:
	return maxf(super(), _black())


func _frame(c: Dictionary) -> void:
	var air := smoothstep(12.6, 14.6, t) * (1.0 - smoothstep(26.0, 28.0, t))      # sitio para el balón / room for the ball
	c["zoom"] -= 0.45 * air
	c["at"].y += 16.0 * air
	c["zoom"] -= 0.2 * smoothstep(45.0, 47.0, t) * (1.0 - smoothstep(HIT, HIT + 0.1, t))

func _noises() -> void:
	for k in 13:
		_once("head%d" % k, 14.0 + k * TOUCH, "fluff", -16.0, 1.25 + 0.1 * (k % 2))
	_once("whistle", 44.4, "whistle", -18.0, 1.0)
	for k in 2:
		_once("crowd%d" % k, 45.0 + k * 4.0, "stampede", -20.0, 1.3)
	_once("hit", HIT, "bone", -7.0, 0.8)
	_once("fall", HIT + 0.32, "land", -10.0, 0.5)
	_once("whistle2", HIT + 1.7, "whistle", -26.0, 0.8)
	_once("catch", 77.26, "fluff", -16.0, 0.9)
	_once("give", 79.7, "kick", -20.0, 1.2)
	_once("shot", SHOT, "kick", -10.0, 0.9)
	_once("lamp", 106.6, "pan_clang", -18.0, 0.4)
