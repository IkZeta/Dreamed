class_name PincheStage
extends LifeStage
## Final del pinche: la cocina. De niño acaban tirándose harina a puñados, y es el mejor día.
## De joven entra a trabajar de ayudante. Y ahí se queda: la misma tabla, el mismo cuchillo, el autobús
## de noche, y otra vez la tabla, cada vez más viejo. La cámara se aleja y no hay final: una fila de
## puestos idénticos, con un Kroker idéntico en cada uno, cortando a la vez.
## The kitchen boy's ending: the kitchen. As a boy they end up throwing flour at each other by the
## handful, and it's the best day ever. As a teenager he starts work as a kitchen hand. And there he stays: the same
## board, the same knife, the night bus, and the board again, older each time. The camera pulls away and
## there's no end to it: a row of identical stations, an identical Kroker at each one, chopping in time.

const STATION := 312.0     # dónde se pone, junto a su tabla / where he stands, by his board
const STEP := 240.0        # lo que mide cada puesto / the size of each station
const CHOP := 0.5          # lo que tarda cada corte / how long each cut takes
## Quién tira cada puñado de harina y cuándo (0, Kroker; 1, el pinche) / Who throws each handful of flour and when (0, Kroker; 1, the kitchen boy)
const THROWS := [[1, 17.9], [0, 19.2], [1, 20.4], [0, 21.5], [1, 22.5], [0, 23.4], [1, 24.2], [0, 24.5], [0, 25.4], [1, 25.5]]
const FLIGHT := 0.3
const LAST := 102.0        # suena el timbre / the bell rings


func _plan() -> void:
	music = "music_ending_pinche"
	line = "ENDING_PINCHE_LINE"
	length = 112.0
	xf = 1.8
	reveal = 86.0
	reveal_len = 10.0
	reveal_zoom = 0.8
	reveal_at = Vector2(30, 190)
	fading = [1.06, 0.5]
	scenes = [
		["s0", 13.0, 8.0, 300.0, Color(0.92, 0.88, 1.0)],
		["p_home", 28.0, 20.0, 430.0, Color(1.06, 1.0, 0.92)],
		["p_door", 36.4, 28.0, 340.0, Color(0.94, 0.98, 0.98)],
		["p_line", 47.6, 41.0, STATION, Color(0.98, 1.0, 0.98)],
		["p_bus", 53.0, 48.0, 260.0, Color(0.78, 0.78, 0.9)],
		["p_line", 60.4, 57.0, STATION, Color(0.96, 0.98, 0.96)],
		["p_bus", 65.4, 61.0, 260.0, Color(0.76, 0.76, 0.88)],
		["p_line", 71.8, 69.0, STATION, Color(0.94, 0.96, 0.94)],
		["p_bus", 76.4, 73.0, 260.0, Color(0.74, 0.74, 0.86)],
		["p_line", 999.0, 81.0, STATION, Color(0.9, 0.93, 0.92)],
	]
	ages = [
		{"id": "kidpj", "at": -9.0, "stride": 11.0, "pace": 33.0, "lean": 0.02, "droop": 0.21},
		{"id": "cooklet", "at": 14.4, "stride": 12.0, "pace": 36.0, "lean": 0.02, "droop": 0.02},
		{"id": "cook1", "at": 29.2, "stride": 17.0, "pace": 46.0, "lean": 0.03, "droop": 0.08},
		{"id": "cook2", "at": 48.6, "stride": 20.0, "pace": 40.0, "lean": 0.04, "droop": 0.16},
		{"id": "cook3", "at": 61.4, "stride": 20.0, "pace": 40.0, "lean": 0.05, "droop": 0.2},
		{"id": "cook4", "at": 72.8, "stride": 17.0, "pace": 36.0, "lean": 0.07, "droop": 0.22},
		{"id": "cook5", "at": 80.4, "stride": 13.0, "pace": 28.0, "lean": 0.1, "droop": 0.24},
	]
	stops = [[-5.0, 8.4], [17.0, 28.8], [38.4, 46.6], [48.6, 52.0], [54.8, 59.6], [61.4, 64.4], [66.8, 71.0], [73.0, 75.4], [78.6, 999.0]]


