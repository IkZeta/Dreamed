class_name StolkStage
extends LifeStage
## Final de Stolk: mala vida. De niño se junta con el matón del colegio y entre los dos
## le tiran los libros a otro al pasar; de joven
## pintan paredes de noche; luego Stolk lo deja, y Kroker sigue: rompe un escaparate, corre, le
## alcanzan. La ficha, la galería, la celda, los años. Cuando la cámara se aleja se ve la celda de al
## lado: Stolk está sentado contra el mismo muro, espalda con espalda, y ninguno de los dos lo sabe.
## Stolk's ending: a bad life. As a boy he takes up with the school bully and the two of them
## knock another kid's books down as they pass; as
## a teenager they paint walls at night; then Stolk quits, and Kroker carries on: he smashes a window,
## runs, gets caught. The mugshot, the gallery, the cell, the years. When the camera pulls away we see
## the cell next door: Stolk is sitting against the same wall, back to back, and neither of them knows.

const SLAP := 19.4         # Stolk le tira los libros de un manotazo / Stolk slaps the books out of his hands
const BUMP := 21.9         # y Kroker le da con el hombro al pasar / and Kroker shoulders him on the way past
## La firma, trazo a trazo: color y puntos / The tag, stroke by stroke: colour and points
const TAG := [
	[0, [[58, 108], [57, 128], [58, 148]]], [0, [[78, 107], [68, 118], [59, 128], [69, 138], [80, 150]]],
	[1, [[85, 129], [96, 128]]], [1, [[90, 123], [91, 135]]],
	[2, [[118, 111], [110, 106], [102, 111], [103, 121], [113, 128], [118, 137], [111, 147], [99, 144]]],
	[1, [[54, 160], [74, 156], [96, 157], [122, 161]]],
]
const PAINTS := ["#e8486a", "#f0d048", "#48c8d8"]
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
	stops = [[-5.0, 8.4], [30.4, 36.8], [46.4, 48.2, 0.5], [CAUGHT, 60.8, 0.35], [72.6, 999.0]]
	rushes = [[36.8, 40.6, 2.3], [48.3, CAUGHT + 0.2, 2.7]]


func _paint_back(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"s2":
			_layer(ci, "s2_mid", x)
		"k_alley":
			_layer(ci, "k_alley", x)
			_tag(ci, x)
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
				"eyes": "_blink" if fposmod(t, 5.1) < 0.2 else ""})
			# Hasta el final solo hay muro / Until the end there's only wall
			var solid := 1.0 - smoothstep(reveal + 1.6, reveal + 6.0, t)
			if solid > 0.0:
				ci.draw_texture_rect(LifeRig.tex("k_mass"), Rect2(_r(84.0 - x), -80.0 + _y(), 400, 460), false, Color(1, 1, 1, solid))
				_px(ci, 484.0 - x, -80, 3, 460, Color(0.06, 0.06, 0.08, solid))


func _paint_pal(ci: CanvasItem, id: String, _x: float, _i: int) -> void:
	match id:
		"s2":
			_pal(ci, 86.0, Color(1.0, 1.0, 0.96), 0.74, 1.0)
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


## Por dónde va el espray en el momento "at": trazo, punto y si está pintando
## Where the spray is at moment "at": stroke, point and whether it's painting
func _tip(at: float) -> Array:
	const FROM := 31.6
	const EACH := 0.66
	var k := clampf((at - FROM) / EACH, 0.0, TAG.size() - 0.001)
	var i := int(k)
	var f := clampf((k - i) / 0.74, 0.0, 1.0)
	f = f * f * (3.0 - 2.0 * f)
	var p := _along(TAG[i][1], f)
	if k - i > 0.74 and i + 1 < TAG.size():      # levanta la mano hasta el trazo siguiente / he lifts his hand to the next stroke
		p = p.lerp(_along(TAG[i + 1][1], 0.0), smoothstep(0.74, 1.0, k - i))
	return [i, f, p, at > FROM and at < FROM + EACH * TAG.size() and k - i < 0.74]


