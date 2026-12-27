class_name AdStage
extends LifeStage
## Final de Mr. Ad: sin salir de casa. Un niño se para delante de la tele y Mr. Ad se queda con él. De
## joven baja la persiana a los que le llaman desde la calle. El mismo pasillo de su casa, una y otra
## vez, cada vez más oscuro: llegan paquetes, botellas, avisos. Acaba en un sillón ante un muro de
## pantallas que no paran de venderle cosas; cuando la cámara se aleja, se van apagando una a una.
## Mr. Ad's ending: never leaving home. A boy stops in front of the telly and Mr. Ad stays with him. As
## a teenager he pulls the blind down on the ones calling him from the street. The same hallway of his
## home, again and again, darker each time: parcels, bottles, notices arrive. He ends up in an armchair
## before a wall of screens that won't stop selling to him; as the camera pulls away, they go off one by
## one.

const TV := Rect2(632, 104, 110, 92)
const WINDOW := 340.0      # la ventana del pasillo / the hallway's window
const SILL := 176.0        # el alféizar / the window sill
const DOOR := 607.0
const SEAT := 446.0
const SCREENS := [Rect2(640, 40, 100, 66), Rect2(746, 34, 84, 60), Rect2(636, 112, 70, 50), Rect2(560, 60, 72, 54), Rect2(566, 120, 62, 44), Rect2(712, 102, 116, 78), Rect2(640, 168, 66, 56), Rect2(712, 186, 72, 52), Rect2(790, 186, 58, 46)]
const PULL := 34.98        # baja la persiana / he pulls the blind
const OFF := 92.0          # empiezan a apagarse / they start going off


func _plan() -> void:
	music = "music_ending_ad"
	line = "ENDING_AD_LINE"
	length = 104.0
	reveal = 82.0
	reveal_len = 9.5
	reveal_zoom = 1.0
	reveal_at = Vector2(92, 176)
	fading = [1.0, 0.7]
	scenes = [
		["s0", 13.0, 8.0, 300.0, Color(0.92, 0.88, 1.0)],
		["a_living", 27.6, 22.0, 566.0, Color(1.04, 0.98, 0.9)],
		["a_hall1", 41.0, 34.0, WINDOW - 26.0, Color(0.94, 0.96, 1.0)],
		["a_hall2", 55.0, 49.0, DOOR - 30.0, Color(0.82, 0.8, 0.8)],
		["a_hall3", 68.4, 62.0, 420.0, Color(0.56, 0.56, 0.68)],
		["a_den", 999.0, 71.5, SEAT, Color(0.5, 0.52, 0.66)],
	]
	ages = [
		{"id": "kidpj", "at": -9.0, "stride": 11.0, "pace": 33.0, "lean": 0.02, "droop": 0.21},
		{"id": "kidsmile", "at": 14.6, "stride": 11.5, "pace": 34.0, "lean": 0.0, "droop": 0.04},
		{"id": "gamer", "at": 29.0, "stride": 16.0, "pace": 38.0, "lean": 0.06, "droop": 0.2, "hold": "phone"},
		{"id": "shutin", "at": 42.6, "stride": 15.0, "pace": 32.0, "lean": 0.06, "droop": 0.2},
		{"id": "recluse", "at": 56.6, "stride": 11.0, "pace": 22.0, "lean": 0.08, "droop": 0.22},
		{"id": "hollow", "at": 80.0, "stride": 10.0, "pace": 20.0, "lean": 0.08, "droop": 0.24},
	]
	stops = [[-5.0, 8.4], [19.6, 25.6], [33.0, 37.4], [47.6, 52.0], [61.6, 64.6], [71.4, 999.0]]


