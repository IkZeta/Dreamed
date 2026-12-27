class_name StolkStage
extends LifeStage
## Final de Stolk: mala vida. De niño se junta con el matón del colegio y entre los dos
## acorralan a otro para quitarle el bocadillo; de joven
## pintan paredes de noche; luego Stolk lo deja, y Kroker sigue: rompe un escaparate, corre, le
## alcanzan. La ficha, la galería, la celda, los años. Cuando la cámara se aleja se ve la celda de al
## lado: Stolk está sentado contra el mismo muro, espalda con espalda, y ninguno de los dos lo sabe.
## Stolk's ending: a bad life. As a boy he takes up with the school bully and the two of them
## corner another kid to take his sandwich; as
## a teenager they paint walls at night; then Stolk quits, and Kroker carries on: he smashes a window,
## runs, gets caught. The mugshot, the gallery, the cell, the years. When the camera pulls away we see
## the cell next door: Stolk is sitting against the same wall, back to back, and neither of them knows.

const CORNER := 18.6       # acorralan al niño / they corner the kid
const SNATCH := 20.9
const TOSS := 22.5
const GRAF := 0.62
const SPRAY := 640.0       # dónde pinta / where he paints
const SMASH := 47.3        # rompe el escaparate / he smashes the window
const CAUGHT := 52.4
const FLASHES := [56.6, 58.7]
const WALL := 492.0        # el muro entre las dos celdas / the wall between the two cells


func _plan() -> void:
	music = "music_ending_stolk"
	line = "ENDING_STOLK_LINE"
	length = 103.0
	reveal = 84.4
	reveal_len = 9.5
	reveal_zoom = 1.0
	reveal_at = Vector2(-34, 190)
	fading = [1.0, 0.62]
	loops = {"s2": "amb_school", "k_alley": "amb_city", "k_shops": "amb_city"}
	scenes = [
		["s0", 13.0, 8.0, 300.0, Color(0.92, 0.88, 1.0)],
		["s2", 25.5, 13.0, 90.0, Color(1.0, 1.0, 0.96)],
		["k_alley", 40.0, 33.0, SPRAY, Color(0.72, 0.68, 0.92)],
		["k_shops", 55.0, 47.0, 1522.0, Color(0.66, 0.68, 0.94)],
		["k_mug", 60.6, 57.0, 330.0, Color(1.02, 1.02, 1.04)],
		["k_gallery", 70.5, 60.6, 90.0, Color(0.86, 0.94, 0.94)],
		["k_cell", 999.0, 73.0, 536.0, Color(0.84, 0.9, 0.94)],
	]
	ages = [
		{"id": "kidpj", "at": -9.0, "stride": 11.0, "pace": 33.0, "lean": 0.02, "droop": 0.21},
		{"id": "kidsmile", "at": 14.6, "stride": 11.5, "pace": 35.0, "lean": 0.0, "droop": 0.06, "hold": "strap"},
		{"id": "tagger", "at": 27.4, "stride": 17.0, "pace": 46.0, "lean": 0.04, "droop": 0.08, "hold": "pocket"},
		{"id": "thug", "at": 42.0, "stride": 22.0, "pace": 56.0, "lean": 0.04, "droop": 0.12, "hold": "pocket"},
		{"id": "con", "at": 56.3, "stride": 20.0, "pace": 44.0, "lean": 0.03, "droop": 0.2},
		{"id": "conold", "at": 82.0, "stride": 13.0, "pace": 30.0, "lean": 0.08, "droop": 0.24},
	]
	stops = [[-5.0, 8.4], [CORNER, 23.7], [30.4, 36.6], [46.4, 48.2, 0.5], [CAUGHT, 60.8, 0.35], [72.6, 999.0]]
	rushes = [[36.8, 40.6, 2.3], [48.3, CAUGHT + 0.2, 2.7]]


