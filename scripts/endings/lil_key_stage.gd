class_name LilKeyStage
extends LifeStage
## Final de Lil Key: la música. De niño y de joven, el barrio y el radiocasete; el estudio, el primer
## tema; el escenario, miles de manos. Luego las fiestas, que ya no se acaban, y el camerino: en el
## espejo todavía sale el chaval de los cascos. Cuando la cámara se aleja, canta para una sala vacía;
## Lil Key es el único en su butaca, y también se va.
## Lil Key's ending: music. As a boy and a teenager, the neighbourhood and the boombox; the studio, the
## first track; the stage, thousands of hands. Then the parties, which never end any more, and the
## dressing room: the kid with the headphones is still there in the mirror. When the camera pulls away he's
## singing to an empty venue; Lil Key is the only one in his seat, and he leaves too.

const BEAT := 60.0 / 90.0      # el pulso de la canción / the song's pulse
const MIRROR := Rect2(374, 38, 272, 146)
const SING := [32.4, 40.6]
const SHOW := [47.0, 57.4]
const CROON := 86.4


func _plan() -> void:
	music = "music_ending_lilkey"
	line = "ENDING_LILKEY_LINE"
	length = 110.0
	reveal = 90.7
	reveal_len = 9.0
	reveal_zoom = 1.0
	reveal_at = Vector2(136, 186)
	fading = [1.05, 0.62]
	scenes = [
		["s0", 13.0, 8.0, 300.0, Color(0.92, 0.88, 1.0)],
		["l_court", 29.0, 13.0, 60.0, Color(1.04, 0.94, 0.86)],
		["l_studio", 43.4, 36.0, 470.0, Color(0.92, 0.82, 0.86)],
		["l_stage", 58.4, 52.0, 300.0, Color(0.96, 0.9, 1.1)],
		["l_party", 71.0, 64.0, 520.0, Color(0.9, 0.66, 1.0)],
		["l_dressing", 83.6, 77.0, 486.0, Color(0.92, 0.84, 0.78)],
		["l_hall", 999.0, CROON, 356.0, Color(0.9, 0.86, 0.9)],
	]
	ages = [
		{"id": "kidpj", "at": -9.0, "stride": 11.0, "pace": 33.0, "lean": 0.02, "droop": 0.21},
		{"id": "kidsmile", "at": 14.6, "stride": 11.5, "pace": 35.0, "lean": 0.0, "droop": 0.04, "hold": "strap"},
		{"id": "mc", "at": 25.0, "stride": 17.0, "pace": 46.0, "lean": 0.02, "droop": 0.04, "hold": "pocket"},
		{"id": "star", "at": 45.4, "stride": 20.0, "pace": 50.0, "lean": 0.0, "droop": 0.0},
		{"id": "fallen", "at": 71.8, "stride": 16.0, "pace": 36.0, "lean": 0.06, "droop": 0.2},
		{"id": "crooner", "at": 85.4, "stride": 13.0, "pace": 30.0, "lean": 0.06, "droop": 0.18},
	]
	stops = [[-5.0, 8.4], [SING[0], 43.8], [SHOW[0], SHOW[1]], [74.6, 84.4], [CROON, 999.0]]


## Qué boca pone al cantar: abre y cierra por sílabas, con respiros / Which mouth he makes when singing: it opens and shuts by syllable, with breaths
func _sing(now: float, slow := 1.0) -> String:
	var f := now / BEAT / slow
	if fposmod(f, 8.0) > 7.0:
		return ""
	var syl := sin(f * PI * 2.0) + 0.6 * sin(f * PI * 3.0 + 1.0)
	return "sing" if syl > 0.35 else ("ooh" if syl > -0.5 else "")


## Cabecea al ritmo / He nods along to the beat
func _groove(now: float) -> float:
	return pow(absf(sin(now / BEAT * PI)), 2.0)