## Cuándo está cortando / When he's chopping
func _at_work(now: float) -> float:
	var k := 0.0
	for s: Array in [[38.6, 46.4], [54.9, 59.4], [66.9, 70.8], [78.8, LAST + 0.6]]:
		k = maxf(k, smoothstep(float(s[0]), float(s[0]) + 0.5, now) * (1.0 - smoothstep(float(s[1]) - 0.4, float(s[1]), now)))
	return k


## El cuchillo: la punta no se levanta de la tabla y el mango sube y baja / The knife: the tip never leaves the board and the handle goes up and down
func _knife(now: float) -> float:
	var f := fposmod(now / CHOP, 1.0)
	return smoothstep(0.0, 0.55, f) * (1.0 - smoothstep(0.62, 0.86, f)) * float(_cutting(now / CHOP))


## Los dos primeros golpes de cada tanda son para ir a por la verdura / The first two beats of every batch go into fetching the vegetable
func _cutting(beat: float) -> bool:
	return fposmod(beat, BATCH) >= 2.0


const BOARD := 176.0       # la altura de la tabla / the board's height
const DRAWER := Vector2(-26.0, 66.0)        # el cajón de donde la saca, desde la tabla / the drawer it comes out of, from the board
const BATCH := 9           # cortes que aguanta cada verdura / how many cuts each vegetable lasts


## Por dónde va la verdura: [cuál, cuánto queda (1..0), lo lejos que está la mano, si ya la trae] / Where the vegetable is at: [which, how much is left (1..0), how far the hand is, whether it has it yet]
func _veg(now: float) -> Array:
	var n := minf(now, LAST) / CHOP / BATCH      # con el timbre se para todo / everything stops at the bell
	var beat := (n - floorf(n)) * BATCH
	var got := smoothstep(0.98, 1.16, beat)
	return [int(n) % 3, 1.0 - 0.72 * maxf(0.0, floorf(beat) - 2.0) / (BATCH - 2), _key(beat, [[0.0, 0.0], [1.0, 1.0], [1.95, 0.0], [9.0, 0.0]]), got]


## Cómo tira la harina: coge, echa el brazo atrás, lanza; y cómo encaja la suya / How he throws the flour: scoop, wind up, throw; and how he takes the other's
func _flour(o: Dictionary, me: int, now: float) -> void:
	var arm := Vector2(24.0, 22.0)
	var k := 0.55
	var lean := 0.02
	var nod := 0.0
	var hit := -9.0
	for th: Array in THROWS:
		var d: float = now - float(th[1])
		if int(th[0]) == me:
			if d > -0.55 and d < 0.55:
				k = maxf(k, _key(d, [[-0.55, 0.55], [-0.4, 1.0], [0.25, 1.0], [0.55, 0.55]]))
				arm = Vector2(_key(d, [[-0.55, 24.0], [-0.4, 30.0], [-0.12, -24.0], [0.03, 48.0], [0.2, 40.0], [0.55, 24.0]]), _key(d, [[-0.55, 22.0], [-0.4, 26.0], [-0.12, -20.0], [0.03, -22.0], [0.2, 10.0], [0.55, 22.0]]))
				lean += _key(d, [[-0.45, 0.0], [-0.14, -0.16], [0.05, 0.2], [0.5, 0.0]])
		elif d > FLIGHT and d < FLIGHT + 1.2:
			hit = d - FLIGHT
	if hit > -1.0:                   # le da en toda la cara / it gets him square in the face
		lean += _key(hit, [[0.0, 0.0], [0.09, -0.2], [0.5, -0.06], [1.0, 0.0]])
		nod += _key(hit, [[0.0, 0.0], [0.07, -0.36], [0.35, 0.1], [0.5, -0.06], [0.65, 0.06], [0.9, 0.0]])
	o["torso"] = lean
	o["nod"] = nod + 0.02 * sin(now * 5.0 + me * 2.0)
	o["reach"] = k
	o["reach_to"] = arm
	o["hand"] = "fist" if k > 0.8 and arm.x < 40.0 else "open"
	o["reach2"] = 0.8
	o["reach2_to"] = Vector2(26.0, 24.0) if hit < 0.0 else Vector2(26.0, -22.0)      # se cubre / he covers up
	o["laugh"] = 0.8 if hit > 0.3 or hit < 0.0 else 0.0
	o["stiff"] = 1.7
	o["dazed"] = hit > -0.01 and hit < 0.32