func _along(pts: Array, f: float) -> Vector2:
	var k := f * (pts.size() - 1)
	var i := mini(int(k), pts.size() - 2)
	return Vector2(pts[i][0], pts[i][1]).lerp(Vector2(pts[i + 1][0], pts[i + 1][1]), k - i)


## La firma en la pared: contorno, color, brillo y chorretones / The tag on the wall: outline, colour, shine and drips
func _tag(ci: CanvasItem, x: float) -> void:
	if t < 31.6:
		return
	var now := _tip(t)
	var lines := []
	for i in int(now[0]) + 1:
		var f: float = now[1] if i == int(now[0]) else 1.0
		var pts := PackedVector2Array()
		for q in int(24.0 * f) + 1:
			pts.append(_along(TAG[i][1], minf(q / 24.0, f)) + Vector2(SPRAY - x, _y()))
		lines.append([pts, Color(String(PAINTS[TAG[i][0]])), f])
	for l: Array in lines:
		_stroke(ci, l[0], 6.0, Color("1a1424"))
	for i in lines.size():
		var l: Array = lines[i]
		_stroke(ci, l[0], 4.2, (l[1] as Color).darkened(0.12))
		_stroke(ci, l[0], 3.2, l[1], Vector2(-0.4, -0.6))
		if float(l[2]) > 0.95:             # chorretones / drips
			var from := 31.6 + 0.66 * (i + 0.8)
			for q in 2:
				var at: Vector2 = l[0][mini(6 + q * 13, l[0].size() - 1)]
				var h := (7.0 + (i * 5 + q * 7) % 9) * smoothstep(from, from + 2.4, t)
				ci.draw_line(at, at + Vector2(0, h + 3.0), l[1], 1.7)
				ci.draw_circle(at + Vector2(0, h + 3.0), 1.3, l[1])


func _stroke(ci: CanvasItem, pts: PackedVector2Array, r: float, c: Color, off := Vector2.ZERO) -> void:
	for p in pts:
		ci.draw_circle(p + off, r, c)
	for i in pts.size() - 1:
		ci.draw_line(pts[i] + off, pts[i + 1] + off, c, r * 2.0)


## El amigo, a su lado / The friend, by his side
func _pal(ci: CanvasItem, dx: float, tint: Color, grown: float, a: float) -> void:
	var b: Array = EndingParts.BONES["stolk"]
	var o := {"bones": [b[0] * grown, b[1] * grown, b[2] * grown, b[3] * grown * grown, b[4] * grown * grown], "hscale": lerpf(1.12, 1.0, (grown - 0.7) / 0.3), "run": _rush(t), "stride": _mix(t, "stride") * lerpf(1.0, 1.5, _rush(t))}
	if t > 30.4 and t < 36.6:         # vigila mientras él pinta / he keeps watch while the other paints
		o["face"] = -1.0 if fposmod(t, 3.4) < 1.9 else 1.0
		o["droop"] = -0.04
	if t > 18.0 and t < 25.6:         # manotazo a los libros, de abajo arriba, y se parte de risa / he slaps the books from below, and cracks up
		o["reach"] = _key(t, [[18.75, 0.0], [19.1, 1.0], [19.75, 1.0], [20.2, 0.0]])
		o["reach_to"] = Vector2(_key(t, [[18.8, 6.0], [19.15, -14.0], [SLAP, 46.0], [19.6, 40.0]]), _key(t, [[18.8, 30.0], [19.15, 34.0], [SLAP, 2.0], [19.62, -38.0]]))
		o["hand"] = "open"
		o["stiff"] = 1.5
		o["torso"] = 0.02 + _key(t, [[18.7, 0.0], [19.12, -0.14], [SLAP, 0.16], [19.75, 0.08], [20.3, -0.08], [22.4, -0.05], [23.2, 0.0]])
		o["laugh"] = _key(t, [[19.7, 0.0], [20.2, 1.0], [21.4, 0.9], [22.0, 0.7], [23.6, 0.0]])
		if t > 19.65 and t < 23.3:
			o["eyes"] = "_laugh"
	if t > 35.4 and t < 36.6:
		o["eyes"] = "_laugh"
	_friend(ci, "stolk", dx, Color(tint, a), o)