func _paint_back(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	_layer(ci, id, x, 1.0, id != "a_den") if id != "s0" else null
	match id:
		"a_living":
			_ad(ci, Rect2(TV.position - Vector2(x, 0), TV.size), 0, 1.0)
		"a_den":
			for k in SCREENS.size():
				var r: Rect2 = SCREENS[k]
				_ad(ci, Rect2(r.position - Vector2(x, 0), r.size), k + 1, _on(k))


## Si la pantalla k sigue encendida (1), se está apagando o ya no (0) / Whether screen k is still on (1), going off or already off (0)
func _on(k: int) -> float:
	var order := [1, 6, 3, 0, 7, 4, 2, 5, 8]
	return 1.0 - smoothstep(0.0, 0.25, t - OFF - float(order.find(k)) * 0.95)


## Un anuncio cualquiera: colores que chillan, rebajas, la cara de Mr. Ad / Any old advert: loud colours, sales, Mr. Ad's face
func _ad(ci: CanvasItem, r: Rect2, seed_: int, on: float) -> void:
	r.position.y += _y()
	r.position = Vector2(_r(r.position.x), _r(r.position.y))
	if on <= 0.0:
		return
	if on < 1.0:       # se cierra en una línea, como las de antes / it closes into a line, like the old ones
		ci.draw_rect(Rect2(r.position + Vector2(r.size.x * 0.5 * (1.0 - on), r.size.y * 0.5 - 1.0), Vector2(r.size.x * on, 2)), Color(0.9, 0.96, 1.0))
		return
	var beat := t * 0.8 + seed_ * 1.37
	var n := int(beat) + seed_ * 3
	var f := beat - floorf(beat)
	var bg: Color = [Color("e8486a"), Color("f0b83a"), Color("3aa8d8"), Color("7a4ad0"), Color("3ac08a"), Color("f07a3a")][n % 6]
	ci.draw_rect(r, bg)
	for k in 5:         # rayos que giran / turning rays
		var a := beat * 0.7 + k * TAU / 5.0
		var c := r.get_center()
		ci.draw_colored_polygon(PackedVector2Array([c, (c + Vector2.from_angle(a) * r.size.x).clamp(r.position, r.end), (c + Vector2.from_angle(a + 0.4) * r.size.x).clamp(r.position, r.end)]), bg.lightened(0.24)) if absf(sin(a)) > 0.02 else null
	var asking := t > reveal + 5.0        # al final todas preguntan lo mismo / in the end they all ask the same thing
	var u := r.size.y / 60.0
	if n % 3 == 0 or asking:
		var s := r.size.y / 104.0
		ci.draw_set_transform(r.get_center() + Vector2(-r.size.x * (0.0 if not asking else 0.0), r.size.y * 0.42 - 2.0 * absf(sin(beat * 9.0))), 0.05 * sin(beat * 6.0), Vector2(s, s) / EndingParts.D)
		ci.draw_texture(LifeRig.tex("head_ad"), EndingParts.AT["head_ad"])
		ci.draw_set_transform(Vector2.ZERO)
	elif n % 3 == 1:    # precio tachado y rebaja / a crossed-out price and a discount
		var c := r.get_center()
		ci.draw_circle(c, 21.0 * u * (0.9 + 0.1 * sin(beat * 8.0)), Color("fff4d0"))
		_glyphs(ci, c + Vector2(-15.0 * u, -8.0 * u), "-90%" if n % 2 == 0 else "-50%", 2.0 * u, Color("c8283c"))
	else:
		var c := r.get_center()
		_glyphs(ci, c + Vector2(-20.4 * u, -10.0 * u), "$$$", 2.4 * u, Color("fff0a0") if fposmod(beat * 4.0, 1.0) < 0.6 else Color.WHITE)
	# La barra de abajo: lo que falta para que vuelva a empezar / The bar at the bottom: what's left until it starts again
	ci.draw_rect(Rect2(r.position + Vector2(0, r.size.y - 5.0 * u), Vector2(r.size.x, 5.0 * u)), Color(0.08, 0.07, 0.12))
	ci.draw_rect(Rect2(r.position + Vector2(1, r.size.y - 4.0 * u), Vector2((r.size.x - 2.0) * f, 3.0 * u)), Color("fff4d0"))
	for y in range(0, int(r.size.y), 3):
		ci.draw_rect(Rect2(r.position + Vector2(0, y), Vector2(r.size.x, 0.8)), Color(0, 0, 0, 0.16))


## Letras de píxeles, para carteles / Pixel letters, for signs
func _glyphs(ci: CanvasItem, at: Vector2, txt: String, s: float, c: Color) -> void:
	const G := {"-": ["000", "000", "111", "000", "000"], "9": ["111", "101", "111", "001", "111"], "0": ["111", "101", "101", "101", "111"], "5": ["111", "100", "111", "001", "111"], "%": ["101", "001", "010", "100", "101"], "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"]}
	var from := 0.0
	for k in txt.length():
		var g: Array = G[txt[k]]
		for y in g.size():
			for x in g[y].length():
				if g[y][x] == "1":
					ci.draw_rect(Rect2(at + Vector2(from + x, y) * s, Vector2(s, s)), c)
		from += g[0].length() + 1.0