func _paint_back(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"s2":
			_layer(ci, "s2_mid", x)
		"k_alley":
			_layer(ci, "k_alley", x)
			# La pintada va saliendo de izquierda a derecha / The graffiti appears from left to right
			var done := smoothstep(31.2, 36.2, t)
			var tx := LifeRig.tex("k_graf")
			if done > 0.0:
				# El borde va por gotas, no de un corte / The edge comes in droplets, not as a clean cut
				const C := 8.0
				var full := tx.get_width() + 90.0
				var solid := clampf(floorf((full * done - 90.0) / C) * C, 0.0, tx.get_width())
				var o := Vector2(_r(SPRAY + 42.0 - x), 104.0 + _y())
				if solid > 0.0:
					ci.draw_texture_rect_region(tx, Rect2(o, Vector2(solid, tx.get_height()) * GRAF / Z), Rect2(0, 0, solid, tx.get_height()))
				for i in 12:
					var cx := solid + i * C
					if cx >= tx.get_width():
						break
					for j in ceili(tx.get_height() / C):
						var a := clampf((full * done - cx) / 90.0 * 2.2 - fposmod(sin((cx / C) * 12.9 + j * 78.2) * 437.5, 1.0) * 1.2, 0.0, 1.0)
						if a > 0.0:
							ci.draw_texture_rect_region(tx, Rect2(o + Vector2(cx, j * C) * GRAF / Z, Vector2(C, C) * GRAF / Z), Rect2(cx, j * C, C, C), Color(1, 1, 1, a))
		"k_shops":
			_layer(ci, "k_shops", x)
			if t > SMASH:
				_prop(ci, "k_hole", 1610.0 - x, 170, Color.WHITE, Vector2(0.64, 0.64) * lerpf(0.35, 1.0, 1.0 - pow(1.0 - clampf((t - SMASH) / 0.12, 0.0, 1.0), 3.0)))
		"k_mug":
			_layer(ci, "k_mug", x)
		"k_gallery":
			_layer(ci, "k_gallery", x)
			if fposmod(t * 1.3, 4.0) < 0.12:
				ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.06, 0.08, 0.25))
		"k_cell":
			_sky(ci, 686.0 - x)
			_layer(ci, "k_cell", x, 1.0, false)
			for k in 4:
				_px(ci, 691.0 + k * 10.0 - x, 116, 3, 36, Color("1c2026"))
			_tallies(ci, x)
			# El de la celda de al lado / The one in the cell next door
			LifeRig.draw(ci, "stolkold", Vector2(WALL - 40.0 - x, GY + _y()), {"face": -1.0, "sit": 1.0, "mv": 0.0, "seat": 58.0, "t": t, "torso": 0.02, "nod": 0.26 + sin(t * 0.5) * 0.03, "tint": Color(0.84, 0.9, 0.94),
				"eyes": "_sleep" if fposmod(t, 5.1) < 0.2 else ""})
			# Hasta el final solo hay muro / Until the end there's only wall
			var solid := 1.0 - smoothstep(reveal + 1.6, reveal + 6.0, t)
			if solid > 0.0:
				ci.draw_texture_rect(LifeRig.tex("k_mass"), Rect2(_r(84.0 - x), -80.0 + _y(), 400, 460), false, Color(1, 1, 1, solid))
				_px(ci, 484.0 - x, -80, 3, 460, Color(0.06, 0.06, 0.08, solid))