## La harina en el aire y la que se les va quedando encima / The flour in the air, and what keeps building up on them
func _flour_front(ci: CanvasItem) -> void:
	const SPOTS := [[0.55, 0.62], [0.3, 0.8], [0.72, 0.3], [-0.1, 0.9], [0.5, -0.2], [0.8, -0.1], [0.1, 0.5], [-0.5, 0.7], [0.6, 0.9], [-0.3, 0.4], [0.35, 0.1], [-0.7, 0.3]]
	for me in 2:
		var key := "cooklet" if me == 0 else "pal_pinche"
		var who := "cooklet" if me == 0 else "pinche"
		var got := 0
		for th: Array in THROWS:
			if int(th[0]) != me and t > float(th[1]) + FLIGHT:
				got += 1
		if t < 27.6 and LifeRig.heads.has(key):
			for k in mini(got * 3, SPOTS.size()):
				var p := _on_head(key, who, Vector2(SPOTS[k][0], SPOTS[k][1]), Vector2.ZERO)
				for q in 5:
					ci.draw_circle(p + Vector2(sin(q * 2.4 + k) * 3.4, cos(q * 1.9 + k) * 2.4 + _y()), 1.4 + (q + k) % 3 * 0.8, Color(1.0, 0.99, 0.95, 0.9))
	for i in THROWS.size():
		var d := t - float(THROWS[i][1])
		if d < 0.0 or d > 2.4:
			continue
		var k0: bool = int(THROWS[i][0]) == 0
		var from := _hand("cooklet" if k0 else "pal_pinche", Vector2(_hx() + 40.0, 170.0)) if d < 0.05 else (_marks.get("fl%d" % i, Vector2(_hx() + (44.0 if k0 else 58.0), 168.0)) as Vector2)
		if d < 0.05:
			_marks["fl%d" % i] = from
		var to := _on_head("pal_pinche" if k0 else "cooklet", "pinche" if k0 else "cooklet", Vector2(0.85, 0.05), Vector2(_hx() + 60.0, 130.0))
		if d < FLIGHT:                # el puñado, abriéndose / the handful, spreading out
			var f := d / FLIGHT
			for k in 30:
				var lag := clampf(f - (k % 6) * 0.05, 0.0, 1.0)
				var q := from.lerp(to, lag) + Vector2(sin(k * 2.4), cos(k * 1.7)) * (2.0 + 10.0 * f) - Vector2(0, 12.0 * sin(lag * PI))
				ci.draw_circle(q + Vector2(0, _y()), 1.0 + (k % 3) * 0.9, Color(1, 0.99, 0.95))
		else:                         # y la nube al darle / and the cloud when it lands
			var f := (d - FLIGHT) / 2.1
			for k in 22:
				var a := k * 2.399
				var r := (10.0 + (k * 13) % 34) * (1.0 - pow(1.0 - f, 4.0))
				_glow(ci, to.x + cos(a) * r, to.y + sin(a) * r * 0.8 - 8.0 * f, 22.0 + 26.0 * f, 20.0 + 24.0 * f, Color(1, 0.99, 0.95, 0.62 * pow(1.0 - f, 1.6)))
			if f < 0.4:
				for k in 26:
					var a := k * 2.399
					var g := d - FLIGHT
					ci.draw_circle(Vector2(to.x + cos(a) * (40.0 + k * 3.0) * g, to.y + sin(a) * (34.0 + k * 2.0) * g + 120.0 * g * g + _y()), 1.4, Color(1, 0.99, 0.95, 1.0 - f / 0.4))


