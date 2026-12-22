class_name HubDecor
extends RefCounted
## Decorado extra de las islas de los personajes del plano astral: lo que hace que cada rincón se
## sienta vivido (la consulta de Doc con su cola de espera y el monitor que pita, el gimnasio de
## Stolk con sus mancuernas y la pizarra de repeticiones, la azotea de SuperK con capas tendidas y
## palomas, el escaparate de Mr. Ad con el muñeco hinchable, la guarida de Silly con su robot
## aspirador, el escenario de Lil Key con la pista de luces y el rincón de Charo con su canario).
## Va aparte de hub_world.gd para que no crezca sin fin. Cada cosa se coloca solo si cabe: dentro de
## la isla, lejos de la entrada de los puentes y sin pisar otro mueble.
## Extra set dressing for the characters' islands in the astral plane: what makes each corner feel
## lived in (Doc's surgery with its waiting queue and beeping monitor, Stolk's gym with dumbbells and a
## rep board, SuperK's rooftop with capes on the line and pigeons, Mr. Ad's shop window with the
## inflatable tube man, Silly's den with her robot vacuum, Lil Key's stage with the light-up dance
## floor and Charo's corner with her canary). Kept apart from hub_world.gd so it doesn't grow forever.
## Each thing is only placed if it fits: inside the island, away from the bridge entrances and not on
## top of another piece of furniture.

const INK := Color("1a1024")

var hub: HubWorld


func _init(world: HubWorld) -> void:
	hub = world


func build(id: String) -> void:
	match id:
		"doc": _doc()
		"stolk": _stolk()
		"superk": _superk()
		"ad": _ad()
		"silly": _silly()
		"lilkey": _lilkey()
		"charo": _charo()


# --- Colocación / Placement ---

## Pone un mueble si cabe (si no, lo acerca un poco al centro; si aun así no, no lo pone)
## Places a piece if it fits (otherwise nudges it towards the centre; failing that, skips it)
func _place(id: String, rel: Vector2, block: Vector2, painter: Callable) -> HubWorld.Prop:
	var c := hub._isle_pos(id)
	var poly: PackedVector2Array = hub._walk_polys[id]
	var p := c + rel
	for tries in 8:
		if _fits(id, p, block, poly):
			if block != Vector2.ZERO:
				hub._blocks.append({"c": p, "r": block})
			return hub._prop(p.round(), painter)
		p = p.move_toward(c, 5.0)
	return null


func _fits(_id: String, p: Vector2, block: Vector2, poly: PackedVector2Array) -> bool:
	var r := maxf(block.x, 6.0)
	for k: Vector2 in [Vector2(-r, 0), Vector2(r, 0), Vector2(0, -block.y - 2.0), Vector2(0, block.y + 2.0)]:
		if not Geometry2D.is_point_in_polygon(p + k, poly):
			return false
	# Lejos de la entrada de los puentes / Away from the bridge entrances
	for b in hub._bridges:
		for end: Vector2 in [b["to"], b["from"]]:
			if end.distance_to(p) < 30.0 + block.x * 0.6:
				return false
	for b in hub._blocks:
		var d: Vector2 = (p - b["c"]).abs()
		var rr: Vector2 = b["r"]
		if d.x < rr.x + block.x + 4.0 and d.y < rr.y + block.y + 4.0:
			return false
	# Lejos de los sitios para hablar o mirar / Away from the talk and look spots
	for s in hub._spots:
		if (s["pos"] as Vector2).distance_to(p) < 22.0 + block.x:
			return false
	return true


## Algo pintado en el suelo de la isla (bajo todo) / Something painted on the island's floor (under everything)
func _floor(id: String, painter: Callable) -> void:
	var c := hub._isle_pos(id)
	hub.floor_painters.append(func(ci: CanvasItem) -> void:
		ci.draw_set_transform(c)
		painter.call(ci)
		ci.draw_set_transform(Vector2.ZERO))


## Caja con contorno de tinta, color y filo de luz arriba / Box with an ink outline, colour and a lit top edge
func _box(ci: CanvasItem, r: Rect2, fill: Color, hi := Color(0, 0, 0, 0)) -> void:
	ci.draw_rect(r.grow(1.0), INK)
	ci.draw_rect(r, fill)
	if hi.a > 0.0:
		ci.draw_rect(Rect2(r.position, Vector2(r.size.x, minf(2.0, r.size.y))), hi)


func _line(ci: CanvasItem, a: Vector2, b: Vector2, col: Color, w := 1.5) -> void:
	ci.draw_line(a, b, INK, w + 2.0)
	ci.draw_line(a, b, col, w)


func _blob(ci: CanvasItem, c: Vector2, r: Vector2, col: Color) -> void:
	ci.draw_colored_polygon(hub._ellipse(c, r + Vector2(1, 1), 14), INK)
	ci.draw_colored_polygon(hub._ellipse(c, r, 14), col)


func _glow(ci: CanvasItem, c: Vector2, size: Vector2, col: Color) -> void:
	ci.draw_texture_rect(DreamBackground.soft_texture(), Rect2(c - size / 2.0, size), false, col)