func _paint_crowd(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"a_living":       # niños jugando ahí fuera / kids playing out there
			_game(ci, 196.0 - x, 292.0 - x, 186.0, 0.32, 160.0 - x, 330.0 - x)
		"a_hall1":        # le llaman desde la calle / they call him from the street
			if t < PULL + 0.4:
				_game(ci, 278.0 - x, 398.0 - x, 200.0, 0.54, 250.0 - x, 430.0 - x)
		"a_hall2":        # el repartidor / the courier
			var k := _key(t, [[47.4, 0.0], [48.2, 1.0], [51.2, 1.0], [52.0, 0.0]])
			var give := _key(t, [[48.5, 0.0], [49.1, 1.0], [49.6, 1.0], [50.3, 0.0]])      # se lo alarga / he holds it out
			if k > 0.0:
				_person(ci, "suit", 1, DOOR + 76.0 - 6.0 * k - x, {"key": "courier", "mv": 0.0, "face": -1.0, "y": 296.0, "size": 0.96, "torso": 0.02 + 0.12 * give, "reach": maxf(0.62, give) * (1.0 - smoothstep(49.7, 50.4, t)), "reach_to": Vector2(40.0, 12.0)})


## Repinta un trozo del decorado por debajo de la ventana / Repaints a piece of the set below the window
func _sill(ci: CanvasItem, tex_name: String, x: float, from: float, wide: float) -> void:
	var tx := LifeRig.tex(tex_name)
	var top: float = EndingParts.AT[tex_name].y / EndingParts.D
	var y := SILL
	ci.draw_texture_rect_region(tx, Rect2(_r(from - x), y + _y(), wide, 70), Rect2(from * Z, (y - top) * Z, wide * Z, 70 * Z))


## Juegan al balón ahí fuera: dos se lo pasan por encima del tercero, que corre de uno a otro y salta
## They're playing ball out there: two throw it over the third, who runs from one to the other and jumps
func _game(ci: CanvasItem, xa: float, xb: float, feet: float, s: float, from: float, to: float) -> void:
	const TURN := 2.2
	var id := "g%d" % int(s * 100.0)
	for k in 2:
		var px := xa if k == 0 else xb
		if px < from + 10.0 or px > to - 10.0:
			continue
		var u := fposmod(t / TURN + 0.5 * k, 1.0)      # 0, lo suelta; 0,8, le llega / 0, he lets go; 0.8, it reaches him
		LifeRig.draw(ci, "kid_a" if k == 0 else "kid_d", Vector2(px, feet + _y()), {"key": id + str(k), "size": s, "face": 1.0 if k == 0 else -1.0, "mv": 0.0, "t": t + k, "stiff": 1.5,
			"crouch": _key(u, [[0.12, 0.0], [0.2, 7.0], [0.3, 0.0], [0.66, 0.0], [0.72, 9.0], [0.78, 0.0], [0.9, 8.0], [1.0, 0.0]]),
			"torso": _key(u, [[0.0, 0.24], [0.16, 0.1], [0.3, 0.0], [0.76, -0.04], [0.9, -0.26], [1.0, 0.24]]), "nod": _key(u, [[0.0, 0.0], [0.3, -0.16], [0.76, -0.22], [0.9, 0.0], [1.0, 0.0]]),
			"reach": 1.0, "reach_to": Vector2(_key(u, [[0.0, 40.0], [0.1, 36.0], [0.35, 16.0], [0.6, 18.0], [0.77, 32.0], [0.82, 22.0], [0.91, -14.0], [1.0, 40.0]]), _key(u, [[0.0, -22.0], [0.1, 6.0], [0.35, 26.0], [0.6, 20.0], [0.77, -24.0], [0.82, -8.0], [0.91, -34.0], [1.0, -22.0]])),
			"reach2": 1.0, "reach2_to": Vector2(_key(u, [[0.0, 10.0], [0.35, 14.0], [0.6, 18.0], [0.77, 30.0], [0.84, 20.0], [1.0, 10.0]]), _key(u, [[0.0, 24.0], [0.35, 28.0], [0.6, 20.0], [0.77, -18.0], [0.84, 2.0], [1.0, 24.0]])),
			"hand": "open", "hand2": "open", "eyes": "_laugh" if u < 0.4 else ""})
	# El balón: vuela en arco, y mientras no, va en la mano / The ball: it flies in an arc, and otherwise it's in a hand
	var w := fposmod(t / TURN, 1.0)
	var a := 0 if w < 0.3 or w > 0.8 else 1
	var f := fposmod(w - (0.0 if a == 0 else 0.5), 1.0) / 0.3
	var ha := _hand(id + "0", Vector2(xa, feet - 60.0 * s))
	var hb := _hand(id + "1", Vector2(xb, feet - 60.0 * s))
	var p := (ha if a == 0 else hb)
	if f <= 1.0:
		p = (ha if a == 0 else hb).lerp(hb if a == 0 else ha, f) - Vector2(0, 4.0 * 46.0 * s * f * (1.0 - f))
	# El del medio llega siempre tarde / The one in the middle always gets there late
	var mid := (xa + xb) * 0.5 + (xb - xa) * 0.2 * _key(fposmod(t / TURN + 0.06, 1.0), [[0.0, -1.0], [0.4, 1.0], [0.5, 1.0], [0.9, -1.0], [1.0, -1.0]])
	var dir := 1.0 if fposmod(t / TURN + 0.06, 1.0) < 0.46 else -1.0
	if mid > from + 10.0 and mid < to - 10.0:
		var hop := maxf(0.0, sin(fposmod(t / TURN * 2.0 + 0.12, 1.0) * TAU - 0.6)) 
		LifeRig.draw(ci, "kid_c", Vector2(mid, feet - 15.0 * s * hop + _y()), {"key": id + "m", "size": s * 0.94, "face": dir, "mv": 1.0 - hop, "run": 0.7, "stride": 26.0, "phase": mid * 0.013 / s * dir, "t": t, "torso": 0.14 - 0.2 * hop, "nod": -0.2 - 0.2 * hop,
			"reach": hop, "reach_to": Vector2(14.0, -46.0), "reach2": hop, "reach2_to": Vector2(20.0, -42.0), "hand": "open", "hand2": "open"})
	if p.x > from + 6.0 and p.x < to - 6.0:
		_spin(ci, "v_ball", p.x, p.y, t * 5.0, Color.WHITE, s * 0.95)


func _paint_pal(ci: CanvasItem, id: String, x: float, i: int) -> void:
	if id == "a_hall1" and t < PULL + 0.4:     # los niños están al otro lado: el alféizar les tapa las piernas / the kids are on the far side: the sill hides their legs
		_sill(ci, "a_hall1", x, 236.0, 208.0)
	if id == "a_hall1" and t > PULL - 0.1:     # la persiana, cayendo / the blind, coming down
		var f := clampf((t - PULL) / 0.5, 0.0, 1.0)
		var h := (f * f if f < 1.0 else 1.0 + 0.03 * sin(minf(t - PULL - 0.5, 0.4) / 0.4 * PI)) * 116.0
		var tx := LifeRig.tex("a_blind")
		var full := tx.get_height()
		ci.draw_texture_rect_region(tx, Rect2(_r(WINDOW - 92.0 - x), 58.0 + _y(), tx.get_width() / Z, (h + 4.0)), Rect2(0, full * 0.0 + (116.0 - h) * Z, tx.get_width(), (h + 4.0) * Z))
	if id == "a_hall2" and t > 47.6 and t < 49.4:      # el paquete, en manos del repartidor / the parcel, in the courier's hands
		var p := _hand("courier", Vector2(-200.0, 0.0))
		_spin(ci, "a_parcel", p.x, p.y, 0.0)
	match id:
		"a_living":       # sale de la tele y se queda / he steps out of the telly and stays
			var a := smoothstep(20.8, 22.4, t)
			var b: Array = EndingParts.BONES["ad"]
			_friend(ci, "ad", 78.0, Color(1.04, 0.98, 0.9, a), {"bones": [b[0] * 0.72, b[1] * 0.72, b[2] * 0.72, b[3] * 0.6, b[4] * 0.6], "hscale": 0.92, "face": -1.0 if t < 25.8 else 1.0,
				"y": GY - 2.0 * absf(sin(t * 5.0)), "flail": 0.35 + 0.3 * sin(t * 5.0) if t < 25.0 else 0.0})
			if a > 0.0 and a < 1.0:
				_static(ci, _hx() + 78.0, 1.0 - a)
		"a_hall1":
			_friend(ci, "ad", _arrive(i, -86.0), Color(0.94, 0.96, 1.0), {"hscale": 1.0, "y": GY - 1.5 * absf(sin(t * 5.0))})
		"a_hall3":
			for k in 5:   # avisos que caen junto a la puerta, sin cruzársele por la cara / notices dropping by the door, clear of his face
				var f := (t - 60.0 - k * 0.9) / 1.6
				if f > 0.0 and f < 1.0:
					ci.draw_set_transform(Vector2(_hx() + 112.0 - 30.0 * f + sin(f * 9.0 + k) * 9.0, 150.0 + 110.0 * f + _y()), sin(f * 8.0 + k), Vector2(1.0, 0.5 + 0.5 * absf(cos(f * 10.0))))
					ci.draw_rect(Rect2(-9, -12, 18, 24), Color("15121c"))
					ci.draw_rect(Rect2(-8, -11, 16, 22), Color("cfc8ba"))
					ci.draw_rect(Rect2(-6, -8, 12, 4), Color("b83a3a"))
					ci.draw_set_transform(Vector2.ZERO)
		"a_hall2":        # ya solo parpadea / by now he only flickers
			var on := 0.55 + 0.3 * sin(t * 23.0) * sin(t * 7.0)
			if t < 47.0 or t > 52.4:
				_friend(ci, "ad", -86.0 + (3.0 if fposmod(t * 7.0, 1.0) < 0.1 else 0.0), Color(0.6, 0.9, 1.1, on * 0.8), {})


func _static(ci: CanvasItem, px: float, a: float) -> void:
	for k in 70:
		_px(ci, px + (fposmod(sin(k * 127.1 + floorf(t * 20.0) * 3.1) * 437.58, 1.0) - 0.5) * 74.0, 110.0 + fposmod(sin(k * 311.7 + floorf(t * 20.0) * 1.7) * 437.58, 1.0) * 130.0, 5.0 + k % 6, 1.4, Color(0.8, 0.95, 1.0, a * 0.8))


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"a_living":
			var on := 0.5 + 0.5 * smoothstep(18.0, 20.0, t)
			_glow(ci, 600.0 - x, 150, 300, 240, Color(_screen_tint(0), (0.2 + 0.05 * sin(t * 13.0)) * on))
		"a_hall1":
			var shut := smoothstep(PULL, PULL + 0.5, t)
			ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.06, 0.06, 0.14, 0.3 * shut))
			_glow(ci, _hx() + 26.0, 146, 90, 90, Color(0.5, 0.8, 1.0, 0.2 + 0.2 * shut))      # el móvil en la cara / the phone on his face
		"a_hall2":
			for k in 7:   # motas en las rendijas / motes in the slits
				ci.draw_colored_polygon(PackedVector2Array([Vector2(252.0 - x, 64 + k * 15 + _y()), Vector2(428.0 - x, 64 + k * 15 + _y()), Vector2(500.0 - x, 120 + k * 20 + _y()), Vector2(310.0 - x, 120 + k * 20 + _y())]), Color(1.0, 0.86, 0.6, 0.035))
			var k := _key(t, [[47.4, 0.0], [48.2, 1.0], [51.2, 1.0], [52.0, 0.0]])
			_glow(ci, DOOR + 50.0 - x, 170, 150, 260, Color(1.0, 0.92, 0.74, 0.55 * k))
			_flies(ci, 3)
		"a_hall3":
			_flies(ci, 7)
		"a_den":
			_prop(ci, "a_arm", SEAT - 2.0 - x, GY, Color(0.62, 0.62, 0.74))
			var lit := 0.0
			for k in SCREENS.size():
				lit += _on(k) / SCREENS.size()
			_glow(ci, 690.0 - x, 140, 620, 420, Color(_screen_tint(2), (0.34 + 0.05 * sin(t * 9.0)) * lit))
			_glow(ci, 700.0 - x, 300, 640, 120, Color(_screen_tint(4), 0.24 * lit))
			ci.draw_rect(Rect2(Vector2(-300, -300), size + Vector2(600, 600)), Color(0.0, 0.0, 0.02, 0.62 * (1.0 - lit)))