func _paint_back(ci: CanvasItem, id: String, x: float, i: int) -> void:
	match id:
		"p_home":
			_layer(ci, id, x)
		"p_door":
			_layer(ci, id, x)
		"p_line":
			_layer(ci, id, x)
			var from := -3 if t > reveal else 0
			for k in range(from, 6):      # un reloj por puesto, y todos a la misma hora / a clock per station, all telling the same time
				var cx := k * STEP + 150.0 - fposmod(x, STEP)
				_prop(ci, "p_clock", cx, 92)
				var c := Vector2(cx, 92.0 + _y())
				var h := t * (0.5 if i == scenes.size() - 1 else 1.4)
				ci.draw_line(c, c + Vector2.from_angle(h * TAU - PI * 0.5) * 9.0, Color("15121c"), 1.4)
				ci.draw_line(c, c + Vector2.from_angle(h * TAU / 12.0 - PI * 0.5) * 6.0, Color("15121c"), 2.0)
				_tickets(ci, cx - 116.0, i)
		"p_bus":
			_layer(ci, "p_night", t * 62.0, 1.0)
			_layer(ci, id, x + sin(t * 9.0) * 0.5)


## Las comandas, colgadas de la barra; cada vez hay más / The orders, hanging from the rail; more every time
func _tickets(ci: CanvasItem, px: float, i: int) -> void:
	var n: int = {3: 3, 5: 5, 7: 7}.get(i, 8)
	for k in n:
		var q := px + 6.0 + k * 15.0
		var sway := sin(t * 1.6 + k * 1.1) * 0.8
		ci.draw_rect(Rect2(_r(q + sway) - 0.8, 61.2 + _y(), 12.6, 22.6), Color("15121c"))
		ci.draw_rect(Rect2(_r(q + sway), 62.0 + _y(), 11, 21), Color("f4f0e0") if k % 3 != 1 else Color("f0dc90"))
		for l in 4:
			ci.draw_rect(Rect2(_r(q + sway) + 2.0, 66.0 + l * 3.6 + _y(), 7.0 - (l * 3 + k) % 4, 1.0), Color("6a6458"))


func _paint_crowd(ci: CanvasItem, id: String, x: float, i: int) -> void:
	match id:
		"p_door":              # el chef, a gritos / the chef, shouting
			_person(ci, "forty", 0, 560.0 - x, {"as": "boss", "mv": 0.0, "face": -1.0, "y": 296.0, "size": 1.12, "lean": 0.1 + 0.04 * sin(t * 13.0), "droop": 0.02 + 0.05 * sin(t * 13.0), "reach": 1.0, "reach_to": Vector2(46.0, -14.0 + 7.0 * sin(t * 11.0))})
			_walker(ci, i, "suit", 1, 700.0, 30.0, -66.0, {"as": "waiter_a", "stride": 22.0, "y": 299.0})
			_walker(ci, i, "forty", 2, 860.0, 30.0, -70.0, {"as": "waiter_b", "stride": 22.0, "y": 298.0})
		"p_line":              # camareros que pasan / waiters going by
			if t < reveal:
				for k in 2:
					_walker(ci, i, "suit", (k + i) % 3, STATION + 200.0 - k * 420.0, float(scenes[i][2]), -74.0 if k == 0 else 80.0, {"as": "waiter_a" if k == 0 else "waiter_b", "stride": 24.0, "y": 291.0, "size": 0.94})
		"p_bus":
			_person(ci, "suit", 0, 380.0 - x, {"mv": 0.0, "hold": "phone", "y": 299.0, "at_x": 0.0, "droop": 0.24})
			_person(ci, "old", 2, 180.0 - x, {"mv": 0.0, "y": 299.0, "droop": 0.26})