func _text(ci: CanvasItem, p: Vector2, s: String, col: Color, size := 8) -> void:
	ci.draw_string(UITheme.font("caps"), p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


# --- Doc: consulta del podólogo / Doc: the podiatrist's surgery ---------------------

func _doc() -> void:
	var t := func() -> float: return hub._t
	# Un camino de huellas pintadas hasta la camilla
	# A trail of painted footprints up to the couch
	_floor("doc", func(ci: CanvasItem) -> void:
		for i in 7:
			var f := i / 6.0
			var p := Vector2(-6, 68).lerp(Vector2(24, 2), f) + Vector2(4.0 if i % 2 == 0 else -4.0, 0)
			var col := Color("8fe0ff", 0.7)
			ci.draw_colored_polygon(hub._ellipse(p, Vector2(3.2, 5.0), 10), col)
			for k in 4:
				ci.draw_rect(Rect2(p + Vector2(-3.2 + k * 1.8, -8.0 + absf(k - 1.5) * 0.6), Vector2(1.4, 1.4)), col))
	# Biombo de hospital con tres paneles de tela que se mecen / Hospital screen with three swaying cloth panels
	_place("doc", Vector2(-116, 6), Vector2(20, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2(0, 0), Vector2(24, 3))
		for k in 3:
			var x := -22.0 + k * 15.0
			var sway := sin(t.call() * 1.3 + k) * 0.8
			_box(ci, Rect2(x, -40, 13, 36), Color("cfe7f2"), Color("f4fbff"))
			for fy in range(-36, -6, 6):
				ci.draw_line(Vector2(x + 2 + sway, fy), Vector2(x + 11 + sway, fy + 2), Color("9ccbe0"), 1.0)
			ci.draw_rect(Rect2(x - 1, -42, 1.5, 40), Color("8a90a8"))
			ci.draw_circle(Vector2(x + 1, -1), 1.6, INK)
		ci.draw_rect(Rect2(22, -42, 1.5, 40), Color("8a90a8")))
	# Monitor de constantes en su carrito: el pulso corre por la pantalla y pita
	# Vital-signs monitor on its trolley: the pulse runs across the screen and beeps
	_place("doc", Vector2(100, -34), Vector2(9, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(11, 3))
		_line(ci, Vector2(-7, 0), Vector2(-7, -22), Color("9aa0c0"), 1.2)
		_line(ci, Vector2(7, 0), Vector2(7, -22), Color("9aa0c0"), 1.2)
		_box(ci, Rect2(-9, -12, 18, 3), Color("c8cde0"))
		_box(ci, Rect2(-11, -40, 22, 17), Color("3a3f5c"), Color("5b6285"))
		var scr := Rect2(-9, -38, 18, 12)
		ci.draw_rect(scr, Color("06180f"))
		var tt: float = t.call()
		var pts := PackedVector2Array()
		for i in 19:
			var x := float(i)
			var ph := fmod(tt * 1.2 - x / 18.0, 1.0)
			var y := 0.0
			if ph < 0.06:
				y = -5.0
			elif ph < 0.1:
				y = 3.0
			pts.append(scr.position + Vector2(x, 7.0 + y))
		ci.draw_polyline(pts, Color("5ff2a0"), 1.0)
		var beat := fmod(tt * 1.2, 1.0) < 0.15
		ci.draw_rect(Rect2(8, -45, 3, 3), Color("ff5a6e") if beat else Color("5a2030"))
		if beat:
			_glow(ci, Vector2(9, -44), Vector2(16, 16), Color("ff5a6e", 0.35))
		ci.draw_circle(Vector2(-7, 1), 1.5, INK)
		ci.draw_circle(Vector2(7, 1), 1.5, INK))
	# Báscula de columna: la pesa se desliza buscando el peso / Column scale: the weight slides looking for the reading
	_place("doc", Vector2(-86, 34), Vector2(8, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(10, 3))
		_box(ci, Rect2(-9, -4, 18, 4), Color("dfe3f0"), Color("ffffff"))
		_line(ci, Vector2(5, -4), Vector2(5, -36), Color("c8cde0"), 2.0)
		_box(ci, Rect2(-8, -40, 16, 4), Color("dfe3f0"))
		var k := 0.5 + 0.5 * sin(t.call() * 0.9)
		ci.draw_rect(Rect2(-7 + k * 10.0, -42, 3, 7), INK)
		ci.draw_rect(Rect2(-6.5 + k * 10.0, -41.5, 2, 6), Color("f2c94c")))
	# Sala de espera: tres sillas y el turnomático que avanza / Waiting area: three chairs and the ticket display moving on
	_place("doc", Vector2(52, 44), Vector2(26, 4), func(ci: CanvasItem) -> void:
		for k in 3:
			var x := -22.0 + k * 16.0
			hub._shadow(ci, Vector2(x + 6, 0), Vector2(7, 2))
			_line(ci, Vector2(x + 1, 0), Vector2(x + 1, -8), Color("8a90a8"), 1.0)
			_line(ci, Vector2(x + 11, 0), Vector2(x + 11, -8), Color("8a90a8"), 1.0)
			_box(ci, Rect2(x, -11, 12, 3), Color(["8fc6ff", "7fc7b0", "ff9fb8"][k]))
			_box(ci, Rect2(x, -22, 12, 9), Color(["8fc6ff", "7fc7b0", "ff9fb8"][k]).darkened(0.1))
		# Una revista olvidada en la silla del medio / A forgotten magazine on the middle chair
		_box(ci, Rect2(-3, -13, 7, 2), Color("f6d993")))
	_place("doc", Vector2(116, 30), Vector2(6, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(7, 2))
		_line(ci, Vector2(0, 0), Vector2(0, -30), Color("9aa0c0"), 1.5)
		_box(ci, Rect2(-11, -46, 22, 14), Color("2b2945"), Color("4a4870"))
		var n := 7 + int(t.call() / 5.0) % 90
		var flash := fmod(t.call(), 5.0) < 0.5
		_text(ci, Vector2(-8, -35), "%02d" % n, Color("ffe3a3") if flash else Color("ff8f6a"), 10)
		if flash:
			_glow(ci, Vector2(0, -39), Vector2(34, 24), Color("ffd27a", 0.25)))
	# Planta de consulta / Waiting-room plant
	_place("doc", Vector2(-126, -40), Vector2(6, 3), _plant.bind(Color("5fbf7a")))
	# Maqueta anatómica de un pie en su peana, con un brillo que la recorre
	# Anatomical model of a foot on its plinth, with a gleam running over it
	_place("doc", Vector2(-58, 40), Vector2(17, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(20, 3))
		Sprites.draw(ci, "hub_footmodel")
		var ph := fmod(hub._t, 5.0)
		if ph < 0.6:
			var x := roundf(-12.0 + ph / 0.6 * 24.0)
			ci.draw_rect(Rect2(x, -14, 2, 1), Color(1, 1, 1, 0.8))
			ci.draw_rect(Rect2(x - 1, -13, 2, 1), Color(1, 1, 1, 0.6)))


func _plant(ci: CanvasItem, leaf: Color) -> void:
	hub._shadow(ci, Vector2.ZERO, Vector2(8, 2))
	var sway := sin(hub._t * 1.1) * 1.2
	for k in 5:
		var a := -PI / 2.0 + (k - 2) * 0.45
		var tip := Vector2(cos(a) * 14.0 + sway, -12.0 + sin(a) * 14.0)
		_blob(ci, tip.lerp(Vector2(0, -12), 0.4), Vector2(3, 6), leaf if k % 2 == 0 else leaf.darkened(0.2))
	_box(ci, Rect2(-6, -11, 12, 11), Color("d07a52"), Color("e89a70"))


# --- Stolk: gimnasio / Stolk: gym ------------------------------------------------

func _stolk() -> void:
	var t := func() -> float: return hub._t
	# Esterillas de goma con líneas blancas y una nube de magnesio / Rubber mats with white lines and a chalk patch
	_floor("stolk", func(ci: CanvasItem) -> void:
		for i in 4:
			var r := Rect2(-70 + i * 34, -14, 32, 40)
			ci.draw_rect(r, Color("1e1a2c", 0.45))
			ci.draw_rect(r, Color("3a3350", 0.5), false, 1.0)
		ci.draw_line(Vector2(-70, 30), Vector2(66, 30), Color(1, 1, 1, 0.25), 1.0)
		ci.draw_line(Vector2(-70, -18), Vector2(66, -18), Color(1, 1, 1, 0.25), 1.0)
		_glow(ci, Vector2(-20, 22), Vector2(46, 18), Color(1, 1, 1, 0.12)))
	# Mancuernero con las pesas por colores / Dumbbell rack with colour-coded weights
	_place("stolk", Vector2(-120, 6), Vector2(12, 5), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(14, 3))
		_line(ci, Vector2(-11, 0), Vector2(-8, -26), Color("5a5470"), 2.0)
		_line(ci, Vector2(11, 0), Vector2(8, -26), Color("5a5470"), 2.0)
		for row in 2:
			var y := -10.0 - row * 12.0
			_box(ci, Rect2(-12 + row * 2, y, 24 - row * 4, 2), Color("8a8aa8"))
			for k in 3:
				var x := -8.0 + k * 8.0
				var col := Color(["ff6a8a", "8fe0ff", "f6d993"][(k + row) % 3])
				_box(ci, Rect2(x - 3, y - 4, 2, 4), col)
				_box(ci, Rect2(x + 1, y - 4, 2, 4), col)
				ci.draw_rect(Rect2(x - 1, y - 3, 2, 1), Color("c8c8d8")))
	# Pesas rusas / Kettlebells
	_place("stolk", Vector2(44, 44), Vector2(10, 3), func(ci: CanvasItem) -> void:
		for k in 3:
			var x := -9.0 + k * 9.0
			var s := 1.0 - k * 0.15
			hub._shadow(ci, Vector2(x, 0), Vector2(5, 1.5))
			_blob(ci, Vector2(x, -4 * s), Vector2(4, 4) * s, Color(["2b2945", "ff6a8a", "8fe0ff"][k]))
			ci.draw_arc(Vector2(x, -9 * s), 2.5 * s, PI, TAU, 8, INK, 2.0))
	# Pizarra del gimnasio: título, una rayita por cada levantada (de cinco en cinco) y su marca
	# The gym's board: a title, a tally per lift (in fives) and his record
	_place("stolk", Vector2(18, -50), Vector2(22, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(26, 3))
		Sprites.draw(ci, "hub_repboard")
		var red := Color("d8405e")
		var blue := Color("2f62c8")
		var ink := Color("2b2945")
		tiny(ci, Vector2(-15, -50), "REPS", red, 2)
		# Una mancuerna dibujada a rotulador / A dumbbell drawn in marker
		ci.draw_rect(Rect2(8, -23, 11, 1), blue)
		for x in [9, 16]:
			ci.draw_rect(Rect2(x, -25, 2, 5), blue)
		ci.draw_rect(Rect2(-19, -37, 37, 1), Color(ink, 0.35))
		var n := 1 + int(t.call() / 2.6) % 20
		for g in 4:
			var o := Vector2(-18 + g * 9, -34)
			var k := clampi(n - g * 5, 0, 5)
			for i in mini(k, 4):
				ci.draw_rect(Rect2(o + Vector2(i * 2, 0), Vector2(1, 6)), ink)
			if k == 5:
				for i in 8:
					ci.draw_rect(Rect2(o + Vector2(i - 0.0, 5 - int(i * 0.75)), Vector2(1, 1)), red)
		tiny(ci, Vector2(-18, -25), "MAX99", blue)
		)
	# Fuente de agua con burbujas que suben / Water cooler with rising bubbles
	_place("stolk", Vector2(120, -22), Vector2(6, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(7, 2))
		_box(ci, Rect2(-6, -22, 12, 22), Color("e6e9f5"), Color("ffffff"))
		_box(ci, Rect2(-1, -14, 2, 2), Color("5b8cff"))
		_blob(ci, Vector2(0, -30), Vector2(6, 8), Color("8fd0ff", 0.85))
		for k in 3:
			var ph := fmod(hub._t * 0.7 + k * 0.33, 1.0)
			ci.draw_rect(Rect2(-2 + k * 2, -24 - ph * 12.0, 1, 1), Color(1, 1, 1, 0.9 * (1.0 - ph))))