func _flies(ci: CanvasItem, n: int) -> void:
	for k in n:
		_px(ci, _hx() + 40.0 + sin(t * (2.1 + k * 0.3) + k * 2.0) * 60.0, 110.0 + sin(t * (3.3 + k * 0.2) + k) * 34.0, 1.6, 1.2, Color(0.05, 0.05, 0.08, 0.9))


func _screen_tint(seed_: int) -> Color:
	return [Color("ff8aa0"), Color("ffd880"), Color("80d0ff"), Color("b090ff"), Color("80f0b8"), Color("ffb080")][(int(t * 0.8 + seed_ * 1.37) + seed_ * 3) % 6]


func _light(c: Color) -> Color:
	if t > 19.0 and t < 28.0:
		c = c.lerp(_screen_tint(0), 0.24 * smoothstep(19.0, 20.0, t) * (1.0 - smoothstep(26.0, 28.0, t)))
	if t > 69.0:
		var lit := 0.0
		for k in SCREENS.size():
			lit += _on(k) / SCREENS.size()
		c = c.lerp(_screen_tint(2), 0.42 * lit * smoothstep(69.0, 71.0, t)).lerp(Color(0.2, 0.2, 0.3), 0.8 * (1.0 - lit))
	return c


func _act(o: Dictionary, now: float) -> void:
	if now > 19.4 and now < 26.0:            # embobado con la tele / glued to the telly
		o["droop"] = _key(now, [[19.4, 0.04], [20.2, -0.06], [25.2, -0.06], [26.0, 0.04]])
		o["shut"] = false
	elif now > 32.8 and now < 37.6:          # mira a los de la calle y baja la persiana / he looks at them and pulls the blind
		o["droop"] = _key(now, [[32.8, 0.2], [33.6, -0.04], [35.4, -0.02], [36.4, 0.22]])
		o["reach"] = _key(now, [[34.1, 0.0], [34.65, 1.0], [35.4, 1.0], [36.1, 0.0]])
		o["reach_to"] = Vector2(54.0, _key(now, [[34.7, -26.0], [34.92, -30.0], [35.35, 14.0]]))
		o["torso"] = float(o["lean"]) + _key(now, [[34.2, 0.0], [34.9, -0.05], [35.3, 0.13], [36.0, 0.0]])
		o["stiff"] = 1.3
		o["hold"] = "" if now > 34.2 and now < 36.2 else o["hold"]
	elif now > 47.4 and now < 55.8:          # recoge el paquete / he takes the parcel
		var k := _key(now, [[48.6, 0.0], [49.3, 1.0], [55.0, 1.0], [55.8, 0.4]])
		o["reach"] = k
		o["reach_to"] = Vector2(_key(now, [[49.45, 50.0], [50.4, 30.0]]), _key(now, [[49.45, 12.0], [49.9, 6.0], [50.5, 17.0]]))
		o["torso"] = float(o["lean"]) + _key(now, [[48.6, 0.0], [49.3, 0.1], [50.2, -0.04], [50.8, 0.0]])
		if now > 49.4:
			o["item"] = "a_parcel"
			o["item_fix"] = _key(now, [[49.4, 0.0], [49.75, -0.16], [50.5, 0.05]])
	elif now > 61.4 and now < 65.0:          # se apoya, le falta el aire / he leans, short of breath
		o["torso"] = float(o["lean"]) + _key(now, [[61.4, 0.0], [62.2, 0.16], [64.0, 0.12], [65.0, 0.0]]) + sin(now * 4.4) * 0.014
		o["nod"] = float(o["lean"]) * 0.5 + float(o["droop"]) + _key(now, [[61.4, 0.0], [62.2, 0.2], [64.0, 0.16], [65.0, 0.0]])
		o["shut"] = now > 62.0 and now < 63.6
	if now > 71.2:                           # se deja caer en el sillón y ya no se levanta / he drops into the armchair and never gets up
		var up: float = o["lean"]
		o["sit"] = smoothstep(71.6, 72.3, now)
		o["seat"] = 62.0
		o["torso"] = _key(now, [[71.3, up], [71.9, 0.24], [72.5, -0.16], [73.0, -0.12]]) + sin(now * 1.3) * 0.01
		o["nod"] = _key(now, [[71.3, 0.24], [71.9, 0.06], [72.6, 0.06], [73.4, -0.06], [79.0, -0.02], [82.0, 0.04], [OFF + 8.0, 0.06], [OFF + 9.2, 0.3]])
		o["at"].y += _key(now, [[72.0, 0.0], [72.35, 4.0], [72.6, -1.0], [72.9, 0.0]])
		for d: float in [74.4, 78.2]:        # un trago, y otro / one drink, and another
			if now > d and now < d + 3.0:
				o["reach"] = _key(now, [[d, 0.0], [d + 0.8, 1.0], [d + 1.7, 1.0], [d + 2.6, 0.0]])
				o["reach_to"] = Vector2(27.0, -11.0)
				o["item"] = "a_bottle"
				o["item_turn"] = PI - 0.5
				o["nod"] -= 0.14 * float(o["reach"])
		o["shut"] = fposmod(now, 6.0) < 0.2