func _paint_pal(ci: CanvasItem, id: String, _x: float, _i: int) -> void:
	match id:
		"s2":
			if t < SNATCH:             # su bocadillo, todavía en su mano / his sandwich, still in his hand
				_spin(ci, "k_lunch", _kid_x() - 21.0 + _key(t, [[19.5, 0.0], [19.72, 15.0], [20.12, 13.0], [20.36, -9.0], [20.8, 0.0]]), 211.0, -0.2)
			_pal(ci, _key(t, [[16.6, 84.0], [18.6, 124.0], [23.9, 124.0], [25.6, 88.0]]), Color(1.0, 1.0, 0.96), 0.74, 1.0)
		"k_alley":
			_beam(ci, smoothstep(36.2, 36.9, t) * (1.0 - smoothstep(38.6, 39.6, t)))
			_pal(ci, _arrive(2, -84.0), Color(0.72, 0.68, 0.92), 0.92, 1.0)
		"k_shops":
			_beam(ci, smoothstep(CAUGHT - 0.2, CAUGHT + 0.1, t))
			# Stolk se para, le mira y se da la vuelta / Stolk stops, looks at him and turns away
			var left := smoothstep(43.4, 46.2, t)
			if left < 1.0:
				LifeRig.draw(ci, "stolk", Vector2(_hx() - 84.0 - (_table(_dist, t) - _table(_dist, 43.4)) * float(t > 43.4) - 12.0 * left, GY + _y()),
					{"key": "pal_stolk", "face": 1.0 if t < 44.2 else -1.0, "mv": _go(t) if t < 43.4 else 0.6 * float(t > 44.6), "phase": _table(_phase, minf(t, 43.4)) + 0.2 + maxf(0.0, t - 44.6) * 0.7, "stride": 20.0, "t": t,
					"droop": 0.16 * float(t > 43.4), "tint": Color(0.66, 0.68, 0.94, 1.0 - left)})


## El amigo, a su lado / The friend, by his side
func _pal(ci: CanvasItem, dx: float, tint: Color, grown: float, a: float) -> void:
	var b: Array = EndingParts.BONES["stolk"]
	var o := {"bones": [b[0] * grown, b[1] * grown, b[2] * grown, b[3] * grown * grown, b[4] * grown * grown], "hscale": lerpf(1.12, 1.0, (grown - 0.7) / 0.3), "run": _rush(t), "stride": _mix(t, "stride") * lerpf(1.0, 1.5, _rush(t))}
	if t > 30.4 and t < 36.6:         # vigila mientras él pinta / he keeps watch while the other paints
		o["face"] = -1.0 if fposmod(t, 3.4) < 1.9 else 1.0
		o["droop"] = -0.04
	if t > 16.6 and t < 25.6:         # le corta el paso, le empuja y coge el bocadillo al vuelo / he blocks his way, shoves him and catches the sandwich
		o["face"] = -1.0 if t > 18.5 and t < 23.8 else 1.0
		o["mv"] = maxf(_go(t), smoothstep(16.6, 17.0, t) * (1.0 - smoothstep(18.3, 18.7, t)))
		o["phase"] = t * 1.1
		o["laugh"] = _key(t, [[21.1, 0.0], [21.6, 1.0], [22.2, 0.4], [22.5, 0.0]])
		o["reach"] = maxf(_key(t, [[19.75, 0.0], [20.0, 1.0], [20.35, 1.0], [20.8, 0.0]]), _key(t, [[22.45, 0.0], [22.8, 1.0], [25.0, 1.0], [25.5, 0.0]]))
		# Echa el brazo atrás, y empuja; luego espera el bocadillo en alto y se lo lleva a la boca
		# He draws his arm back, then shoves; later he waits for the sandwich up high and brings it to his mouth
		if t < 21.0:
			o["reach_to"] = Vector2(14.0, 8.0).lerp(Vector2(50.0, -6.0), _key(t, [[20.02, 0.0], [20.18, 1.0]]))
			o["stiff"] = 1.5
		else:
			o["reach_to"] = Vector2(43.0, -24.0).lerp(Vector2(25.0, -17.0), _key(t, [[23.08, 0.0], [23.5, 1.0], [23.95, 1.0], [24.2, 0.55], [24.6, 1.0]]))
		o["torso"] = 0.02 + 0.17 * _key(t, [[19.75, 0.0], [20.0, -0.7], [20.2, 1.0], [20.5, 0.8], [21.0, 0.0]])
		if t > TOSS + 0.55:
			o["item"] = "k_lunch"
			o["item_fix"] = 0.35 * _key(t, [[23.05, 1.0], [23.5, 0.0]])
	_friend(ci, "stolk", dx, Color(tint, a), o)