# --- SuperK: azotea / SuperK: rooftop ----------------------------------------------

func _superk() -> void:
	var t := func() -> float: return hub._t
	# Charcos que brillan / Shimmering puddles
	_floor("superk", func(ci: CanvasItem) -> void:
		for pd: Vector3 in [Vector3(-66, 34, 16), Vector3(70, -10, 12)]:
			ci.draw_colored_polygon(hub._ellipse(Vector2(pd.x, pd.y), Vector2(pd.z, pd.z * 0.35), 16), Color("5a6a9a", 0.45))
			var sh := fmod(hub._t * 0.4 + pd.x, 1.0)
			ci.draw_line(Vector2(pd.x - pd.z * 0.5 + sh * pd.z * 0.6, pd.y - 1), Vector2(pd.x - pd.z * 0.2 + sh * pd.z * 0.6, pd.y - 1), Color(1, 1, 1, 0.5), 1.0))
	# Tendedero con capas de repuesto y un calcetín, ondeando / Clothesline with spare capes and a sock, flapping
	var p0 := Vector2(-62, -50)
	var p1 := Vector2(38, -54)
	var a := _place("superk", p0, Vector2(3, 2), func(ci: CanvasItem) -> void:
		_line(ci, Vector2.ZERO, Vector2(0, -44), Color("9aa0c0"), 1.5))
	var b := _place("superk", p1, Vector2(3, 2), func(ci: CanvasItem) -> void:
		_line(ci, Vector2.ZERO, Vector2(0, -44), Color("9aa0c0"), 1.5))
	if a and b:
		var from := a.position + Vector2(0, -42)
		var to := b.position + Vector2(0, -42)
		hub._prop(((a.position + b.position) / 2.0).round() + Vector2(0, -1), func(ci: CanvasItem) -> void:
			var base := (a.position + b.position) / 2.0 + Vector2(0, -1)
			var f := from - base
			var e := to - base
			var mid := (f + e) / 2.0 + Vector2(0, 5)
			ci.draw_polyline(PackedVector2Array([f, mid, e]), Color("dfe3f0"), 1.0)
			var items := [[0.2, "e8742c", 16.0], [0.45, "7a4ad6", 18.0], [0.68, "e8742c", 14.0], [0.86, "ff6a8a", 7.0]]
			for it: Array in items:
				var u: float = it[0]
				var top: Vector2 = (f.lerp(mid, u * 2.0) if u < 0.5 else mid.lerp(e, (u - 0.5) * 2.0))
				var rlen: float = it[2]
				var col := Color(it[1])
				var wv := sin(t.call() * 3.0 + u * 9.0) * 2.5
				var poly := PackedVector2Array([top + Vector2(-5, 0), top + Vector2(5, 0), top + Vector2(6 + wv, rlen), top + Vector2(-6 + wv * 0.7, rlen)])
				var outl := PackedVector2Array()
				for q in poly:
					outl.append(q + (q - (top + Vector2(0, rlen / 2.0))).normalized() * 1.2)
				ci.draw_colored_polygon(outl, INK)
				ci.draw_colored_polygon(poly, col)
				if rlen > 15.0 and it[1] == "7a4ad6":
					ci.draw_circle(top + Vector2(wv * 0.4, rlen * 0.45), 3.2, Color("f2c94c"))
					_text(ci, top + Vector2(wv * 0.4 - 2.2, rlen * 0.45 + 2.5), "K", Color("7a4ad6"), 7)
				ci.draw_rect(Rect2(top + Vector2(-1, -1.5), Vector2(2, 3)), Color("f6d993")))
	# Tumbona con el periódico del día / Sun lounger with today's paper
	_place("superk", Vector2(-56, 44), Vector2(16, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(18, 3))
		_line(ci, Vector2(-14, 0), Vector2(-12, -6), Color("9aa0c0"), 1.0)
		_line(ci, Vector2(14, 0), Vector2(12, -6), Color("9aa0c0"), 1.0)
		_box(ci, Rect2(-16, -9, 26, 4), Color("8fe0ff"), Color("c8f2ff"))
		var back := PackedVector2Array([Vector2(10, -9), Vector2(17, -22), Vector2(20, -20), Vector2(13, -5)])
		ci.draw_colored_polygon(back, INK)
		ci.draw_colored_polygon(PackedVector2Array([Vector2(11, -9), Vector2(17, -20.5), Vector2(19, -19.5), Vector2(13, -6)]), Color("8fe0ff"))
		_box(ci, Rect2(-8, -13, 10, 5), Color("f4f2ea"))
		ci.draw_rect(Rect2(-7, -12, 8, 1), Color("2b2945"))
		ci.draw_rect(Rect2(-7, -10, 5, 1), Color("9aa0c0")))
	# Palomas que picotean; cuando SuperK despega, revolotean / Pigeons pecking; when SuperK takes off, they flutter up
	hub._prop(hub._isle_pos("superk") + Vector2(54, 46), func(ci: CanvasItem) -> void:
		var tt: float = t.call()
		var fly := fmod(tt, HubWorld.SK_CYCLE) - (HubWorld.SK_CYCLE - HubWorld.SK_FLIGHT)
		var up := 0.0
		if fly > -0.1:
			up = sin(clampf((fly + 0.1) / (HubWorld.SK_FLIGHT + 0.4), 0.0, 1.0) * PI)
		for k in 4:
			var home := Vector2(-14 + k * 9, (k % 2) * 4.0)
			var p := home + Vector2(sin(tt * 0.5 + k) * 2.0, 0)
			var h := up * (14.0 + k * 5.0)
			hub._shadow(ci, p, Vector2(3, 1), 0.2)
			var body := p + Vector2(0, -3 - h)
			var peck := 0.0 if h > 0.5 else maxf(0.0, sin(tt * 4.0 + k * 1.7)) * 2.0
			_blob(ci, body, Vector2(3.2, 2.3), Color("a7a9c4"))
			ci.draw_circle(body + Vector2(2.6, -1.8 + peck), 1.6, INK)
			ci.draw_circle(body + Vector2(2.6, -1.8 + peck), 1.1, Color("8c8fb0"))
			ci.draw_rect(Rect2(body + Vector2(3.6, -2 + peck), Vector2(1, 0.8)), Color("f2a94c"))
			if h > 0.5:
				var flap := sin(tt * 30.0 + k) * 3.0
				ci.draw_line(body + Vector2(-1, -1), body + Vector2(-4, -3 - flap), INK, 1.5)
				ci.draw_line(body + Vector2(1, -1), body + Vector2(3, -3 - flap), INK, 1.5))
	# Jardineras de la azotea con tomateras / Rooftop planters with tomato plants
	_place("superk", Vector2(104, 44), Vector2(14, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(16, 3))
		_box(ci, Rect2(-15, -8, 30, 8), Color("8a5a3a"), Color("a8744c"))
		for k in 4:
			var x := -11.0 + k * 7.0
			var sway := sin(hub._t * 1.3 + k) * 1.0
			_line(ci, Vector2(x, -8), Vector2(x + sway, -20), Color("5fbf7a"), 1.0)
			_blob(ci, Vector2(x + sway - 2, -16), Vector2(2.5, 1.5), Color("5fbf7a"))
			if k % 2 == 0:
				ci.draw_circle(Vector2(x + sway + 1, -14), 1.8, Color("e8283c")))
	# Mancuerna gigante de «1 T» / Giant "1 T" dumbbell
	_place("superk", Vector2(118, -10), Vector2(14, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(18, 3))
		_box(ci, Rect2(-10, -8, 20, 3), Color("c8c8d8"))
		for x: float in [-16.0, 10.0]:
			_box(ci, Rect2(x, -14, 6, 14), Color("3a3350"), Color("5a5470"))
		_text(ci, Vector2(-6, -15), "1T", Color("f2c94c"), 7))