func _frame(c: Dictionary) -> void:
	var k := smoothstep(69.0, 72.6, t)
	c["at"].x = lerpf(c["at"].x, size.x * 0.32, k)
	var k2 := smoothstep(18.8, 20.6, t) * (1.0 - smoothstep(25.4, 27.2, t))      # deja sitio a la tele / it makes room for the telly
	c["at"].x = lerpf(c["at"].x, size.x * 0.27, k2)
	c["zoom"] -= 0.35 * k2


func _noises() -> void:
	_once("tv", 19.8, "glitch", -20.0, 0.8)
	_once("out", 21.0, "zap", -20.0, 0.7)
	_once("blind", PULL, "shuffle", -12.0, 0.7)
	_once("ring", 46.6, "bell", -18.0, 1.3)
	_once("take", 49.4, "paper", -14.0, 0.7)
	for k in 4:
		_once("note%d" % k, 60.4 + k * 0.9, "paper", -22.0, 1.0)
	_once("sit", 72.2, "blanket", -12.0, 0.6)
	_once("sip1", 75.4, "monster_gulp", -26.0, 1.4)
	_once("sip2", 79.2, "monster_gulp", -26.0, 1.3)
	for k in 9:
		_once("off%d" % k, OFF + k * 0.95, "zap_down", -22.0, 1.0 - k * 0.03)