## Dónde está el otro niño: viene de cara, y del susto se queda clavado
## Where the other kid is: he's coming the other way, and the fright pins him to the spot
func _kid_x() -> float:
	return _hx() + 134.0 + _table(_dist, SLAP) - _table(_dist, t) + 30.0 * maxf(0.0, SLAP - t) + _key(t, [[SLAP, 0.0], [SLAP + 0.35, 11.0], [BUMP, 9.0], [BUMP + 0.3, 24.0], [BUMP + 0.7, 20.0]])


## Los libros por el aire y las hojas, que tardan más en caer / The books in the air, and the sheets, which take longer to fall
func _books(ci: CanvasItem) -> void:
	var from := _let_go("books", SLAP, "victim", Vector2(_kid_x() - 20.0, 190.0)) + Vector2(_table(_dist, SLAP) - _table(_dist, maxf(t, SLAP)), 0)
	var f := t - SLAP
	if f < 0.0:
		return
	for k in 3:
		_spin(ci, "k_book%d" % k, from.x + (10.0 + k * 17.0) * f, from.y - k * 4.0 - (176.0 - k * 26.0) * f + 230.0 * f * f, (3.0 + k * 1.7) * f * (1.0 if k != 1 else -1.0))
	for k in 6:
		var up := 1.0 - exp(-f * 3.0)
		_spin(ci, "k_sheet", from.x + (k * 17.0 - 34.0) * up + 9.0 * sin(f * 2.6 + k * 1.9), from.y - (74.0 + (k * 31) % 40) * up + (24.0 + (k * 7) % 11) * f + 3.0 * sin(f * 5.0 + k), 0.5 * sin(f * 2.6 + k * 1.9) + k, Color.WHITE, 0.95)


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
			for g: Array in [[120.0, "kid", 0, 1.0], [176.0, "kid", 3, -1.0], [430.0, "kid", 1, -1.0], [560.0, "teen", 2, -1.0], [620.0, "kid", 1, -1.0]]:
				_person(ci, g[1], g[2], float(g[0]) - x, {"mv": 0.0, "face": g[3], "y": 294.0, "size": 0.94, "droop": 0.04, "eyes": "_sad" if t > SLAP + 0.3 else ""})
			# El que viene con los libros abrazados / The one coming along hugging his books
			var walk := 1.0 - smoothstep(SLAP - 0.1, SLAP + 0.1, t)
			var v := {"key": "victim", "mv": walk, "phase": t * 0.9, "stride": 15.0, "face": -1.0, "y": 299.0, "size": 0.9, "eyes": "" if t < SLAP - 0.2 else "_sad",
				"crouch": _key(t, [[BUMP + 0.5, 0.0], [BUMP + 1.1, 24.0]]), "torso": _key(t, [[SLAP, 0.06], [SLAP + 0.16, -0.26], [SLAP + 0.7, -0.08], [BUMP, -0.04], [BUMP + 0.16, -0.34], [BUMP + 0.6, 0.1], [BUMP + 1.1, 0.5]]),
				"nod": _key(t, [[SLAP - 0.4, 0.1], [SLAP + 0.14, -0.3], [SLAP + 0.8, 0.06], [BUMP, 0.1], [BUMP + 0.16, -0.36], [BUMP + 1.0, 0.56]]), "reach": 1.0, "reach2": 1.0, "stiff": 1.4}
			# Los abraza; se le van las manos arriba; luego se queda encogido / He hugs them; his hands fly up; then he stays huddled
			v["reach_to"] = Vector2(_key(t, [[SLAP, 15.0], [SLAP + 0.15, 30.0], [SLAP + 0.9, 13.0]]), _key(t, [[SLAP, 6.0], [SLAP + 0.15, -30.0], [SLAP + 0.9, -4.0], [BUMP + 0.6, 0.0], [BUMP + 1.1, 34.0]]))
			v["reach2_to"] = Vector2(_key(t, [[SLAP, 14.0], [SLAP + 0.18, 34.0], [SLAP + 0.9, 15.0]]), _key(t, [[SLAP, 14.0], [SLAP + 0.18, -20.0], [SLAP + 0.9, 2.0], [BUMP + 0.6, 6.0], [BUMP + 1.2, 38.0]]))
			if t < SLAP:
				v["item"] = "k_books"
				v["item_fix"] = 0.08
			v["droop"] = 0.0
			_person(ci, "kid", 2, _kid_x(), v)
		"k_shops":
			if t > 50.4:                # vienen detrás / they're behind him
				var near := smoothstep(50.4, CAUGHT + 0.4, t)
				for k in 2:
					_person(ci, "suit", k, _hx() - 190.0 + 104.0 * near - k * 44.0, {"as": "cop_a" if k == 0 else "cop_b", "phase": t * 1.6 + k * 0.4, "stride": 32.0, "run": 1.0 - smoothstep(52.6, 53.2, t), "mv": 1.0 - smoothstep(52.6, 53.2, t), "lean": 0.16, "y": 299.0})
		"k_gallery":
			_person(ci, "suit", 0, _hx() + 82.0, {"as": "cop_b", "phase": _table(_phase, t) + 0.4, "stride": 20.0, "mv": _go(t), "y": 300.0, "size": 1.05})
			_person(ci, "forty", 1, _hx() - 82.0, {"as": "cop_a", "phase": _table(_phase, t) + 0.1, "stride": 20.0, "mv": _go(t), "y": 300.0, "size": 1.05})


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"s2":
			_books(ci)
		"k_alley":
			# La nube del espray / The spray's cloud
			if t > 31.4 and t < 35.8:
				var tip := _tip(t)
				if tip[3]:
					var to: Vector2 = (tip[2] as Vector2) + Vector2(SPRAY - x, 0)
					var h := _hand("tagger", to) + Vector2(4.0, -17.0)
					var c := Color(String(PAINTS[TAG[tip[0]][0]]))
					for k in 18:
						var f := fposmod(t * 3.2 + k * 0.13, 1.0)
						var p := h.lerp(to, f) + Vector2(sin(k * 2.4), cos(k * 1.7)) * 7.0 * f
						_glow(ci, p.x, p.y, 4.0 + 13.0 * f, 4.0 + 13.0 * f, Color(c, 0.5 * (1.0 - 0.6 * f)))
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
	if now > SLAP - 0.4 and now < 25.0:      # se ríe, y al pasar le da con el hombro / he laughs, and shoulders him on the way past
		o["laugh"] = _key(now, [[SLAP + 0.3, 0.0], [SLAP + 0.8, 1.0], [21.3, 0.8], [21.7, 0.0], [22.3, 0.0], [22.6, 0.7], [23.4, 0.0]])
		if (now > SLAP + 0.35 and now < 21.6) or (now > 22.2 and now < 23.2):
			o["mouth"] = "laugh"
		o["torso"] = float(o["lean"]) + _key(now, [[21.4, 0.0], [21.72, -0.1], [BUMP, 0.2], [22.15, 0.12], [22.6, 0.0]])
		o["at"].x += _key(now, [[21.5, 0.0], [21.75, -4.0], [BUMP, 9.0], [22.6, 0.0]])
		o["hold"] = "strap" if now < 21.4 or now > 22.7 else ""
		o["stiff"] = 1.4
		# Un momento después se le borra la sonrisa / A moment later the smile fades
		o["nod"] = float(o["lean"]) * 0.5 + _key(now, [[SLAP, 0.06], [SLAP + 0.6, -0.12], [21.3, -0.06], [21.8, 0.12], [22.4, -0.06], [23.2, 0.04], [24.0, 0.2], [25.0, 0.1]])
	elif now > 30.4 and now < 37.0:            # agita el bote, pinta trazo a trazo y da un paso atrás / he shakes the can, paints stroke by stroke and steps back
		var tip := _tip(now)
		var p: Vector2 = tip[2]
		var k := _key(now, [[30.5, 0.0], [30.8, 1.0], [35.9, 1.0], [36.5, 0.0]])
		o["hold"] = ""
		o["item"] = "k_spray"
		o["item_fix"] = 0.16 + 0.05 * sin(now * 5.0)
		o["reach"] = k
		o["stiff"] = 1.5
		var step := _key(now, [[31.2, 0.0], [32.6, 2.0], [34.0, 14.0], [35.0, 26.0], [35.5, 30.0], [36.1, -10.0], [36.6, 0.0]])
		o["at"].x += step
		if now < 31.4:
			o["reach_to"] = Vector2(28.0, -6.0 + 9.0 * sin(now * 34.0) * smoothstep(30.7, 30.9, now) * (1.0 - smoothstep(31.1, 31.3, now)))
		elif now < 35.7:
			o["reach_at"] = _at(_hx() + p.x - 13.0, p.y + 17.0)
		else:
			o["reach_to"] = Vector2(26.0, 16.0)
		o["torso"] = float(o["lean"]) + _key(now, [[31.3, 0.0], [31.8, 0.08], [34.6, 0.12], [35.5, 0.1], [36.0, -0.1], [36.6, 0.0]]) + (p.y - 130.0) * 0.0012
		o["nod"] = 0.04 + (p.y - 130.0) * 0.004 * float(now < 35.6) + _key(now, [[35.5, 0.0], [36.0, -0.14], [36.4, 0.06], [36.8, 0.0]])
		o["shut"] = false
		if now > 35.7 and now < 36.5:
			o["mouth"] = "laugh"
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
	var gang := smoothstep(16.8, 18.6, t) * (1.0 - smoothstep(23.0, 25.0, t))      # caben los tres / room for all three
	c["zoom"] -= 0.26 * gang
	c["at"].x = lerpf(c["at"].x, size.x * 0.36, gang)
	var k := smoothstep(70.0, 73.6, t)
	c["at"].x = lerpf(c["at"].x, size.x * 0.34, k)
	var jolt := t - SMASH
	if jolt > 0.0 and jolt < 0.4:
		c["at"].x += sin(jolt * 70.0) * 4.0 * (1.0 - jolt / 0.4)