# --- Mr. Ad: escaparate / Mr. Ad: shop window --------------------------------------

func _ad() -> void:
	var t := func() -> float: return hub._t
	# Alfombra roja hasta la tienda, pegatinas de oferta y folletos que se arrastran
	# Red carpet up to the shop, sale stickers and flyers skittering about
	_floor("ad", func(ci: CanvasItem) -> void:
		ci.draw_rect(Rect2(-18, -20, 36, 90), Color("b8283c", 0.55))
		ci.draw_rect(Rect2(-18, -20, 2, 90), Color("f2c94c", 0.5))
		ci.draw_rect(Rect2(16, -20, 2, 90), Color("f2c94c", 0.5))
		for st: Vector3 in [Vector3(-70, 30, 0.3), Vector3(64, 10, -0.2), Vector3(-40, 56, 0.1)]:
			ci.draw_set_transform(hub._isle_pos("ad") + Vector2(st.x, st.y), st.z)
			ci.draw_colored_polygon(hub._ellipse(Vector2.ZERO, Vector2(11, 6), 12), Color("ffd23c", 0.7))
			_text(ci, Vector2(-8, 3), "-50%", Color("b8283c"), 7)
		ci.draw_set_transform(hub._isle_pos("ad"))
		for k in 4:
			var ph := fmod(hub._t * 0.08 + k * 0.25, 1.0)
			var p := Vector2(-110 + ph * 220.0, 20 + sin(ph * TAU * 2.0 + k) * 20.0 + k * 8.0)
			ci.draw_set_transform(hub._isle_pos("ad") + p, sin(hub._t * 2.0 + k) * 0.6)
			ci.draw_rect(Rect2(-3, -2, 6, 4), Color("f4f2ea", 0.8))
			ci.draw_rect(Rect2(-2, -1, 4, 1), Color("e85d75", 0.8))
		ci.draw_set_transform(hub._isle_pos("ad")))
	# Muñeco hinchable que baila sin parar / Inflatable tube man that never stops dancing
	_place("ad", Vector2(-118, -14), Vector2(6, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(8, 2))
		_box(ci, Rect2(-6, -6, 12, 6), Color("3a3350"))
		var tt: float = t.call()
		var pts := PackedVector2Array()
		for i in 9:
			var f := i / 8.0
			pts.append(Vector2(sin(tt * 4.0 - f * 3.5) * 7.0 * f + sin(tt * 9.0) * f * 2.0, -6.0 - f * 52.0))
		ci.draw_polyline(pts, INK, 9.0)
		ci.draw_polyline(pts, Color("ff6a3c"), 7.0)
		var top := pts[8]
		var arm := sin(tt * 6.0) * 10.0
		_line(ci, pts[6], pts[6] + Vector2(-10, -4 + arm), Color("ff6a3c"), 2.5)
		_line(ci, pts[6], pts[6] + Vector2(10, -4 - arm), Color("ff6a3c"), 2.5)
		_blob(ci, top + Vector2(0, -3), Vector2(5, 5), Color("ff6a3c"))
		ci.draw_rect(Rect2(top + Vector2(-3, -5), Vector2(1.5, 1.5)), INK)
		ci.draw_rect(Rect2(top + Vector2(1.5, -5), Vector2(1.5, 1.5)), INK)
		ci.draw_arc(top + Vector2(0, -2.5), 2.5, 0.2, PI - 0.2, 6, INK, 1.0)
		ci.draw_rect(Rect2(top + Vector2(-5, -9), Vector2(10, 2)), Color("ffd23c")))
	# Racimo de globos atados a un peso / Bunch of balloons tied to a weight
	_place("ad", Vector2(118, -14), Vector2(5, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(6, 2))
		_box(ci, Rect2(-4, -5, 8, 5), Color("6a6a88"))
		var tt: float = t.call()
		for k in 4:
			var p := Vector2(-9 + k * 6, -48 - (k % 2) * 8.0) + Vector2(sin(tt * 1.4 + k) * 2.0, cos(tt * 1.1 + k) * 1.5)
			ci.draw_line(Vector2(0, -5), p + Vector2(0, 6), Color("dfe3f0", 0.8), 1.0)
			_blob(ci, p, Vector2(5, 6), Color(["ff6a8a", "ffd23c", "8fe0ff", "7fe0a0"][k]))
			ci.draw_rect(Rect2(p + Vector2(-2.5, -3.5), Vector2(1.5, 2)), Color(1, 1, 1, 0.7))
			if k == 1:
				_text(ci, p + Vector2(-4, 2.5), "AD", Color("b8283c"), 6))
	# Carrito con cajas de productos / Trolley full of product boxes
	_place("ad", Vector2(-66, 44), Vector2(12, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(14, 3))
		for x: float in [-9.0, 7.0]:
			ci.draw_circle(Vector2(x, -1), 2.0, INK)
		var basket := PackedVector2Array([Vector2(-13, -18), Vector2(12, -18), Vector2(9, -5), Vector2(-10, -5)])
		ci.draw_colored_polygon(basket, INK)
		for k in 3:
			_box(ci, Rect2(-10 + k * 7, -26 + (k % 2) * 3, 6, 8), Color(["ffd23c", "8fe0ff", "ff6a8a"][k]))
		for x in range(-11, 11, 3):
			ci.draw_line(Vector2(x, -17), Vector2(x * 0.85, -6), Color("c8cde0"), 1.0)
		ci.draw_line(Vector2(-12, -17), Vector2(11, -17), Color("c8cde0"), 1.0)
		_line(ci, Vector2(12, -18), Vector2(16, -24), Color("c8cde0"), 1.0))
	# Pirámide de cajas «AD» / Pyramid of "AD" boxes
	_place("ad", Vector2(64, 46), Vector2(14, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(16, 3))
		for row in 3:
			for k in 3 - row:
				var r := Rect2(-14 + k * 10 + row * 5, -9 - row * 9, 9, 8)
				_box(ci, r, Color("f2c94c") if (k + row) % 2 == 0 else Color("e85d75"), Color(1, 1, 1, 0.4))
				_text(ci, r.position + Vector2(1, 6.5), "AD", INK, 5))


