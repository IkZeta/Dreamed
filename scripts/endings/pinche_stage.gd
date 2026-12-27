class_name PincheStage
extends LifeStage
## Final del pinche: la cocina. De niño hacen un bizcocho y lo ponen todo perdido, y es el mejor día.
## De joven entra a trabajar de ayudante. Y ahí se queda: la misma tabla, el mismo cuchillo, el autobús
## de noche, y otra vez la tabla, cada vez más viejo. La cámara se aleja y no hay final: una fila de
## puestos idénticos, con un Kroker idéntico en cada uno, cortando a la vez.
## The kitchen boy's ending: the kitchen. As a boy they bake a cake and make a mess of everything, and
## it's the best day ever. As a teenager he starts work as a kitchen hand. And there he stays: the same
## board, the same knife, the night bus, and the board again, older each time. The camera pulls away and
## there's no end to it: a row of identical stations, an identical Kroker at each one, chopping in time.

const STATION := 312.0     # dónde se pone, junto a su tabla / where he stands, by his board
const STEP := 240.0        # lo que mide cada puesto / the size of each station
const CHOP := 0.5          # lo que tarda cada corte / how long each cut takes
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


## El cuchillo: arriba despacio, abajo de golpe / The knife: slowly up, sharply down
func _knife(now: float) -> float:
	var f := fposmod(now / CHOP, 1.0)
	return smoothstep(0.0, 0.7, f) * (1.0 - smoothstep(0.78, 0.92, f))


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
			_person(ci, "forty", 0, 560.0 - x, {"mv": 0.0, "face": -1.0, "y": 296.0, "size": 1.12, "lean": 0.1 + 0.04 * sin(t * 13.0), "droop": 0.02 + 0.05 * sin(t * 13.0), "reach": 1.0, "reach_to": Vector2(46.0, -14.0 + 7.0 * sin(t * 11.0))})
			_walker(ci, i, "suit", 1, 700.0, 30.0, -66.0, {"stride": 22.0, "y": 299.0})
			_walker(ci, i, "forty", 2, 860.0, 30.0, -70.0, {"stride": 22.0, "y": 298.0})
		"p_line":              # camareros que pasan / waiters going by
			if t < reveal:
				for k in 2:
					_walker(ci, i, "suit", (k + i) % 3, STATION + 200.0 - k * 420.0, float(scenes[i][2]), -74.0 if k == 0 else 80.0, {"stride": 24.0, "y": 294.0, "size": 0.94})
		"p_bus":
			_person(ci, "suit", 0, 380.0 - x, {"mv": 0.0, "hold": "phone", "y": 299.0, "at_x": 0.0, "droop": 0.24})
			_person(ci, "old", 2, 180.0 - x, {"mv": 0.0, "y": 299.0, "droop": 0.26})


func _paint_pal(ci: CanvasItem, id: String, _x: float, i: int) -> void:
	match id:
		"p_home":
			var toss := maxf(0.0, sin(t * 3.1))
			_friend_small(ci, "pinche", 106.0, Color(1.06, 1.0, 0.92), {"face": -1.0, "droop": 0.04 - 0.1 * toss, "y": GY - 3.0 * toss, "reach": 0.8, "reach_to": Vector2(26.0, 4.0 - 26.0 * toss)})
		"p_door":
			var a := 1.0 - smoothstep(32.4, 35.4, t)      # él se queda en la puerta / he stays at the door
			if a > 0.0:
				_friend(ci, "pinche", _arrive(i, -84.0) - (_table(_dist, t) - _table(_dist, 31.6)) * float(t > 31.6), Color(0.94, 0.98, 0.98, a), {"mv": _go(t) if t < 31.6 else 0.0, "droop": 0.1 * float(t > 31.6), "flail": 0.6 * smoothstep(32.0, 32.6, t) * (0.7 + 0.3 * sin(t * 8.0))})
		"p_line":
			if t > reveal:     # los demás son él / the others are him
				for k in range(-3, 5):
					if k != 0:
						var o := _pose(0, t)
						o["tint"] = Color(_light(scenes[-1][4]), 1.0)
						LifeRig.draw(ci, o["id"], (o["at"] as Vector2) + Vector2(k * STEP, 0), o)


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"p_home":              # harina por todas partes / flour everywhere
			_prop(ci, "p_table", 482.0 - x, 230)
			if t > 24.8:
				var up := 1.0 + 0.12 * _key(t, [[24.8, 0.0], [24.95, 1.0], [25.2, 0.0]])
				_prop(ci, "p_cake", 482.0 - x, 228, Color.WHITE, Vector2(0.78 * (2.0 - up), 0.78 * up))
			else:
				_prop(ci, "p_bowl", 474.0 - x, 220)
			for k in 34:
				var f := fposmod(t * (0.34 + 0.05 * (k % 4)) + k * 0.31, 1.0)
				var a := -PI * (0.15 + 0.7 * fposmod(k * 0.37, 1.0))
				_px(ci, 482.0 - x + cos(a) * f * 90.0, 204.0 + sin(a) * f * 80.0 + f * f * 60.0, 1.6, 1.6, Color(1, 1, 1, 0.9 * (1.0 - f)))
			for k in 5:
				var f := fposmod(t * 0.5 + k * 0.2, 1.0)
				_glow(ci, 482.0 - x + sin(k * 2.2) * 40.0 * f, 204.0 - f * 50.0, 50.0 + 60.0 * f, 34.0 + 30.0 * f, Color(1, 1, 1, 0.34 * (1.0 - f)))
		"p_line":
			var on := _at_work(t)
			var from := -3 if t > reveal else 0
			var to := 5 if t > reveal else 1
			for s in range(from, to):
				var bx := STATION + 58.0 + s * STEP - x
				if on > 0.1:   # lo que corta sale volando / what he's cutting flies off
					var f := fposmod(t / CHOP + 0.1, 1.0)
					for k in 5:
						_px(ci, bx + 4.0 + k * 3.0 + f * (6.0 + k * 5.0), 174.0 - (20.0 + k * 5.0) * f + 46.0 * f * f, 3, 3, Color("e8743a") if k % 2 == 0 else Color("6ab050"))
				for k in 9:    # el montón / the pile
					_px(ci, bx + 16.0 + (k * 5) % 22, 175.0 - (k % 3) * 2.6, 3.4, 2.6, Color("e8743a") if k % 3 == 0 else (Color("6ab050") if k % 3 == 1 else Color("f0e0c0")))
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