func _paint_pal(ci: CanvasItem, id: String, _x: float, i: int) -> void:
	match id:
		"p_home":
			var o := {"face": -1.0}
			_flour(o, 1, t)
			o["eyes"] = "_blink" if o["dazed"] else ("_laugh" if t > 16.8 else "")
			_friend_small(ci, "pinche", 104.0, Color(1.06, 1.0, 0.92), o)
		"p_door":
			var a := 1.0 - smoothstep(32.4, 35.4, t)      # él se queda en la puerta / he stays at the door
			if a > 0.0:
				_friend(ci, "pinche", _arrive(i, -84.0) - (_table(_dist, t) - _table(_dist, 31.6)) * float(t > 31.6), Color(0.94, 0.98, 0.98, a), {"mv": _go(t) if t < 31.6 else 0.0, "droop": 0.1 * float(t > 31.6), "flail": 0.6 * smoothstep(32.0, 32.6, t) * (0.7 + 0.3 * sin(t * 8.0))})
		"p_line":
			_layer(ci, "p_counter", _x)
			for k in range(-3 if t > reveal else 0, 5 if t > reveal else 1):
				_on_board(ci, STATION + k * STEP - _x, String(_pose(0, t)["key"]) if k == 0 else "clone%d" % k)
			if t > reveal:     # los demás son él / the others are him
				for k in range(-3, 5):
					if k != 0:
						var o := _pose(0, t)
						o["tint"] = Color(_light(scenes[-1][4]), 1.0)
						for hand: String in ["reach_at", "reach2_at"]:
							if o.has(hand):
								o[hand] = (o[hand] as Vector2) + Vector2(k * STEP, 0)
						o["key"] = "clone%d" % k
						LifeRig.draw(ci, o["id"], (o["at"] as Vector2) + Vector2(k * STEP, 0), o)


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"p_home":              # harina por todas partes / flour everywhere
			_prop(ci, "p_table", 482.0 - x, 230)
			# El montón de harina, que va bajando / The heap of flour, going down
			var heap := 1.0 - 0.6 * smoothstep(17.5, 25.6, t)
			_glow(ci, 482.0 - x, 226.0, 90, 30, Color(1, 1, 0.96, 0.4))
			for k in 60:
				var a := (k * 0.618) - floorf(k * 0.618)
				var q := (a - 0.5) * 2.0
				ci.draw_circle(Vector2(482.0 - x + q * 24.0, 229.0 - fposmod(k * 0.37, 1.0) * 17.0 * heap * (1.0 - q * q) + _y()), 2.6, Color(1.0, 0.99, 0.95).darkened(0.05 * (k % 3)))
			_flour_front(ci)
		"p_line":
			var on := _at_work(t)
			var from := -3 if t > reveal else 0
			var to := 5 if t > reveal else 1
			for s in range(from, to):
				var bx := STATION + s * STEP - x
				if on > 0.1 and _cutting(t / CHOP - 0.8):   # saltan trocitos con cada corte / bits jump with every cut
					var f := fposmod(t / CHOP - 0.8, 1.0) * CHOP
					for k in 7:
						_px(ci, bx + 76.0 + (k - 3) * 3.0 + (k - 3) * 26.0 * f, BOARD - 5.0 - (50.0 + (k * 23) % 40) * f + 260.0 * f * f, 2.6, 2.6, _bit(k))
				for k in 16:   # lo ya cortado / what's been cut already
					_px(ci, bx + 87.0 + (k * 7) % 18, BOARD - 3.0 - ((k * 5) % 4) * 2.3 * (1.0 - absf(((k * 7) % 18) - 9.0) / 12.0), 3.4, 2.8, _bit(k))
			for k in 6:        # vapor / steam
				var f := fposmod(t * 0.3 + k * 0.167, 1.0)
				_glow(ci, 209.0 + 240.0 * (k % 3) - fposmod(x, STEP) + sin(f * 6.0 + k) * 8.0, 150.0 - f * 90.0, 40.0 + 40.0 * f, 40.0 + 30.0 * f, Color(1, 1, 1, 0.16 * sin(f * PI)))
			_dark(ci)
		"p_bus":
			var o := _pose(0, t)      # el asidero / the strap
			var hand: Vector2 = (o["at"] as Vector2) + LifeRig.neck_rest(o["id"], o) + Vector2(58.0, -21.0)
			var top := Vector2(hand.x + 3.0, 44.0 + _y())
			ci.draw_line(top, hand + Vector2(0, -7), Color("15121c"), 4.4)
			ci.draw_line(top, hand + Vector2(0, -7), Color("b8b4a8"), 2.4)
			for k in 3:        # las farolas barren el interior / the street lamps sweep the inside
				var px := fposmod(k * 240.0 - t * 150.0, 760.0) - 80.0
				ci.draw_colored_polygon(PackedVector2Array([Vector2(px, 0), Vector2(px + 46, 0), Vector2(px - 30, 360), Vector2(px - 90, 360)]), Color(1.0, 0.86, 0.56, 0.12))
			ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.04, 0.05, 0.14, 0.3))