# --- Silly: guarida / Silly: den ------------------------------------------------

func _silly() -> void:
	var t := func() -> float: return hub._t
	# Cables por el suelo con pulsos de datos que corren hasta los servidores
	# Cables across the floor with data pulses running to the servers
	_floor("silly", func(ci: CanvasItem) -> void:
		var paths: Array[PackedVector2Array] = [
			PackedVector2Array([Vector2(-74, -42), Vector2(-60, -20), Vector2(-30, -16), Vector2(-10, -30)]),
			PackedVector2Array([Vector2(74, -42), Vector2(58, -14), Vector2(30, -18), Vector2(10, -30)]),
			PackedVector2Array([Vector2(-10, -30), Vector2(-40, 10), Vector2(-90, 18), Vector2(-104, 22)]),
		]
		var cols := [Color("5ff2a0"), Color("8fe0ff"), Color("ff7ad9")]
		for i in paths.size():
			ci.draw_polyline(paths[i], Color("0c1a14", 0.8), 3.0)
			ci.draw_polyline(paths[i], Color(cols[i], 0.25), 1.0)
			var ph := fmod(hub._t * 0.6 + i * 0.37, 1.0)
			var total := 0.0
			for k in paths[i].size() - 1:
				total += paths[i][k].distance_to(paths[i][k + 1])
			var want := ph * total
			for k in paths[i].size() - 1:
				var seg := paths[i][k].distance_to(paths[i][k + 1])
				if want <= seg:
					var p := paths[i][k].lerp(paths[i][k + 1], want / seg)
					_glow(ci, p, Vector2(10, 10), Color(cols[i], 0.6))
					ci.draw_rect(Rect2(p - Vector2(1, 1), Vector2(2, 2)), cols[i])
					break
				want -= seg)
	# Puf con un mando y un patito de goma (para depurar) / Beanbag with a controller and a rubber duck (for debugging)
	_place("silly", Vector2(-104, 22), Vector2(14, 5), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(16, 3))
		var squish := 1.0 + sin(hub._t * 0.8) * 0.02
		_blob(ci, Vector2(0, -8), Vector2(15 * squish, 9 / squish), Color("6a3fb0"))
		_blob(ci, Vector2(-2, -11), Vector2(9, 5), Color("8a5fd0"))
		_box(ci, Rect2(-6, -16, 9, 4), Color("2b2945"))
		ci.draw_rect(Rect2(-5, -15, 1.5, 1.5), Color("ff6a8a"))
		ci.draw_rect(Rect2(0, -15, 1.5, 1.5), Color("5ff2a0"))
		_blob(ci, Vector2(8, -17), Vector2(3.5, 3), Color("ffd23c"))
		ci.draw_circle(Vector2(10, -21), 2.6, INK)
		ci.draw_circle(Vector2(10, -21), 2.0, Color("ffd23c"))
		ci.draw_rect(Rect2(12, -21, 2, 1), Color("ff8f3c")))
	# Torre de cajas de pizza y pirámide de latas / Tower of pizza boxes and a pyramid of cans
	_place("silly", Vector2(100, 22), Vector2(12, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(14, 3))
		for k in 4:
			_box(ci, Rect2(-14 + (k % 2), -4 - k * 4, 14, 3), Color("e8d0a0"), Color("fff0c8"))
		ci.draw_rect(Rect2(-11, -16, 6, 1), Color("e85d75"))
		for row in 3:
			for k in 3 - row:
				var r := Rect2(3 + k * 4 + row * 2, -6 - row * 6, 3, 5)
				_box(ci, r, Color("5ff2a0") if (k + row) % 2 == 0 else Color("8fe0ff")))
	# Corcho con notas adhesivas y un hilo rojo que las une / Corkboard with sticky notes and red string linking them
	_place("silly", Vector2(-120, -34), Vector2(10, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(12, 3))
		_line(ci, Vector2(-8, 0), Vector2(-6, -16), Color("6a5a48"), 1.2)
		_line(ci, Vector2(8, 0), Vector2(6, -16), Color("6a5a48"), 1.2)
		_box(ci, Rect2(-13, -38, 26, 22), Color("b48a5c"), Color("c8a070"))
		var notes := [Vector2(-10, -35), Vector2(2, -34), Vector2(-6, -26), Vector2(5, -24)]
		for i in notes.size():
			ci.draw_rect(Rect2(notes[i], Vector2(6, 5)), Color(["ffd23c", "ff9fc8", "8fe0ff", "7fe0a0"][i]))
		ci.draw_polyline(PackedVector2Array([notes[0] + Vector2(3, 2), notes[1] + Vector2(3, 2), notes[2] + Vector2(3, 2), notes[3] + Vector2(3, 2)]), Color("e8283c"), 1.0))
	# Proyector de hologramas: un cubo de alambre que gira / Hologram projector: a spinning wireframe cube
	_place("silly", Vector2(-62, 44), Vector2(7, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(8, 2))
		_box(ci, Rect2(-6, -4, 12, 4), Color("2b2945"), Color("4a4870"))
		ci.draw_colored_polygon(PackedVector2Array([Vector2(-3, -4), Vector2(3, -4), Vector2(12, -40), Vector2(-12, -40)]), Color("5ff2a0", 0.08))
		var a := hub._t * 0.9
		var verts: Array[Vector2] = []
		for v in 8:
			var p3 := Vector3(1.0 if v & 1 else -1.0, 1.0 if v & 2 else -1.0, 1.0 if v & 4 else -1.0)
			var x := p3.x * cos(a) - p3.z * sin(a)
			var z := p3.x * sin(a) + p3.z * cos(a)
			var y := p3.y * cos(0.5) - z * sin(0.5)
			verts.append(Vector2(x * 7.0, -26.0 + y * 7.0 + sin(hub._t * 2.0) * 1.5))
		var col := Color("5ff2a0", 0.6 + 0.3 * sin(hub._t * 7.0))
		for e: Vector2i in [Vector2i(0, 1), Vector2i(2, 3), Vector2i(4, 5), Vector2i(6, 7), Vector2i(0, 2), Vector2i(1, 3), Vector2i(4, 6), Vector2i(5, 7), Vector2i(0, 4), Vector2i(1, 5), Vector2i(2, 6), Vector2i(3, 7)]:
			ci.draw_line(verts[e.x], verts[e.y], col, 1.0)
		_glow(ci, Vector2(0, -26), Vector2(30, 30), Color("5ff2a0", 0.15)))
	# Robot aspirador que da vueltas por la guarida / Robot vacuum doing laps of the den
	hub._prop(hub._isle_pos("silly") + Vector2(10, 40), func(ci: CanvasItem) -> void:
		var tt: float = t.call() * 0.5
		var p := Vector2(sin(tt) * 34.0, sin(tt * 2.0) * 8.0)
		hub._shadow(ci, p, Vector2(7, 2), 0.25)
		_blob(ci, p + Vector2(0, -3), Vector2(7, 3.5), Color("3a3f5c"))
		ci.draw_colored_polygon(hub._ellipse(p + Vector2(0, -4), Vector2(5, 2), 10), Color("5b6285"))
		var on := fmod(t.call(), 1.0) < 0.5
		ci.draw_rect(Rect2(p + Vector2(-1, -5), Vector2(2, 1)), Color("5ff2a0") if on else Color("1f6a4a"))
		if on:
			_glow(ci, p + Vector2(0, -5), Vector2(10, 8), Color("5ff2a0", 0.3)))