## Se apagan los puestos, desde los extremos hasta él / The stations go dark, from the ends towards him
func _dark(ci: CanvasItem) -> void:
	if t < LAST + 1.4:
		return
	for k in range(-3, 5):
		var d := 4 - absi(k)
		var off := smoothstep(LAST + 1.4 + d * 0.9 * 1.0, LAST + 1.6 + d * 0.9, t) if k != 0 else smoothstep(LAST + 5.8, LAST + 6.0, t)
		ci.draw_rect(Rect2(_hx() + (k - 0.3) * STEP, -200, STEP, 900), Color(0.01, 0.01, 0.03, 0.86 * off))


func _act(o: Dictionary, now: float) -> void:
	if now > 16.4 and now < 26.0:                # bate la masa / he whisks the batter
		var k := _key(now, [[16.6, 0.0], [17.4, 1.0], [24.4, 1.0], [25.2, 0.0]])
		o["reach"] = k
		o["reach_to"] = Vector2(42.0 + 5.0 * cos(now * 12.0), -17.0 + 3.0 * sin(now * 12.0))
		if now < 24.8:
			o["item"] = "p_whisk"
			o["stiff"] = 2.0
			o["item_fix"] = 0.2 * sin(now * 12.0)
		o["nod"] = 0.06 + 0.04 * sin(now * 6.0) if now < 24.4 else -0.08
	var on := _at_work(now)
	var bus := 0.0
	for s: Array in [[48.0, 52.4], [60.8, 64.8], [72.4, 75.8]]:
		bus = maxf(bus, smoothstep(s[0], s[0] + 0.7, now) * (1.0 - smoothstep(s[1], s[1] + 0.8, now)))
	if on > 0.0:
		var k := _knife(now)
		o["hold"] = ""
		o["reach"] = on
		# La hoja cae sobre la tabla, mida él lo que mida / The blade lands on the board, however tall he is
		var sho: float = (o["at"] as Vector2).y - _y() + LifeRig.neck_rest(o["id"], o).y + 8.0
		o["reach_to"] = Vector2(50.0, clampf(173.0 - sho, -24.0, 26.0) - 13.0 * k)
		o["item"] = "p_knife"
		o["item_fix"] = -0.4 * k
		o["stiff"] = 2.4
		o["torso"] = float(o["lean"]) + 0.06 - 0.03 * k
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
	c["at"].y -= 24.0 * maxf(_at_work(t), smoothstep(16.0, 17.4, t) * (1.0 - smoothstep(25.0, 26.4, t)))


func _noises() -> void:
	for k in 9:
		_once("whisk%d" % k, 17.4 + k * 0.8, "fluff", -24.0, 1.6)
	_once("cake", 24.8, "chime", -18.0, 1.1)
	_once("shout", 33.0, "giver_pinche", -24.0, 0.7)
	if _at_work(t) > 0.5 and int(t / CHOP + 0.1) != int((t - get_process_delta_time()) / CHOP + 0.1):
		Audio.play("wood_clack", -21.0 if t < reveal else -17.0, 0.03, 1.25)
	_once("bell", LAST, "bell", -12.0, 0.8)
	for k in 4:
		_once("off%d" % k, LAST + 2.3 + k * 0.9, "ui_click", -16.0, 0.6)
	_once("last", LAST + 5.8, "pan_clang", -18.0, 0.4)