func _bit(k: int) -> Color:
	return [Color("e0503a"), Color("5aa048"), Color("f0e6d8"), Color("e8743a")][k % 4]


## La verdura que toca, detrás del cuchillo / The current vegetable, behind the knife
func _on_board(ci: CanvasItem, bx: float, key: String) -> void:
	var v := _veg(t)
	var away := float(v[2]) * _at_work(t)
	if float(v[3]) < 0.02 and _at_work(t) > 0.5:
		return
	var big := Vector2(0.55 + 0.45 * float(v[1]), 0.5 + 0.5 * float(v[1]))
	var at := Vector2(bx + 74.0, BOARD) + DRAWER * away - Vector2(0, 14.0 * sin(minf(away, 0.5) * TAU))
	var held := _hand(key + "2", at - Vector2(0, 22)) + Vector2(3.0, 21.0)      # va en la mano / it's in his hand
	at = at.lerp(held, smoothstep(0.0, 0.3, away))
	ci.draw_set_transform(at + Vector2(0, _y()), -0.2 * away, big / EndingParts.D)
	ci.draw_texture(LifeRig.tex("p_veg%d" % v[0]), EndingParts.AT["p_veg%d" % v[0]])
	ci.draw_set_transform(Vector2.ZERO)


## Se apagan los puestos, desde los extremos hasta él / The stations go dark, from the ends towards him
func _dark(ci: CanvasItem) -> void:
	if t < LAST + 1.4:
		return
	for k in range(-3, 5):
		var d := 4 - absi(k)
		var off := smoothstep(LAST + 1.4 + d * 0.9 * 1.0, LAST + 1.6 + d * 0.9, t) if k != 0 else smoothstep(LAST + 5.8, LAST + 6.0, t)
		ci.draw_rect(Rect2(_hx() + (k - 0.3) * STEP, -200, STEP, 900), Color(0.01, 0.01, 0.03, 0.86 * off))