# --- Lil Key: escenario / Lil Key: stage ---------------------------------------------

func _lilkey() -> void:
	var t := func() -> float: return hub._t
	# Pista de baile de luces que cambian al ritmo / Light-up dance floor changing with the beat
	_floor("lilkey", func(ci: CanvasItem) -> void:
		var beat := int(hub._t * 100.0 / 60.0)
		var cols := [Color("ff6a8a"), Color("8fe0ff"), Color("f6d993"), Color("b18cff")]
		for row in 3:
			for k in 7:
				var r := Rect2(-63 + k * 18, 18 + row * 11, 17, 10)
				var on := absi(hash(k * 31 + row * 17 + beat * 7)) % 3 == 0
				var col: Color = cols[absi(hash(k + row * 5 + beat)) % 4]
				ci.draw_rect(r, Color(col, 0.55) if on else Color("2a2140", 0.5))
				if on:
					_glow(ci, r.get_center(), Vector2(30, 22), Color(col, 0.25)))
	# Mesa de DJ con el disco que gira / DJ desk with the spinning record
	_place("lilkey", Vector2(52, -34), Vector2(16, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(18, 3))
		_box(ci, Rect2(-16, -14, 32, 14), Color("2b2945"), Color("4a4870"))
		ci.draw_rect(Rect2(-14, -6, 28, 2), Color("ff6a8a", 0.6 + 0.4 * sin(hub._t * 10.0)))
		_box(ci, Rect2(-16, -18, 32, 4), Color("3a3350"))
		var tt: float = t.call()
		for x: float in [-8.0, 8.0]:
			ci.draw_colored_polygon(hub._ellipse(Vector2(x, -17), Vector2(6, 2.2), 14), INK)
			ci.draw_colored_polygon(hub._ellipse(Vector2(x, -17), Vector2(5, 1.6), 14), Color("1a1a24"))
			var a := tt * 6.0 + x
			ci.draw_line(Vector2(x, -17), Vector2(x, -17) + Vector2(cos(a) * 4.0, sin(a) * 1.4), Color("8fe0ff"), 1.0)
			ci.draw_circle(Vector2(x, -17), 1.0, Color("ff6a8a")))
	# Máquina de humo que echa nubecitas / Smoke machine puffing little clouds
	_place("lilkey", Vector2(-56, -38), Vector2(7, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(8, 2))
		_box(ci, Rect2(-7, -8, 14, 8), Color("3a3350"), Color("5a5470"))
		ci.draw_rect(Rect2(5, -6, 3, 3), INK)
		for k in 5:
			var ph := fmod(hub._t * 0.3 + k * 0.2, 1.0)
			var p := Vector2(8 + ph * 40.0, -5 - ph * 10.0 + sin(ph * 6.0 + k) * 3.0)
			_glow(ci, p, Vector2(14, 10) * (1.0 + ph * 2.0), Color(0.9, 0.85, 1.0, 0.35 * (1.0 - ph))))
	# Fans de cartón con barritas de luz / Cardboard fans with glowsticks
	for fan: Vector3 in [Vector3(-96, 50, 0.0), Vector3(96, 48, 1.0), Vector3(120, 18, 2.0)]:
		_place("lilkey", Vector2(fan.x, fan.y), Vector2(5, 2), func(ci: CanvasItem) -> void:
			hub._shadow(ci, Vector2.ZERO, Vector2(6, 2))
			var tt: float = t.call()
			var hop := absf(sin(tt * 100.0 / 60.0 * PI + fan.z)) * 2.0
			var col := Color(["5a4a7a", "4a5a7a", "6a4a6a"][int(fan.z)])
			_box(ci, Rect2(-4, -22 - hop, 8, 16), col)
			_blob(ci, Vector2(0, -27 - hop), Vector2(4, 4), col)
			var arm := sin(tt * 5.0 + fan.z) * 0.6
			var hand := Vector2(-4, -20 - hop) + Vector2(sin(arm - 0.6), -cos(arm - 0.6)) * 10.0
			_line(ci, Vector2(-4, -20 - hop), hand, col, 2.0)
			var gc := Color(["7fff9a", "ff7ad9", "8fe0ff"][int(fan.z)])
			ci.draw_line(hand, hand + Vector2(0, -6), gc, 2.0)
			_glow(ci, hand + Vector2(0, -3), Vector2(14, 14), Color(gc, 0.4)))