## Dónde está el niño / Where the kid is
func _kid_x() -> float:
	return _hx() + 63.0 + _table(_dist, 20.0) - _table(_dist, t)


## Cuánto salta por alcanzar el bocadillo / How hard he's jumping for the sandwich
func _hands(at: float) -> float:
	return smoothstep(SNATCH + 0.2, SNATCH + 0.5, at) * (1.0 - smoothstep(23.0, 23.4, at))


## Los días en la ventana: años en unos segundos / The days at the window: years in a few seconds
func _turns() -> float:
	return 0.35 + smoothstep(74.5, 83.6, t) * 9.2


func _day() -> float:
	return clampf(0.5 - cos(_turns() * TAU) * 0.75, 0.0, 1.0)


func _sky(ci: CanvasItem, x: float) -> void:
	var d := _day()
	var top := Color("121832").lerp(Color("7a9cd0"), d)
	var low := Color("2e3260").lerp(Color("e8d0b8"), d)
	var r := Rect2(x - 2, 116 + _y(), 48, 36)
	ci.draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray([top, top, low, low]))
	var a := _turns() * TAU - PI * 0.5
	var p := Vector2(x + 22 - cos(a) * 30.0, 152 + _y() - sin(a) * 26.0)
	if r.has_point(p):
		ci.draw_circle(p, 4.5, Color("fff0b8"))


## Palotes en la pared, uno por tanda de días / Tally marks on the wall, one per batch of days
func _tallies(ci: CanvasItem, x: float) -> void:
	var n := int(smoothstep(74.5, 84.0, t) * 74.0)
	for k in n:
		var g := k / 5
		var p := Vector2(508.0 + (g % 8) * 15.0 - x, 164.0 + (g / 8) * 15.0 + _y())
		if k % 5 == 4:
			ci.draw_line(p + Vector2(-1.5, 8.0), p + Vector2(10.5, 1.5), Color(0.84, 0.87, 0.86, 0.75), 1.0)
		else:
			ci.draw_line(p + Vector2((k % 5) * 3.0, 0.0), p + Vector2((k % 5) * 3.0 - 0.6, 9.0), Color(0.84, 0.87, 0.86, 0.75), 1.0)