func _act(o: Dictionary, now: float) -> void:
	if now > 16.2 and now < 28.6:                # guerra de harina / flour fight
		var on_ := smoothstep(16.4, 17.0, now)
		_flour(o, 0, now)
		o["reach"] = float(o["reach"]) * on_
		o["reach2"] = float(o["reach2"]) * on_
		o["shut"] = o["dazed"]
		if not o["dazed"] and now > 16.8:
			o["mouth"] = "laugh"
	var on := _at_work(now)
	var bus := 0.0
	for s: Array in [[48.0, 52.4], [60.8, 64.8], [72.4, 75.8]]:
		bus = maxf(bus, smoothstep(s[0], s[0] + 0.7, now) * (1.0 - smoothstep(s[1], s[1] + 0.8, now)))
	if on > 0.0:
		# La punta se queda en la tabla; la otra mano sujeta / The tip stays on the board; the other hand holds
		var k := _knife(now)
		var x := _left(_scene_at(now)) if scenes[_scene_at(now)][0] == "p_line" else _hx() - STATION
		var turn := 0.05 + 0.27 * k
		var v := _veg(now)
		o["hold"] = ""
		o["reach"] = on
		o["reach_at"] = _at(STATION + 92.0 - x - 36.0 * cos(turn), BOARD - 3.0 - 36.0 * sin(turn) - 2.0 * k)
		o["item"] = "p_knife"
		o["item_fix"] = turn
		o["stiff"] = 2.4
		o["reach2"] = on
		o["reach2_at"] = _at(STATION + 78.0 - x + DRAWER.x * float(v[2]), BOARD - 9.0 - 13.0 * float(v[1]) + DRAWER.y * float(v[2]) - 14.0 * sin(minf(float(v[2]), 0.5) * TAU))
		o["hand2"] = "relax"
		o["torso"] = float(o["lean"]) + 0.09 - 0.025 * k
		o["nod"] = lerpf(float(o["lean"]) * 0.5 + float(o["droop"]), 0.3 - 0.03 * k, on)
	elif bus > 0.0:     # en el autobús, agarrado a la barra / on the bus, holding the rail
		o["reach"] = bus
		o["reach_to"] = Vector2(61.0, -30.0)
		o["at"].x += 2.0 * sin(now * 1.9)
		o["torso"] = float(o["lean"]) + 0.03 * sin(now * 1.9)
		o["nod"] = float(o["droop"]) + 0.08 + 0.05 * sin(now * 1.9 + 0.6)
		o["shut"] = fposmod(now, 2.4) < 1.3
	if now > LAST:                               # suena el timbre: para, y mira el reloj / the bell rings: he stops, and looks at the clock
		o["nod"] = _key(now, [[LAST, 0.3], [LAST + 1.2, 0.3], [LAST + 2.0, -0.1], [LAST + 3.8, -0.1], [LAST + 5.0, 0.32]])
		o["shut"] = now > LAST + 4.8


func _light(c: Color) -> Color:
	return c.lerp(Color(0.12, 0.12, 0.2), smoothstep(LAST + 5.8, LAST + 6.0, t)) if t > LAST else c


func _frame(c: Dictionary) -> void:
	# En la cocina baja un poco, para que se vea la tabla / In the kitchen it dips a little, so the board shows
	var play := smoothstep(15.6, 17.0, t) * (1.0 - smoothstep(27.0, 28.6, t))
	c["at"].y -= 24.0 * _at_work(t) + 8.0 * play
	c["zoom"] -= 0.2 * play


func _noises() -> void:
	for k in THROWS.size():
		_once("throw%d" % k, float(THROWS[k][1]) - 0.04, "throw", -24.0, 1.3)
		_once("puff%d" % k, float(THROWS[k][1]) + FLIGHT, "fluff", -11.0, 0.9 + 0.1 * (k % 3))
	_once("shout", 33.0, "giver_pinche", -24.0, 0.7)
	if _at_work(t) > 0.5 and _cutting(t / CHOP - 0.9) and int(t / CHOP + 0.1) != int((t - get_process_delta_time()) / CHOP + 0.1):
		Audio.play("wood_clack", -21.0 if t < reveal else -17.0, 0.03, 1.25)
	_once("bell", LAST, "bell", -12.0, 0.8)
	for k in 4:
		_once("off%d" % k, LAST + 2.3 + k * 0.9, "ui_click", -16.0, 0.6)
	_once("last", LAST + 5.8, "pan_clang", -18.0, 0.4)