# --- Charo: su rincón / Charo: her corner ----------------------------------------------

func _charo() -> void:
	var t := func() -> float: return hub._t
	# Mesita con la tetera humeante y un plato de pastas / Side table with the steaming teapot and a plate of biscuits
	_place("charo", Vector2(46, -24), Vector2(10, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(12, 3))
		_line(ci, Vector2(0, 0), Vector2(0, -14), Color("8a5a3a"), 2.0)
		_box(ci, Rect2(-6, -1, 12, 2), Color("8a5a3a"))
		ci.draw_colored_polygon(hub._ellipse(Vector2(0, -15), Vector2(12, 3.5), 14), INK)
		ci.draw_colored_polygon(hub._ellipse(Vector2(0, -15), Vector2(11, 2.8), 14), Color("f4e6f0"))
		_blob(ci, Vector2(-3, -20), Vector2(4.5, 4), Color("8fc6ff"))
		ci.draw_line(Vector2(1, -21), Vector2(4, -24), INK, 2.0)
		ci.draw_line(Vector2(1, -21), Vector2(4, -24), Color("8fc6ff"), 1.0)
		ci.draw_rect(Rect2(-4, -25, 2, 1.5), Color("8fc6ff"))
		for k in 3:
			ci.draw_circle(Vector2(5 + k * 2, -16), 1.3, Color("d8a050"))
		for k in 3:
			var ph := fmod(hub._t * 0.5 + k * 0.33, 1.0)
			_glow(ci, Vector2(4 + sin(ph * 6.0 + k) * 2.0, -26 - ph * 14.0), Vector2(6, 6) * (1.0 + ph), Color(1, 1, 1, 0.45 * (1.0 - ph))))
	# Jaula con un canario que salta y canta / Cage with a canary that hops and sings
	_place("charo", Vector2(-104, -30), Vector2(6, 3), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(8, 2))
		_line(ci, Vector2(0, 0), Vector2(0, -26), Color("c8a050"), 1.5)
		_box(ci, Rect2(-6, -1, 12, 2), Color("c8a050"))
		var tt: float = t.call()
		var hop := maxf(0.0, sin(tt * 3.0)) * 3.0
		var bird := Vector2(sin(floorf(tt * 0.8)) * 3.0, -32 - hop)
		_blob(ci, bird, Vector2(3, 2.5), Color("ffd23c"))
		ci.draw_circle(bird + Vector2(2, -2), 1.8, Color("ffd23c"))
		ci.draw_rect(Rect2(bird + Vector2(3.4, -2.2), Vector2(1.2, 0.8)), Color("ff8f3c"))
		ci.draw_rect(Rect2(bird + Vector2(2, -2.8), Vector2(0.8, 0.8)), INK)
		ci.draw_rect(Rect2(-7, -30, 14, 1), Color("c8a050"))
		for x in range(-8, 9, 3):
			ci.draw_line(Vector2(x, -26), Vector2(x * 0.6, -42), Color("e0c070"), 1.0)
		ci.draw_arc(Vector2(0, -42), 5.0, PI, TAU, 10, Color("e0c070"), 1.0)
		ci.draw_line(Vector2(-8, -26), Vector2(8, -26), Color("e0c070"), 1.0)
		if fmod(tt, 4.0) < 1.6:
			var ph := fmod(tt, 4.0) / 1.6
			for k in 2:
				var np := Vector2(6 + ph * 10.0 + k * 5, -44 - ph * 10.0 - k * 4)
				ci.draw_rect(Rect2(np, Vector2(2, 2)), Color("ffe3a3", 1.0 - ph))
				ci.draw_line(np + Vector2(2, 2), np + Vector2(2, -3), Color("ffe3a3", 1.0 - ph), 1.0))
	# Aparador con fotos de la familia y una radio antigua / Sideboard with family photos and an old radio
	_place("charo", Vector2(96, -40), Vector2(18, 4), func(ci: CanvasItem) -> void:
		hub._shadow(ci, Vector2.ZERO, Vector2(20, 3))
		_box(ci, Rect2(-18, -16, 36, 16), Color("8a5a3a"), Color("a8744c"))
		ci.draw_rect(Rect2(-16, -12, 15, 10), Color("6e4630"))
		ci.draw_rect(Rect2(1, -12, 15, 10), Color("6e4630"))
		ci.draw_circle(Vector2(-3, -7), 0.8, Color("f2c94c"))
		ci.draw_circle(Vector2(3, -7), 0.8, Color("f2c94c"))
		for k in 3:
			var x := -16.0 + k * 7.0
			_box(ci, Rect2(x, -24 + (k % 2), 5, 7), Color("f2c94c"))
			ci.draw_rect(Rect2(x + 1, -23 + (k % 2), 3, 5), Color(["ff9fb8", "8fc6ff", "b8e0a0"][k]))
		_box(ci, Rect2(5, -26, 12, 9), Color("c87a4c"), Color("e09a6a"))
		ci.draw_rect(Rect2(6, -24, 6, 5), Color("6e4630"))
		ci.draw_circle(Vector2(14, -22), 1.2, Color("f2c94c"))
		var ph := fmod(hub._t * 0.7, 1.0)
		ci.draw_rect(Rect2(Vector2(16 + ph * 6.0, -30 - ph * 8.0), Vector2(1.5, 1.5)), Color("ffe3a3", 1.0 - ph)))
	# Ovillo que se escapa de la cesta rodando y deja su hebra / A ball of yarn escaping the basket, rolling and trailing its thread
	var basket := hub._isle_pos("charo") + Vector2(40, 8)
	hub._prop(basket + Vector2(0, 6), func(ci: CanvasItem) -> void:
		var ph := fmod(hub._t / 9.0, 1.0)
		var k := clampf(ph / 0.55, 0.0, 1.0)
		k = 1.0 - pow(1.0 - k, 2.0)
		if ph > 0.85:
			k = 1.0 - (ph - 0.85) / 0.15
		var p := Vector2(k * 46.0, -1 + k * 8.0)
		ci.draw_polyline(PackedVector2Array([Vector2(-4, -6), Vector2(p.x * 0.5, p.y * 0.4 - 1), p + Vector2(0, -3)]), Color("e85d75"), 1.0)
		_blob(ci, p + Vector2(0, -3), Vector2(3.2, 3.2), Color("e85d75"))
		var spin := hub._t * 5.0 * (1.0 if ph < 0.55 else 0.0)
		ci.draw_line(p + Vector2(0, -3) + Vector2(cos(spin), sin(spin)) * 2.5, p + Vector2(0, -3) - Vector2(cos(spin), sin(spin)) * 2.5, Color("ff8fb1"), 1.0))
	_place("charo", Vector2(-118, 14), Vector2(6, 3), _plant.bind(Color("e85d75")))