func _paint_crowd(ci: CanvasItem, id: String, x: float, i: int) -> void:
	match id:
		"s2":
			# Los demás miran y no hacen nada / The others look on and do nothing
			for g: Array in [[120.0, "kid", 0, 1.0], [176.0, "kid", 2, -1.0], [560.0, "teen", 2, -1.0], [620.0, "kid", 1, -1.0]]:
				_person(ci, g[1], g[2], float(g[0]) - x, {"mv": 0.0, "face": g[3], "y": 294.0, "size": 0.94, "droop": 0.04})
			# El niño: le zarandean entre los dos / The kid: they shove him back and forth
			var h := _hands(t)
			_person(ci, "kid", 1, _kid_x() + _key(t, [[19.5, 0.0], [19.72, 15.0], [20.12, 13.0], [20.36, -9.0], [20.8, 0.0]]),
				{"key": "victim", "mv": 0.0, "face": -1.0 if t < 22.6 or t > 23.6 else 1.0, "y": 299.0 - 7.0 * absf(sin(t * 7.0)) * h, "size": 0.82, "torso": _key(t, [[17.6, 0.02], [18.6, -0.08], [19.5, -0.1], [19.75, -0.3], [20.2, -0.2], [20.4, 0.16], [20.8, 0.0], [23.4, 0.0], [24.2, 0.14]]),
				"nod": _key(t, [[17.4, 0.12], [18.4, -0.12], [19.5, -0.12], [19.66, 0.2], [19.95, -0.1], [20.14, -0.1], [20.3, -0.42], [20.7, -0.1], [20.9, -0.1], [21.2, -0.34], [22.9, -0.3], [23.8, 0.44]]), "reach": 1.0 if t < SNATCH else h, "reach_to": Vector2(22.0, -22.0) if t < SNATCH else Vector2(16.0, -44.0)})
		"k_shops":
			if t > 50.4:                # vienen detrás / they're behind him
				var near := smoothstep(50.4, CAUGHT + 0.4, t)
				for k in 2:
					_person(ci, "suit", k, _hx() - 190.0 + 104.0 * near - k * 34.0, {"phase": t * 1.6 + k * 0.4, "stride": 32.0, "run": 1.0 - smoothstep(52.6, 53.2, t), "mv": 1.0 - smoothstep(52.6, 53.2, t), "lean": 0.16, "y": 299.0})
		"k_gallery":
			_person(ci, "suit", 0, _hx() + 74.0, {"phase": _table(_phase, t) + 0.4, "stride": 20.0, "mv": _go(t), "y": 300.0, "size": 1.05})
			_person(ci, "forty", 1, _hx() - 76.0, {"phase": _table(_phase, t) + 0.1, "stride": 20.0, "mv": _go(t), "y": 300.0, "size": 1.05})


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"s2":
			var f := (t - TOSS) / 0.55      # se lo pasan por encima de su cabeza / they throw it over his head
			if f > 0.0 and f < 1.0:
				var p := _let_go("toss", TOSS, "kidsmile", Vector2(_hx() + 44.0, 160.0)).lerp(_hand("pal_stolk", Vector2(_hx() + 86.0, 160.0)), f)
				_spin(ci, "k_lunch", p.x, p.y - 46.0 * sin(f * PI), f * (TAU + 0.35))
			elif f <= 0.0:
				_let_go("toss", TOSS, "kidsmile", Vector2.ZERO)
		"k_alley":
			# La nube del espray / The spray's cloud
			if t > 31.2 and t < 36.2:
				var h := _hand("tagger", Vector2(_hx() + 44.0, 160.0)) + Vector2(9.0, -7.0)
				var wall := Vector2(SPRAY + 48.0 + 134.0 * smoothstep(31.2, 36.2, t) - x, 138.0 + 22.0 * sin(t * 5.0))
				var c := Color("e8486a") if fposmod(t, 1.9) < 1.1 else Color("48c8d8")
				for k in 16:
					var f := fposmod(t * 2.4 + k * 0.13, 1.0)
					var p := h.lerp(wall, f) + Vector2(sin(k * 2.4), cos(k * 1.7)) * 13.0 * f
					_glow(ci, p.x, p.y, 5.0 + 22.0 * f, 5.0 + 22.0 * f, Color(c, 0.42 * (1.0 - 0.7 * f)))
		"k_shops":
			if t > SMASH - 0.2 and t < SMASH:
				var f := (t - SMASH + 0.2) / 0.2
				var p := _let_go("brick", SMASH - 0.2, "thug", Vector2(_hx() + 40.0, 140.0)).lerp(Vector2(1606.0 - x, 178.0), f)
				_spin(ci, "k_brick", p.x, p.y - 8.0 * sin(f * PI), f * 4.0, Color(0.7, 0.7, 0.95))
			_let_go("brick", SMASH - 0.2, "thug", Vector2.ZERO)
			var f2 := t - SMASH
			if f2 > 0.0 and f2 < 1.4:   # los cristales / the glass
				for k in 46:
					var a := k * 2.399
					var sp := 40.0 + (k * 37) % 90
					_px(ci, 1606.0 - x + cos(a) * sp * f2, 176.0 + sin(a) * sp * f2 * 0.8 + 150.0 * f2 * f2, 1.4 + k % 3, 1.4 + (k + 1) % 2, Color(0.8, 0.94, 1.0, 1.0 - f2 / 1.4))
			if t > SMASH + 0.3:       # la alarma y las sirenas / the alarm and the sirens
				var on := smoothstep(SMASH + 0.3, SMASH + 0.8, t)
				var red := maxf(0.0, sin(t * 9.0))
				var cop := smoothstep(49.6, 51.4, t)
				ci.draw_rect(Rect2(Vector2.ZERO, size), Color(1.0, 0.12, 0.16, 0.13 * red * on))
				ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.16, 0.3, 1.0, 0.2 * maxf(0.0, -sin(t * 9.0)) * cop))
				_glow(ci, _hx() - 150.0, 170.0, 300, 220, Color(1.0, 0.2, 0.24, 0.5 * red * cop))
				_glow(ci, _hx() - 60.0, 186.0, 300, 220, Color(0.24, 0.4, 1.0, 0.5 * maxf(0.0, -sin(t * 9.0)) * cop))
		"k_mug":
			_prop(ci, "k_plate", _hx() + 6.0, 178)
			for f0: float in FLASHES:
				var f := t - f0
				if f > 0.0 and f < 0.9:
					ci.draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, (0.55 if Settings.reduce_flashes else 0.95) * pow(1.0 - f / 0.9, 1.8)))
		"k_cell":
			var n := 0.4 * (1.0 - _day()) * (1.0 - 0.4 * _away())
			ci.draw_rect(Rect2(Vector2(-200, -200), size + Vector2(400, 400)), Color(0.03, 0.05, 0.14, n))
			if _day() > 0.4:          # el sol barre la celda / the sun sweeps the cell
				var dx := cos(_turns() * TAU) * 60.0
				var al := (_day() - 0.4) * 0.3
				var sx := 708.0 - x
				ci.draw_polygon(PackedVector2Array([Vector2(sx - 22, 118 + _y()), Vector2(sx + 22, 118 + _y()), Vector2(sx - 40 + dx, 302 + _y()), Vector2(sx - 150 + dx, 302 + _y())]), PackedColorArray([Color(1, 0.88, 0.66, al), Color(1, 0.88, 0.66, al), Color(1, 0.88, 0.66, 0), Color(1, 0.88, 0.66, 0)]))