func _noises() -> void:
	_once("bell", 14.5, "bell", -20.0, 0.9)
	_once("slap", SLAP, "punch", -18.0, 1.4)
	_once("fly", SLAP + 0.05, "paper", -13.0, 1.0)
	for k in 3:
		_once("book%d" % k, SLAP + 0.95 + k * 0.13, "land", -17.0, 0.7 + k * 0.1)
	_once("bump", BUMP, "punch", -21.0, 0.9)
	for k in 4:
		_once("shake%d" % k, 30.75 + k * 0.14, "ui_click", -24.0, 1.5)
	for k in TAG.size():
		_once("spray%d" % k, 31.6 + k * 0.66, "steam_shot", -27.0, 1.7 + (k % 2) * 0.2)
	_once("torch", 36.3, "ui_click", -14.0, 0.7)
	_once("throw", SMASH - 0.24, "throw", -14.0, 0.9)
	_once("smash", SMASH, "plate_break", -7.0, 0.8)
	_once("siren", 49.4, "siren", -17.0, 1.0)
	_once("shot1", FLASHES[0], "snap", -12.0, 0.8)
	_once("shot2", FLASHES[1], "snap", -12.0, 0.8)
	_once("gate", 71.6, "pan_clang", -13.0, 0.5)
	_once("sit", 73.7, "blanket", -16.0, 0.7)