# --- Letras diminutas y detalles animados / Tiny letters and animated details --------------------

## Letras de 3 x 5 píxeles, para carteles que se leen a escala 1:1 / 3 x 5 pixel letters, for signs that read at 1:1 scale
const TINY := {
	"A": "757755", "B": "656566", "C": "744447", "D": "655556", "E": "746447", "F": "746444", "G": "745557", "H": "557555", "I": "722227",
	"K": "556655", "L": "444447", "M": "577555", "N": "675555", "O": "755557", "P": "757444", "R": "756655", "S": "743117", "T": "722222",
	"U": "555557", "V": "555552", "X": "552255", "Y": "557222", "0": "755557", "1": "262227", "2": "717447", "3": "717117", "4": "557111",
	"5": "747117", "6": "747557", "7": "711222", "8": "757557", "9": "757117", "+": "002720", "-": "000700", ".": "000002", "%": "512445", " ": "000000",
}


static func tiny(ci: CanvasItem, at: Vector2, text: String, col: Color, k := 1, clip := Rect2()) -> void:
	var x := at.x
	for ch in text:
		var g: String = TINY.get(ch, "000000")
		for r in 6:
			var bits := int(g[r])
			for c in 3:
				if bits & (4 >> c):
					var px := Rect2(x + c * k, at.y + r * (1 if k == 1 else 1.5), k, 1 if k == 1 else 1.5)
					if clip.size == Vector2.ZERO or clip.encloses(px):
						ci.draw_rect(px, col)
		x += 4 * k


## Teletipo luminoso de la cornisa: los valores del plano astral suben y bajan
## Lit ticker on the cornice: the astral plane's stocks go up and down
const STOCKS := [["KRKR", 4.2], ["SVNH", 1.8], ["STLK", -3.1], ["SILY", 7.7], ["DOC", 0.4], ["CHEF", -1.2], ["SPRK", 9.9], ["LUNA", 2.5], ["FOOX", -8.0]]


static func stock_ticker(ci: CanvasItem, r: Rect2, t: float) -> void:
	ci.draw_rect(r, Color("0c0a16"))
	ci.draw_rect(Rect2(r.position.x, r.end.y, r.size.x, 1), Color("c9961e"))
	var total := 0.0
	for s: Array in STOCKS:
		total += (String(s[0]).length() + 7) * 4.0
	var x := r.position.x - fmod(floorf(t * 16.0), total)
	for rep in 2:
		for s: Array in STOCKS:
			var name_w := (String(s[0]).length() + 1) * 4.0
			if x < r.end.x and x + name_w + 24.0 > r.position.x:
				var up: bool = float(s[1]) >= 0.0
				tiny(ci, Vector2(x, r.position.y + 1), s[0], Color("ffd27a"), 1, r)
				tiny(ci, Vector2(x + name_w, r.position.y + 1), "%+.1f" % s[1], Color("5ff2a0") if up else Color("ff6a7a"), 1, r)
			x += name_w + 24.0


## La cinta de papel que escupe el teletipo y se amontona en el suelo
## The paper tape the ticker spits out, piling up on the floor
static func ticker_tape(ci: CanvasItem, t: float) -> void:
	var paper := Color("e8e2d0")
	var pts := PackedVector2Array()
	for i in 15:
		var f := i / 14.0
		pts.append(Vector2(8.0 + sin(f * 9.0 + t * 1.6) * 2.0 * f + f * 5.0, -30.0 + f * 28.0))
	ci.draw_polyline(pts, Color("1a1024"), 4.0)
	ci.draw_polyline(pts, paper, 2.0)
	# Las cifras impresas bajan por la cinta / The printed figures travel down the tape
	for i in 5:
		var f := fposmod(t * 0.35 + i / 5.0, 1.0)
		var p := pts[int(f * 14.0)]
		ci.draw_rect(Rect2(p.round() - Vector2(0, 0), Vector2(1, 1)), Color("8a5a5a"))
	for k in 4:
		ci.draw_arc(Vector2(13 + k * 2.0 - 2.0, -2.0 - k % 2), 3.0, 0.0, TAU, 8, Color("1a1024"), 2.4)
		ci.draw_arc(Vector2(13 + k * 2.0 - 2.0, -2.0 - k % 2), 3.0, 0.0, TAU, 8, paper, 1.0)


## Brillitos que aparecen y se apagan dentro de una zona / Sparkles that come and go inside an area
static func sparkles(ci: CanvasItem, r: Rect2, t: float, col: Color) -> void:
	for i in 3:
		var ph := t * 0.7 + i * 0.37
		var n := floorf(ph)
		var k := sin((ph - n) * PI)
		var p := (r.position + Vector2(fposmod(n * 7.31 + i * 5.1, r.size.x), fposmod(n * 3.77 + i * 8.3, r.size.y))).round()
		ci.draw_rect(Rect2(p, Vector2(1, 1)), Color(col, k))
		if k > 0.7:
			for o: Vector2 in [Vector2(-1, 0), Vector2(1, 0), Vector2(0, -1), Vector2(0, 1)]:
				ci.draw_rect(Rect2(p + o, Vector2(1, 1)), Color(col, k * 0.6))


## Cada pocos segundos cae una moneda en la hucha / Every few seconds a coin drops into the piggy bank
static func piggy_coin(ci: CanvasItem, t: float) -> void:
	sparkles(ci, Rect2(-10, -36, 18, 10), t, Color("fff6c8"))
	var ph := fmod(t, 4.0)
	if ph < 0.7:
		var y := lerpf(-66.0, -38.0, (ph / 0.7) * (ph / 0.7))
		var w := 1.0 + 2.0 * absf(cos(t * 12.0))
		ci.draw_rect(Rect2(-1.0 - w / 2.0 - 1.0, y - 3.0, w + 2.0, 6), Color("1a1024"))
		ci.draw_rect(Rect2(-1.0 - w / 2.0, y - 2.0, w, 4), Color("f2c94c"))
	elif ph < 1.1:
		var k := (ph - 0.7) / 0.4
		for a in 5:
			var d := Vector2.from_angle(-PI * (a + 0.5) / 5.0) * (4.0 + k * 9.0)
			ci.draw_rect(Rect2((Vector2(-1, -38) + d).round(), Vector2(1, 1)), Color("fff0b0", 1.0 - k))