## Un foco que le da de lleno / A spotlight straight on him
func _beam(ci: CanvasItem, a: float) -> void:
	if a <= 0.0:
		return
	var from := Vector2(_hx() + 170.0, 60.0 + _y())
	var at := Vector2(_hx() + 4.0, 140.0 + _y())
	ci.draw_polygon(PackedVector2Array([from, at + Vector2(-46, -58), at + Vector2(-46, 74), from + Vector2(6, 12)]), PackedColorArray([Color(1, 1, 0.9, 0.5 * a), Color(1, 1, 0.9, 0.1 * a), Color(1, 1, 0.9, 0.1 * a), Color(1, 1, 0.9, 0.5 * a)]))
	_glow(ci, at.x, at.y - _y(), 230, 230, Color(1, 1, 0.88, 0.3 * a))


func _light(c: Color) -> Color:
	if t > 48.0 and t < 54.4:
		var cop := smoothstep(49.6, 51.4, t)
		c = c.lerp(Color(1.1, 0.6, 0.7) if sin(t * 9.0) > 0.0 else Color(0.6, 0.7, 1.2), 0.45 * cop)
	if t > 71.0:
		c = c.lerp(Color(0.62, 0.68, 0.92), 0.7 * (1.0 - _day()))
	return c


func _act(o: Dictionary, now: float) -> void:
	if now > CORNER - 0.6 and now < 24.4:    # él también: empuja, quita y se burla / him too: he shoves, snatches and taunts
		o["hold"] = "strap" if now < CORNER - 0.2 or now > 24.0 else ""
		o["reach"] = maxf(_key(now, [[19.1, 0.0], [19.35, 1.0], [19.75, 1.0], [20.2, 0.0]]), _key(now, [[20.5, 0.0], [SNATCH, 1.0], [TOSS + 0.25, 1.0], [23.3, 0.0]]))
		o["reach_to"] = Vector2(12.0, 8.0).lerp(Vector2(52.0, -4.0), _key(now, [[19.4, 0.0], [19.56, 1.0]])) if now < 20.3 else Vector2(43.0, -7.0)
		if now >= SNATCH:                    # lo aparta de su alcance, lo menea, coge impulso y lo lanza / he pulls it out of reach, dangles it, winds up and throws
			o["reach_to"] = Vector2(_key(now, [[SNATCH, 43.0], [SNATCH + 0.3, 40.0], [22.1, 42.0], [22.32, 30.0], [TOSS, 54.0], [TOSS + 0.3, 50.0]]),
				_key(now, [[SNATCH, -7.0], [SNATCH + 0.3, -26.0], [21.55, -19.0], [21.85, -28.0], [22.1, -22.0], [22.32, -6.0], [TOSS, -36.0], [TOSS + 0.3, -30.0]]))
		o["stiff"] = 1.5
		if now >= SNATCH and now < TOSS:
			o["item"] = "k_lunch"
			o["item_fix"] = 0.25 * sin(now * 8.0)
		o["torso"] = float(o["lean"]) + 0.17 * _key(now, [[19.1, 0.0], [19.36, -0.6], [19.58, 1.0], [19.85, 0.8], [20.3, 0.0], [22.1, 0.0], [22.32, -0.5], [22.55, 0.7], [23.0, 0.0]])
		o["laugh"] = _key(now, [[22.7, 0.0], [23.1, 1.0], [23.7, 0.7], [24.3, 0.0]])      # se ríe / he laughs
		o["nod"] = _key(now, [[CORNER - 0.6, 0.06], [CORNER + 0.2, 0.12], [21.0, 0.08], [21.5, -0.1], [23.0, -0.1], [24.4, 0.06]])
	elif now > 30.4 and now < 36.9:            # pinta / he paints
		var k := _key(now, [[30.6, 0.0], [31.1, 1.0], [36.2, 1.0], [36.7, 0.0]])
		o["hold"] = ""
		o["reach"] = k
		o["reach_to"] = Vector2(44.0 + 8.0 * smoothstep(31.2, 36.2, now), -14.0 + sin(now * 5.0) * 13.0)
		o["item"] = "k_spray"
		o["item_turn"] = PI + 0.3
		o["droop"] = -0.02 + sin(now * 5.0) * 0.03
		o["shut"] = false
		if now > 36.2:                       # le pillan / caught
			o["droop"] = 0.0
	elif now > 43.6 and now < 46.3:          # le ve irse / he sees him leave
		o["droop"] += _key(now, [[43.6, 0.0], [44.4, 0.12], [45.6, 0.12], [46.4, 0.0]])
	elif now > 46.3 and now < 48.4:          # tira el ladrillo / he throws the brick
		o["hold"] = ""
		var wind := _key(now, [[46.3, 0.0], [46.8, 1.0], [46.95, 1.0], [47.1, -1.0], [47.35, -0.9], [48.2, 0.0]])
		o["torso"] = -0.26 * wind + 0.04
		o["stiff"] = 1.5
		o["nod"] = 0.1 - 0.12 * wind
		o["reach"] = clampf(absf(wind) * 1.4, 0.0, 1.0)
		o["reach_to"] = Vector2(62.0, -14.0).lerp(Vector2(-42.0, -12.0), smoothstep(-0.9, 0.9, wind)) if now < 47.2 else Vector2(60.0, -4.0)
		if now < SMASH - 0.2:
			o["item"] = "k_brick"
	elif now > CAUGHT - 0.3 and now < 56.2:  # manos arriba / hands up
		o["hold"] = ""
		o["surrender"] = smoothstep(CAUGHT, CAUGHT + 0.35, now) * (1.0 - smoothstep(54.5, 55.5, now))
		o["droop"] = -0.06 - 0.12 * smoothstep(CAUGHT, CAUGHT + 0.3, now) * (1.0 - smoothstep(53.0, 54.0, now))
	elif now > 48.4 and now < CAUGHT:
		o["hold"] = ""
	if now > 54.2 and now < 61.5:            # de lado, y del otro / one side, then the other
		o["face"] = -1.0 if now > 57.0 and now < 59.8 else 1.0
		o["droop"] = lerpf(o["droop"], 0.05, smoothstep(54.4, 55.2, now) * (1.0 - smoothstep(60.0, 61.0, now)))
		o["shut"] = (now > float(FLASHES[0]) and now < float(FLASHES[0]) + 0.35) or (now > float(FLASHES[1]) and now < float(FLASHES[1]) + 0.35)
	if now > 72.6:                           # se sienta contra el muro y ya no se levanta / he sits against the wall and never gets up
		var up: float = o["lean"]
		o["sit"] = smoothstep(73.0, 73.8, now)
		o["torso"] = _key(now, [[72.8, up], [73.3, 0.3], [73.9, 0.0], [74.4, -0.03]])
		o["nod"] = _key(now, [[72.8, 0.2], [73.4, 0.12], [74.0, 0.34], [75.0, 0.24], [77.6, 0.2], [78.2, -0.12], [80.2, -0.14], [81.4, 0.26], [84.0, 0.3], [90.0, 0.34]])
		o["at"].y += _key(now, [[73.5, 0.0], [73.8, 3.0], [74.05, -1.0], [74.3, 0.0]])
		o["shut"] = o["shut"] or (now > 74.2 and now < 74.9) or now > 88.0