func _paint_back(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"l_court":
			_layer(ci, id, x)
		"l_studio":
			_layer(ci, id, x)
			var rec := t > SING[0] and t < SING[1]
			if rec and fposmod(t, 1.0) < 0.7:
				_px(ci, 846.0 - x, 65, 58, 16, Color("ff4a4a"))
			for k in 18:           # los niveles de la mesa / the desk's levels
				var h := (4.0 + 22.0 * absf(sin(t * (5.0 + k % 5) + k * 1.7))) * (1.0 if rec else 0.25)
				_px(ci, 540.0 + k * 7.2 - x, 126.0 - h, 5, h, Color("5ac080") if h < 14.0 else (Color("f0c040") if h < 20.0 else Color("e85a4a")))
			_glow(ci, 875.0 - x, 74, 110, 60, Color(1.0, 0.3, 0.3, 0.4 if rec else 0.0))
		"l_stage":
			_led_wall(ci, x)
		"l_party":
			_layer(ci, id, x)
			for k in 6:            # focos de colores / coloured spots
				var a := sin(t * (0.9 + k * 0.17) + k * 1.9) * 0.7
				var c := Color.from_hsv(fposmod(t * 0.12 + k * 0.19, 1.0), 0.75, 1.0, 0.16)
				var top := Vector2(40.0 + k * 110.0, 20.0 + _y())
				ci.draw_colored_polygon(PackedVector2Array([top, top + Vector2(sin(a - 0.12), cos(a - 0.12)) * 330.0, top + Vector2(sin(a + 0.12), cos(a + 0.12)) * 330.0]), c)
			for k in 26:           # la bola de espejos / the mirror ball
				var a := t * 0.5 + k * 2.4
				_px(ci, _hx() + cos(a) * 220.0 * (0.3 + 0.7 * fposmod(k * 0.37, 1.0)), 120.0 + sin(a * 1.3 + k) * 70.0, 4, 3, Color(1, 1, 1, 0.3))
		"l_dressing":
			_layer(ci, id, x)
			_mirror(ci, x)
		"l_hall":
			_layer(ci, id, x, 1.0, false)
			for k in 14:
				if k == 3 or t < 0.0:
					continue
				_prop(ci, "l_seat", 520.0 + k * 50.0 - x, 344, Color(0.62, 0.58, 0.68))
			# El único que ha venido / The only one who came
			var gone := smoothstep(101.4, 104.2, t)
			_prop(ci, "l_seat", 670.0 - x, 344, Color(0.62, 0.58, 0.68))
			if gone < 1.0:
				LifeRig.draw(ci, "lilkey", Vector2(664.0 - x, 346.0 + _y()), {"face": -1.0, "sit": 1.0, "mv": 0.0, "seat": 46.0, "torso": -0.04, "nod": -0.02 + 0.06 * _groove(t), "t": t, "tint": Color(0.7, 0.66, 0.78, 1.0 - gone)})


## La pantalla gigante del concierto / The concert's giant screen
func _led_wall(ci: CanvasItem, x: float) -> void:
	ci.draw_rect(Rect2(Vector2(-200, -200), size + Vector2(400, 400)), Color("0c0820"))
	var hue := fposmod(t * 0.05 + 0.75, 1.0)
	for k in 46:
		var h := 34.0 + 120.0 * absf(sin(t * (2.2 + (k % 7) * 0.5) + k * 0.7)) * (0.5 + 0.5 * _groove(t))
		var px := fposmod(k * 15.0 - x * 0.4, 690.0) - 30.0
		for j in int(h / 7.0):
			_px(ci, px, 184.0 - j * 7.0, 11, 5, Color.from_hsv(fposmod(hue + j * 0.018, 1.0), 0.7, 0.95, 0.75))
	for k in 5:                # anillos que se abren / opening rings
		var f := fposmod(t * 0.6 + k * 0.2, 1.0)
		ci.draw_arc(Vector2(_hx() + 90.0, 116.0 + _y()), f * 190.0, 0.0, TAU, 40, Color(1.0, 0.85, 1.0, 0.5 * (1.0 - f)), 3.0)
	for k in 7:                # focos / spotlights
		var a := sin(t * (0.8 + k * 0.13) + k * 1.3) * 0.6
		var top := Vector2(k * 108.0 - 10.0, 34.0 + _y())
		ci.draw_polygon(PackedVector2Array([top, top + Vector2(sin(a - 0.1), cos(a - 0.1)) * 320.0, top + Vector2(sin(a + 0.1), cos(a + 0.1)) * 320.0]), PackedColorArray([Color(1, 0.95, 1, 0.5), Color(1, 0.8, 1, 0.0), Color(1, 0.8, 1, 0.0)]))
	_glow(ci, _hx() + 4.0, 130, 260, 260, Color(1, 0.9, 1, 0.34))


## En el espejo sale el de antes, con sus cascos y su sonrisa; las bombillas se van fundiendo
## The mirror shows who he used to be, with his headphones and his smile; the bulbs burn out one by one
func _mirror(ci: CanvasItem, x: float) -> void:
	var m := Rect2(MIRROR.position + Vector2(-x, _y()), MIRROR.size)
	ci.draw_rect(m, Color("39404c"))
	ci.draw_rect(Rect2(m.position, Vector2(m.size.x, 60)), Color("454d5c"))
	var a := smoothstep(74.4, 76.0, t) * (1.0 - smoothstep(80.4, 81.6, t))
	var px := m.position.x + 104.0 + 16.0
	if px > 30.0 and px < size.x:
		for young in [false, true]:
			var o := {"mv": 0.0, "t": t, "size": 0.86, "lean": 0.02, "tint": Color(0.78, 0.86, 0.96, a if young else 0.9 * (1.0 - a)), "droop": -0.02 + 0.05 * _groove(t) if young else 0.2}
			if o["tint"].a > 0.01:
				LifeRig.draw(ci, "mc" if young else "fallen", Vector2(px + 66.0, 286.0 + _y()), o)
	for k in 3:
		ci.draw_line(m.position + Vector2(30 + k * 90, 90), m.position + Vector2(80 + k * 90, 14), Color(1, 1, 1, 0.12), 4.0 - k)
	# Lo que se sale del espejo, tapado por el tocador y su marco / What falls outside the mirror, covered by the frame and the table
	ci.draw_texture_rect_region(LifeRig.tex("l_dressing"), Rect2(_r(330.0 - x), 184.0 + _y(), 370, 86), Rect2(330 * Z, (184 - 20) * Z, 370 * Z, 86 * Z))
	for k in 18:               # bombillas del marco / the frame's bulbs
		var p := Vector2(367.0 + (k % 9) * 35.8, 31.0) if k < 9 else (Vector2(367.0, 54.0 + (k - 9) * 27.0) if k < 13 else Vector2(653.0, 54.0 + (k - 13) * 27.0))
		var on := t < 75.0 + (k * 7 % 18) * 0.42 or (k == 4 and fposmod(t * 5.0, 1.0) < 0.6)
		ci.draw_circle(p + Vector2(-x, _y()), 4.6, Color("15121c"))
		ci.draw_circle(p + Vector2(-x, _y()), 3.6, Color("fff0c0") if on else Color("5a5650"))
		if on:
			_glow(ci, p.x - x, p.y, 44, 44, Color(1.0, 0.86, 0.6, 0.5))


func _paint_crowd(ci: CanvasItem, id: String, x: float, i: int) -> void:
	match id:
		"l_court":             # bailan en la calle / they dance in the street
			for g: Array in [[330.0, "kid", 0], [382.0, "kid", 2], [690.0, "teen", 1], [748.0, "teen", 2], [800.0, "teen", 0]]:
				var a := sin(t / BEAT * PI + float(g[0]))
				_person(ci, g[1], g[2], float(g[0]) - x, {"mv": 0.0, "face": 1.0 if int(g[2]) % 2 == 0 else -1.0, "y": 296.0 - 4.0 * absf(a), "flail": 0.4 + 0.4 * a, "size": 0.94, "droop": -0.06})
		"l_studio":
			_person(ci, "suit", 0, 606.0 - x, {"mv": 0.0, "y": 262.0, "size": 0.8, "droop": 0.1 * _groove(t), "lean": 0.05})
			ci.draw_texture_rect_region(LifeRig.tex("l_studio"), Rect2(_r(470.0 - x), 128.0 + _y(), 270, 140), Rect2(470 * Z, 108 * Z, 270 * Z, 140 * Z))
		"l_party":
			for k in 9:
				var a := sin(t / BEAT * PI + k * 1.1)
				_person(ci, ["suit", "forty", "teen"][k % 3], k % 3, k * 96.0 + 40.0 - fposmod(x - 200.0, 900.0) + 260.0, {"mv": 0.0, "face": 1.0 if k % 2 == 0 else -1.0, "y": 300.0 - 6.0 * absf(a), "flail": 0.55 + 0.45 * a, "lean": 0.1 * a, "droop": -0.05, "size": 0.97})
		"l_hall":              # y la que barre / and the one sweeping up
			var s := sin(t * 2.2)
			_person(ci, "forty", 2, 900.0 - (t - 86.0) * 4.0 - x, {"mv": 0.0, "face": -1.0, "y": 350.0, "size": 0.72, "lean": 0.12 + 0.04 * s, "droop": 0.2, "reach": 0.9, "reach_to": Vector2(24.0, 34.0), "item": "l_broom", "item_fix": 0.3 + 0.14 * s})


func _paint_pal(ci: CanvasItem, id: String, x: float, i: int) -> void:
	var g := {"droop": -0.03 + 0.1 * _groove(t)}
	match id:
		"l_court":
			for k in 5:        # notas en el aire / notes in the air
				var f := fposmod(t * 0.32 + k * 0.2, 1.0)
				_spin(ci, "l_note", _hx() + 132.0 - f * 16.0 + sin(f * 9.0 + k) * 8.0, 190.0 - f * 96.0, sin(f * 7.0 + k) * 0.3, Color(1, 1, 1, 0.85 * sin(f * PI)), 0.8 + 0.3 * (k % 2))
			var grow := smoothstep(22.6, 25.0, t)
			if grow < 1.0:
				_friend_small(ci, "lilkey", 90.0, Color(1.04, 0.94, 0.86, 1.0 - grow), g)
			if grow > 0.0:
				_friend(ci, "lilkey", 90.0, Color(1.04, 0.94, 0.86, grow), g)
		"l_studio":
			var on := smoothstep(SING[0] + 0.6, SING[0] + 1.4, t) * (1.0 - smoothstep(SING[1] - 0.4, SING[1] + 0.4, t))
			var clap := 1.0 - _groove(t + BEAT * 0.5)      # palmas a contratiempo / off-beat claps
			g.merge({"reach": on, "reach_to": Vector2(30.0, 12.0 + 13.0 * clap), "reach2": on, "reach2_to": Vector2(27.0, 8.0 - 13.0 * clap), "hand": "open", "hand2": "open", "wrist": -0.9, "wrist2": -0.9, "stiff": 1.6, "crouch": 2.0 * _groove(t)})
			if fposmod(t, 5.0) > 3.4:
				g["eyes"] = "_laugh"
			_friend(ci, "lilkey", _arrive(i, -88.0), Color(0.92, 0.82, 0.86), g)
		"l_party":             # lo ve todo doble; los dobles, por detrás / he's seeing double; the doubles, behind him
			var o := _pose(0, t)
			var s := sin(t * 1.7) * 9.0
			for d: float in [-1.0, 1.0]:
				o["tint"] = Color(1.0, 0.6, 0.9, 0.4) if d < 0.0 else Color(0.6, 0.9, 1.0, 0.4)
				LifeRig.draw(ci, o["id"], (o["at"] as Vector2) + Vector2(d * (13.0 + s), sin(t * 2.3) * 3.0), o)
		"l_hall":
			# Un solo foco / A single spotlight
			var off := smoothstep(length - 4.4, length - 4.2, t)
			var at := Vector2(356.0 - x, 0)
			ci.draw_polygon(PackedVector2Array([Vector2(at.x + 70, -120 + _y()), Vector2(at.x + 84, -120 + _y()), Vector2(at.x + 58, 304 + _y()), Vector2(at.x - 54, 304 + _y())]), PackedColorArray([Color(1, 0.95, 0.8, 0.5 * (1.0 - off)), Color(1, 0.95, 0.8, 0.5 * (1.0 - off)), Color(1, 0.95, 0.8, 0.08 * (1.0 - off)), Color(1, 0.95, 0.8, 0.08 * (1.0 - off))]))
		"l_stage":             # le deja el sitio / he leaves him the spot
			var out := smoothstep(49.0, 52.0, t)
			if out < 1.0:
				g.merge({"reach": 1.0, "reach_to": Vector2(48.0, -8.0 + 3.0 * sin(t * 9.0)), "hand": "open", "eyes": "_laugh"} if t > 47.4 and t < 48.9 else {})      # una palmada en la espalda, y se aparta / a pat on the back, and he steps aside
				_friend(ci, "lilkey", -88.0 - 80.0 * out, Color(0.96, 0.9, 1.1), g)


func _paint_front(ci: CanvasItem, id: String, x: float, _i: int) -> void:
	match id:
		"l_court":
			_glow(ci, 560.0 - x, 110, 420, 260, Color(1.0, 0.8, 0.5, 0.16))
		"l_studio":
			var px := 470.0 + 74.0 - x
			_prop(ci, "l_stand", px, 150)
			if t > SING[0] + 0.6 and t < SING[1]:
				for k in 6:
					var f := fposmod(t * 0.5 + k * 0.167, 1.0)
					_spin(ci, "l_note", px + 6.0 + f * 80.0, 146.0 - f * 60.0 + sin(f * 8.0 + k) * 8.0, sin(f * 7.0 + k) * 0.3, Color(1.0, 0.9, 0.6, 0.9 * sin(f * PI)), 0.9)
		"l_stage":
			_confetti(ci, x, 110, smoothstep(49.0, 50.5, t))
			for k in 22:       # las manos del público / the audience's hands
				var a := sin(t / BEAT * PI + k * 0.4)
				var px := fposmod(k * 33.0 - x * 1.4, 720.0) - 40.0
				var h := 30.0 + (k * 17) % 26 + 9.0 * absf(a)
				var c := Color(0.05, 0.03, 0.1)
				ci.draw_circle(Vector2(px, 184.0 + (k * 7) % 9 + _y()), 15.0, c)
				if k % 3 != 0:
					ci.draw_line(Vector2(px + 12, 196 + _y()), Vector2(px + 16.0 + 5.0 * a, 186.0 - h + _y()), c, 7.0)
					ci.draw_circle(Vector2(px + 16.0 + 5.0 * a, 184.0 - h + _y()), 5.0, c)
				if k % 4 == 1: # mecheros / lighters
					_px(ci, px + 15.0 + 5.0 * a, 174.0 - h, 2.4, 5, Color("ffd870"))
					_glow(ci, px + 16.0 + 5.0 * a, 174.0 - h, 34, 34, Color(1.0, 0.8, 0.4, 0.5))
		"l_party":
			ci.draw_rect(Rect2(Vector2.ZERO, size), Color.from_hsv(fposmod(t * 0.14, 1.0), 0.7, 1.0, 0.1 + 0.08 * _groove(t)))
		"l_dressing":
			ci.draw_rect(Rect2(Vector2.ZERO, size), Color(0.03, 0.02, 0.07, 0.42 * smoothstep(75.0, 82.0, t)))
		"l_hall":
			var off := smoothstep(length - 4.4, length - 4.2, t)
			var at := Vector2(356.0 - x, 0)
			_glow(ci, at.x + 2, 304, 150, 26, Color(1, 0.94, 0.8, 0.5 * (1.0 - off)))
			ci.draw_rect(Rect2(Vector2(-300, -300), size + Vector2(600, 600)), Color(0, 0, 0.02, 0.8 * off))
			_prop(ci, "l_vint", 356.0 + 60.0 - x, 154, Color(0.8, 0.78, 0.84).lerp(Color(0.2, 0.2, 0.26), off))


func _act(o: Dictionary, now: float) -> void:
	if now > 13.5 and now < 45.0:
		o["droop"] = float(o["droop"]) + 0.09 * _groove(now) * smoothstep(13.5, 15.0, now)
	if now > SING[0] and now < SING[1]:          # canta con ganas / he sings his heart out
		o["hold"] = ""
		o["nod"] = -0.06 + 0.1 * _groove(now)
		o["torso"] = 0.05 + 0.03 * sin(now / BEAT * PI * 0.5)
		# Una mano al casco y la otra marcando lo que canta / One hand on the headphone and the other marking what he sings
		var k := _key(now, [[SING[0], 0.0], [SING[0] + 0.7, 1.0], [SING[1] - 0.6, 1.0], [SING[1] + 0.2, 0.0]])
		o["reach"] = k
		o["reach_at"] = _on_head("mc", "mc", Vector2(-0.08, -0.34), Vector2(_hx() + 2.0, 140.0)) + Vector2(0, _y())
		o["hand"] = "open"
		o["reach2"] = k
		o["reach2_to"] = Vector2(40.0 + 5.0 * sin(now / BEAT * PI), 2.0 - 20.0 * _groove(now + 0.1))
		o["hand2"] = "open"
		o["wrist2"] = -0.5 + 0.5 * _groove(now)
		o["at"].x += 3.0 * sin(now / BEAT * PI * 0.5)
		o["crouch"] = 3.5 * _groove(now)
		if _sing(now) != "" and now > SING[0] + 0.6 and now < SING[1] - 0.3:
			o["mouth"] = _sing(now)
		o["torso"] = 0.04 + 0.05 * sin(now / BEAT * PI * 0.5)
	elif now > SHOW[0] and now < SHOW[1]:
		var k := _key(now, [[SHOW[0], 0.0], [SHOW[0] + 0.7, 1.0], [SHOW[1] - 0.8, 1.0], [SHOW[1], 0.0]])
		o["reach"] = k
		o["reach_to"] = Vector2(38.0, -24.0)
		o["item"] = "l_mic"
		o["item_fix"] = 0.5
		o["torso"] = -0.05 + 0.07 * sin(now / BEAT * PI * 0.5)
		o["nod"] = -0.12 + 0.12 * _groove(now)
		o["at"].y -= 4.0 * _groove(now) * k
		o["reach2"] = k          # con la otra pide palmas / with the other he asks for claps
		o["reach2_to"] = Vector2(34.0 + 6.0 * sin(now / BEAT * PI), -30.0 - 16.0 * _groove(now))
		o["hand2"] = "open"
		if _sing(now) != "" and k > 0.9:
			o["mouth"] = _sing(now)
	elif now > 57.8 and now < 72.0:              # se tambalea / he staggers
		var k := smoothstep(58.6, 62.0, now)
		o["torso"] = float(o["lean"]) + 0.09 * sin(now * 1.7) * k
		o["nod"] = 0.1 + 0.14 * sin(now * 1.7 + 0.8) * k + 0.1 * smoothstep(68.0, 71.0, now)
		o["at"].x += 7.0 * sin(now * 1.1) * k
	elif now > 74.4 and now < 82.0:              # se mira / he looks at himself
		o["nod"] = _key(now, [[74.4, 0.23], [75.6, 0.0], [79.6, 0.0], [81.0, 0.34], [82.0, 0.23]])
		o["shut"] = now > 80.6 and now < 81.6
	elif now > CROON - 0.4:                      # la última, a media voz / the last one, half-voiced
		var up: float = o["lean"]
		o["reach"] = _key(now, [[CROON, 0.0], [CROON + 1.4, 1.0], [length - 5.4, 1.0], [length - 4.4, 0.0]])
		o["reach_to"] = Vector2(43.0, 26.0 - 3.0 * sin(now * 1.1))      # agarrado al pie del micro / holding the mic stand
		o["hand"] = "fist"
		if now > CROON + 1.6 and now < 104.0 and _sing(now, 2.0) != "":
			o["mouth"] = _sing(now, 2.0)
		o["torso"] = up + 0.025 * sin(now * 1.1)
		o["nod"] = _key(now, [[CROON, 0.2], [CROON + 1.6, 0.0], [104.4, 0.0], [106.0, 0.34]]) + 0.03 * sin(now * 1.1)
		o["shut"] = fposmod(now, 5.0) > 2.6 or now > 105.4


func _light(c: Color) -> Color:
	if t > 57.6 and t < 72.4:
		c = c.lerp(Color.from_hsv(fposmod(t * 0.14, 1.0), 0.5, 1.0), 0.4 * smoothstep(57.6, 59.0, t) * (1.0 - smoothstep(70.6, 72.4, t)))
	if t > length - 4.4:
		c = c.lerp(Color(0.16, 0.16, 0.24), smoothstep(length - 4.4, length - 4.2, t))
	return c


func _frame(c: Dictionary) -> void:
	if t > 57.0 and t < 73.0:
		var k := smoothstep(58.6, 62.0, t) * (1.0 - smoothstep(70.0, 73.0, t))
		c["at"] = (c["at"] as Vector2) + Vector2(sin(t * 0.9) * 12.0, sin(t * 1.3) * 5.0) * k
	var k3 := smoothstep(73.6, 76.0, t) * (1.0 - smoothstep(81.4, 83.4, t))
	c["at"].x = lerpf(c["at"].x, size.x * 0.3, k3)
	c["zoom"] -= 0.4 * k3
	c["at"].y += 14.0 * k3


func _noises() -> void:
	_once("rec", SING[0] - 0.6, "ui_click", -14.0, 0.8)
	for k in 3:
		_once("roar%d" % k, 46.6 + k * 3.6, "stampede", -22.0, 1.4)
	_once("glass", 63.0, "plate_break", -20.0, 1.2)
	_once("bulb1", 77.0, "ui_click", -16.0, 1.6)
	_once("bulb2", 79.6, "ui_click", -16.0, 1.4)
	for k in 5:
		_once("clap%d" % k, 99.6 + k * 0.36, "snap", -20.0 - k, 0.7)
	_once("off", length - 4.4, "pan_clang", -14.0, 0.4)