func _frame(c: Dictionary) -> void:
	# En la celda el muro queda a su espalda / In the cell the wall is at his back
	var gang := smoothstep(16.8, 18.8, t) * (1.0 - smoothstep(23.8, 26.0, t))      # caben los tres / room for all three
	c["zoom"] -= 0.32 * gang
	c["at"].x = lerpf(c["at"].x, size.x * 0.32, gang)
	c["at"].x -= size.x * 0.1 * smoothstep(29.8, 31.6, t) * (1.0 - smoothstep(36.6, 38.6, t))      # cabe la pintada / room for the graffiti
	var k := smoothstep(70.0, 73.6, t)
	c["at"].x = lerpf(c["at"].x, size.x * 0.34, k)
	var jolt := t - SMASH
	if jolt > 0.0 and jolt < 0.4:
		c["at"].x += sin(jolt * 70.0) * 4.0 * (1.0 - jolt / 0.4)


func _noises() -> void:
	_once("bell", 14.5, "bell", -20.0, 0.9)
	_once("push1", 19.55, "punch", -20.0, 1.2)
	_once("push2", 20.16, "punch", -20.0, 1.1)
	_once("snatch", SNATCH, "paper", -14.0, 1.2)
	_once("toss", TOSS, "throw", -20.0, 1.2)
	_once("catch", TOSS + 0.55, "fluff", -16.0, 1.0)
	for k in 5:
		_once("spray%d" % k, 31.2 + k * 1.0, "steam_shot", -27.0, 1.7 + (k % 2) * 0.2)
	_once("torch", 36.3, "ui_click", -14.0, 0.7)
	_once("throw", SMASH - 0.24, "throw", -14.0, 0.9)
	_once("smash", SMASH, "plate_break", -7.0, 0.8)
	_once("siren", 49.4, "siren", -17.0, 1.0)
	_once("shot1", FLASHES[0], "snap", -12.0, 0.8)
	_once("shot2", FLASHES[1], "snap", -12.0, 0.8)
	_once("gate", 71.6, "pan_clang", -13.0, 0.5)
	_once("sit", 73.7, "blanket", -16.0, 0.7)
