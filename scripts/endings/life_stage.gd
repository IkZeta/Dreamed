class_name LifeStage
extends Control
## Motor de los finales: una vida entera en primer plano, de medio torso para arriba, a baja
## resolución. Kroker anda y el mundo se funde a su alrededor; él se funde de una edad a la siguiente
## sin perder el paso. Cada final hereda de aquí y pone su guion (_plan), sus decorados (_paint_*), lo
## que él hace (_act) y cómo se aleja la cámara al acabar.
## Todo es función del tiempo (t): se puede saltar a cualquier punto. Encima, LifeRig le da inercia.
## The endings' engine: a whole life in close-up, from mid torso up, at low resolution. Kroker walks
## and the world dissolves around him; he dissolves from one age into the next without breaking step.
## Each ending inherits from here and supplies its script (_plan), its sets (_paint_*), what he does
## (_act) and how the camera pulls away at the end.
## Everything is a function of time (t): it can jump to any point. On top, LifeRig adds inertia.

const GY := 304.0          # línea de los pies / the feet line
const Z := 2.5             # lo cerca que va el plano; igual que EndingParts.D, así el dibujo sale nítido / how close the shot is; same as EndingParts.D, so the art stays crisp
const HZ := 60.0
const BED := 134.0         # origen de la cama del niño en su cuarto / the boy's bed's origin in his room

## Escenas: nombre, cuándo acaba, en qué momento está en qué punto del decorado, y su luz
## Scenes: name, when it ends, at what moment he stands at which point of the set, and its light
var scenes := []
## Edades: id, cuándo acaba de fundirse, zancada, paso (px/s), espalda, cabeza caída, qué lleva
## Ages: id, when it finishes dissolving in, stride, pace (px/s), back, drooping head, what he carries
var ages := []
## Ratos en que se para: desde, hasta (y lo que tarda en frenar) / Moments when he stops: from, to (and how long he takes to brake)
var stops := []
## Carreras: desde, hasta, cuánto acelera / Sprints: from, to, how much he speeds up
var rushes := []
var length := 90.0         # cuánto dura / how long it lasts
var xf := 2.6              # segundos de cada fundido / seconds each dissolve takes
var music := ""
var line := ""             # la frase con la que se cierra / the line it closes with
## Cómo se van los colores: [saturación al empezar, al acabar] / How the colours go: [saturation at the start, at the end]
var fading := [1.0, 0.45]
## El desenlace: cuándo se aleja la cámara, cuánto tarda, hasta qué aumento y hacia dónde (respecto a él; y, en el decorado)
## The outcome: when the camera pulls away, how long it takes, to what zoom and towards where (relative to him; y, on the set)
var reveal := 999.0
var reveal_len := 9.0
var reveal_zoom := 1.25
var reveal_at := Vector2(0, 200)
var faceless := false      # la gente, en silueta y sin cara / the people, as faceless silhouettes
var wet_scenes := []       # donde los pasos chapotean / where footsteps splash
var loops := {}            # ambiente de cada escena / each scene's ambience

var t := 0.0
var _dist := PackedFloat32Array()    # cuánto ha andado / how far he has walked
var _phase := PackedFloat32Array()   # por dónde va el paso / where in the step he is
var _back: Array[CanvasGroup] = []
var _front: Array[CanvasGroup] = []
var _hero: Array[CanvasGroup] = []
var _crowd: Array[Painter] = []
var _near: Array[Painter] = []
var _last_g := 0.0
var _done := {}
var _marks := {}
var _loop := ""


## Un nodo que pinta lo que le digan / A node that paints whatever it's told
class Painter extends Node2D:
	var paint: Callable

	func _init(p: Callable) -> void:
		paint = p

	func _draw() -> void:
		paint.call(self)


# --- Lo que pone cada final / What each ending supplies ------------------------------------

func _plan() -> void:
	pass


## Pinta la escena "id"; x es el punto del decorado en el borde izquierdo / Paints scene "id"; x is the set's point at the left edge
func _paint_back(_ci: CanvasItem, _id: String, _x: float, _i: int) -> void:
	pass


## La gente, en silueta / The people, in silhouette
func _paint_crowd(_ci: CanvasItem, _id: String, _x: float, _i: int) -> void:
	pass


## Los amigos, delante de la gente y detrás de él / The friends, in front of the people and behind him
func _paint_pal(_ci: CanvasItem, _id: String, _x: float, _i: int) -> void:
	pass


## Sombras que cruzan muy cerca / Shadows crossing right by the camera
func _paint_near(_ci: CanvasItem, _id: String, _x: float, _i: int) -> void:
	pass


## Lo que va por delante de él / What goes in front of him
func _paint_front(_ci: CanvasItem, _id: String, _x: float, _i: int) -> void:
	pass


## Lo que hace en el momento "now": cambia su postura / What he does at moment "now": changes his pose
func _act(_o: Dictionary, _now: float) -> void:
	pass


## Retoca el encuadre: c lleva zoom, neck (el punto que sigue) y at (dónde queda en pantalla)
## Adjusts the framing: c holds zoom, neck (the point it follows) and at (where it sits on screen)
func _frame(_c: Dictionary) -> void:
	pass


func _noises() -> void:
	pass


## La luz que le da / The light on him
func _light(c: Color) -> Color:
	return c


## Hasta cuándo se le ve / Until when he's visible
func _seen() -> bool:
	return true


## Hasta qué momento le sigue la cámara / Up to which moment the camera follows him
func _follow_until() -> float:
	return minf(length, reveal)


func _init() -> void:
	_plan()
	var d := 0.0
	var g := 0.12
	for i in int((length + 2.0) * HZ):
		var at := i / HZ
		_dist.append(d)
		_phase.append(g)
		var v: float = _mix(at, "pace") * _go(at) * lerpf(1.0, _rush_by(at), _rush(at))
		d += v / HZ
		g += v / LifeRig.cycle_len(_mix(at, "stride") * lerpf(1.0, 1.5, _rush(at))) / HZ


func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	for i in 2:
		_back.append(_group(_back_q.bind(i)))
		_crowd.append(_people(_back[i], _crowd_q.bind(i), Color(0.17, 0.18, 0.24), Color(0.4, 0.42, 0.52)))
		_back[i].add_child(Painter.new(_pal_q.bind(i)))
	for i in 2:
		_hero.append(_group(_paint_hero.bind(i)))
	for i in 2:
		_front.append(_group(_front_q.bind(i)))
		_near.append(_people(_front[i], _near_q.bind(i), Color(0.04, 0.04, 0.06), Color(0.1, 0.1, 0.14)))


## Cada escena y cada edad se pinta entera en su grupo, y es el grupo el que se funde: así, a
## medio fundido, no se transparentan las piezas entre sí
## Each scene and each age is painted whole in its group, and it's the group that dissolves: so,
## mid-dissolve, the parts don't show through one another
func _group(paint: Callable) -> CanvasGroup:
	var g := CanvasGroup.new()
	g.fit_margin = 60.0
	add_child(g)
	g.add_child(Painter.new(paint))
	return g


func _people(parent: Node, paint: Callable, dark: Color, lite: Color) -> Painter:
	var p := Painter.new(paint)
	var m := ShaderMaterial.new()
	if faceless or dark.v < 0.1:
		m.shader = preload("res://assets/shaders/crowd.gdshader")
		m.set_shader_parameter("dark", dark)
		m.set_shader_parameter("lite", lite)
	else:
		m.shader = preload("res://assets/shaders/crowd_soft.gdshader")
	p.material = m
	parent.add_child(p)
	return p


func _back_q(ci: CanvasItem, q: int) -> void:
	var i := _which(q)
	ci.draw_rect(Rect2(Vector2(-400, -200), size + Vector2(800, 400)), Color("0c0a10"))
	if scenes[i][0] == "s0":
		_bedroom(ci, _left(i))
	_paint_back(ci, scenes[i][0], _left(i), i)


func _crowd_q(ci: CanvasItem, q: int) -> void:
	var i := _which(q)
	_paint_crowd(ci, scenes[i][0], _left(i), i)


func _pal_q(ci: CanvasItem, q: int) -> void:
	var i := _which(q)
	_paint_pal(ci, scenes[i][0], _left(i), i)


func _near_q(ci: CanvasItem, q: int) -> void:
	var i := _which(q)
	_paint_near(ci, scenes[i][0], _left(i), i)


func _front_q(ci: CanvasItem, q: int) -> void:
	var i := _which(q)
	if scenes[i][0] == "s0":
		# Respira debajo; al incorporarse le resbala hasta el regazo, y luego lo aparta
		# It breathes over him; as he sits up it slides to his lap, and then he pushes it aside
		var up := _key(t, [[3.7, 0.0], [4.7, 0.7], [6.3, 0.7], [6.9, 1.0]])
		_quilt(ci, "quilt_kid", BED - _left(i), 36.0, (9.0 + sin(t * 2.1) * 0.8) * (1.0 - up), up)
	_paint_front(ci, scenes[i][0], _left(i), i)


## Su cuarto de niño: por aquí empiezan todos / His boyhood bedroom: they all start here
func _bedroom(ci: CanvasItem, x: float) -> void:
	_layer(ci, "s0_mid", x, 1.0, false)
	_prop(ci, "bed_front", BED - x)
	for k in 40:      # motas en la luz / motes in the light
		var f := fposmod(t * 0.03 + k * 0.137, 1.0)
		_px(ci, 380 + (k * 37) % 190 - x + sin(t * 0.6 + k) * 6.0, 80 + f * 200, 0.8, 0.8, Color(1, 0.9, 0.75, 0.7 * sin(f * PI)))


# --- El guion / The script -----------------------------------------------------------------

func _scene_at(at: float) -> int:
	for i in scenes.size():
		if at < float(scenes[i][1]) + xf * 0.5:
			return i
	return scenes.size() - 1


## 0 → 1 mientras se funde a la escena siguiente / 0 → 1 while it dissolves into the next scene
func _scene_k(i: int) -> float:
	var e: float = scenes[i][1]
	return smoothstep(e - xf * 0.5, e + xf * 0.5, t)


## Edad de la que viene, edad a la que va y cuánto lleva / Age he's leaving, age he's reaching and how far along
func _age_at(at: float) -> Array:
	for i in range(ages.size() - 1, 0, -1):
		var e: float = ages[i]["at"]
		if at >= e:
			return [i, i, 0.0]
		if at > e - xf:
			return [i - 1, i, smoothstep(e - xf, e, at)]
	return [0, 0, 0.0]


func _mix(at: float, key: String) -> float:
	var a := _age_at(at)
	return lerpf(ages[a[0]].get(key, 0.0), ages[a[1]].get(key, 0.0), a[2])


## 1 andando, 0 parado / 1 walking, 0 standing
func _go(at: float) -> float:
	var k := 1.0
	for s: Array in stops:
		var hard: float = s[2] if s.size() > 2 else 0.9
		k = minf(k, maxf(1.0 - smoothstep(float(s[0]) - hard, float(s[0]), at), smoothstep(float(s[1]), float(s[1]) + 0.9, at)))
	return k


## Cuánto está corriendo (0..1) / How much he's running (0..1)
func _rush(at: float) -> float:
	var k := 0.0
	for s: Array in rushes:
		k = maxf(k, smoothstep(float(s[0]), float(s[0]) + 0.6, at) * (1.0 - smoothstep(float(s[1]) - 0.4, float(s[1]), at)))
	return k


func _rush_by(at: float) -> float:
	for s: Array in rushes:
		if at < float(s[1]) + 1.0:
			return s[2]
	return 1.0


func _table(arr: PackedFloat32Array, at: float) -> float:
	var f := clampf(at * HZ, 0.0, arr.size() - 1.001)
	return lerpf(arr[int(f)], arr[int(f) + 1], f - floorf(f))


## Valor de una curva de puntos [momento, valor]: pasa por los intermedios sin pararse y solo se
## detiene en los extremos, en las cimas y en los tramos llanos (cúbica monótona)
## Value of a curve of [moment, value] points: it flows through the ones in between and only comes to
## rest at the ends, the peaks and the flat stretches (monotone cubic)
func _key(at: float, pts: Array) -> float:
	if at <= pts[0][0]:
		return pts[0][1]
	for i in range(1, pts.size()):
		if at < pts[i][0]:
			var h: float = pts[i][0] - pts[i - 1][0]
			var k := (at - float(pts[i - 1][0])) / h
			return _hermite(pts[i - 1][1], pts[i][1], _slope(pts, i - 1) * h, _slope(pts, i) * h, k)
	return pts[-1][1]


static func _hermite(a: float, b: float, ma: float, mb: float, k: float) -> float:
	var k2 := k * k
	var k3 := k2 * k
	return a * (2.0 * k3 - 3.0 * k2 + 1.0) + ma * (k3 - 2.0 * k2 + k) + b * (3.0 * k2 - 2.0 * k3) + mb * (k3 - k2)


## Con qué velocidad pasa la curva por el punto i / How fast the curve goes through point i
func _slope(pts: Array, i: int) -> float:
	if i == 0 or i == pts.size() - 1:
		return 0.0
	var a: float = (float(pts[i][1]) - float(pts[i - 1][1])) / (float(pts[i][0]) - float(pts[i - 1][0]))
	var b: float = (float(pts[i + 1][1]) - float(pts[i][1])) / (float(pts[i + 1][0]) - float(pts[i][0]))
	return 2.0 * a * b / (a + b) if a * b > 0.0 else 0.0


func _hx() -> float:
	return _r(size.x * 0.45)


## Punto del decorado i que cae en el borde izquierdo de la pantalla / Point of set i at the left edge of the screen
func _left(i: int) -> float:
	var s: Array = scenes[i]
	return float(s[3]) + _table(_dist, t) - _table(_dist, float(s[2])) - _hx()


## Redondeo al píxel de la vista, no al de la escena: de cerca, uno de la escena son varios
## Rounds to the view's pixel, not the scene's: up close, one of the scene's is several
func _r(v: float) -> float:
	return roundf(v * Z) / Z


## La cámara: va pegada a su cuello, sin enseñar nada por debajo de medio torso, y solo se aleja al final
## The camera: it sticks to his neck, showing nothing below mid torso, and only pulls away at the end
func _camera() -> Transform2D:
	var last := _follow_until()
	var bones: Array = _pose(0, minf(t, last))["bones"]
	# Le sigue con un poco de retraso, como quien lleva la cámara al hombro
	# It follows with a slight delay, as if someone were carrying the camera
	var neck := Vector2.ZERO
	for k in 6:
		var p := _pose(0, clampf(t - k * 0.09, 0.0, last))
		neck += (p["at"] + LifeRig.neck_rest(p["id"], p)) / 6.0
	var low := size.y - 28.0
	var c := {"zoom": Z, "neck": neck, "at": Vector2(size.x * 0.44, low - float(bones[0]) * 0.5 * Z), "low": low}
	if t < 9.5:
		c["at"] = (c["at"] as Vector2).lerp(Vector2(size.x * 0.52, low - 74.0), _key(t, [[3.5, 1.0], [5.6, 0.0]]))
	_frame(c)
	if t > reveal:
		var k := smoothstep(0.0, 1.0, clampf((t - reveal) / reveal_len, 0.0, 1.0))
		c["zoom"] = float(c["zoom"]) * pow(reveal_zoom / float(c["zoom"]), k)
		c["neck"] = (c["neck"] as Vector2).lerp(Vector2(_hx() + reveal_at.x, reveal_at.y + _y()), k)
		c["at"] = (c["at"] as Vector2).lerp(Vector2(size.x * 0.5, 180.0 + _y()), k)
	var zoom: float = c["zoom"]
	return Transform2D(0.0, Vector2(zoom, zoom), 0.0, ((c["at"] as Vector2) - (c["neck"] as Vector2) * zoom).round())


## Cuánto se ha alejado ya la cámara (0..1) / How far the camera has pulled away (0..1)
func _away() -> float:
	return smoothstep(0.0, 1.0, clampf((t - reveal) / reveal_len, 0.0, 1.0))


func fade() -> float:
	return maxf(1.0 - smoothstep(0.3, 2.6, t), smoothstep(length - 2.6, length - 0.2, t))


func advance(delta: float) -> void:
	t += delta
	_sounds()
	refresh()


func refresh() -> void:
	LifeRig.clock = t
	var i := _scene_at(t)
	var k := _scene_k(i)
	var a := _age_at(t)
	for q in 2:
		for g: CanvasGroup in [_back[q], _front[q]]:
			g.visible = q == 0 or k > 0.0
			g.self_modulate.a = 1.0 if q == 0 and g == _back[q] else (1.0 - k if q == 0 else k)
		_hero[q].visible = (q == 0 or float(a[2]) > 0.0) and _seen()
	# El de debajo se va cuando el de encima ya está: nunca se ve a través de él
	# The one underneath leaves once the one on top is in: you never see through him
	_hero[0].self_modulate.a = 1.0 - smoothstep(0.55, 1.0, float(a[2]))
	_hero[1].self_modulate.a = smoothstep(0.0, 0.6, float(a[2]))
	var cam := _camera()
	# A mitad de camino los píxeles no casan: se suaviza / Halfway through the pixels don't line up: it's smoothed
	var soft := TEXTURE_FILTER_LINEAR_WITH_MIPMAPS if cam.get_scale().x < Z - 0.01 else TEXTURE_FILTER_NEAREST
	for arr: Array in [_back, _front, _hero]:
		for g: CanvasGroup in arr:
			g.transform = cam
			g.texture_filter = soft
			for c in g.get_children():
				(c as Node2D).queue_redraw()


func jump(to: float) -> void:
	t = to
	refresh()


# --- Sonido / Sound --------------------------------------------------------------------------

func _once(id: String, at: float, sound: String, db: float, pitch := 1.0) -> void:
	if t >= at and t < at + 0.5 and not _done.has(id):
		_done[id] = true
		Audio.play(sound, db, 0.04, pitch)


func _sounds() -> void:
	var g := _table(_phase, t)
	if int(g * 2.0) != int(_last_g * 2.0) and _go(t) > 0.3:
		Audio.play("land", -25.0, 0.12, 1.15 if scenes[_scene_at(t)][0] in wet_scenes else 0.8)
	_last_g = g
	_once("up", 3.9, "blanket", -12.0, 0.85)
	_once("off", 6.4, "blanket", -16.0, 1.0)
	_once("hop", 8.3, "land", -17.0, 0.8)
	_noises()
	var want: String = loops.get(scenes[_scene_at(t)][0], "")
	if want != _loop:
		if _loop != "":
			Audio.set_loop(_loop, false)
		_loop = want
		if want != "":
			Audio.set_loop(want, true, -16.0)


# --- Dibujo / Drawing ------------------------------------------------------------------------

func _y() -> float:
	return size.y - 360.0


## Capa que se repite, con su profundidad / A repeating layer, with its depth
func _layer(ci: CanvasItem, tex_name: String, x: float, depth := 1.0, loop := true, mod := Color.WHITE) -> void:
	var tx := LifeRig.tex(tex_name)
	var dim := tx.get_size() / EndingParts.D
	var top: float = EndingParts.AT[tex_name].y / EndingParts.D
	var at := -_r(x * depth)
	var side := 420.0 if t > reveal else 0.0        # de lejos se ve más a los lados / from afar there's more to see at the sides
	if loop:
		at = fposmod(at, dim.x) - dim.x * (1.0 + ceilf(side / dim.x))
	while at < size.x + side:
		if at + dim.x > -side:
			ci.draw_texture_rect(tx, Rect2(at, top + _y(), dim.x, dim.y), false, mod)
		at += dim.x
		if not loop:
			break


func _prop(ci: CanvasItem, prop: String, x: float, y := GY, mod := Color.WHITE, sc := Vector2.ONE) -> void:
	ci.draw_set_transform(Vector2(_r(x), _r(y + _y())), 0.0, sc / EndingParts.D)
	ci.draw_texture(LifeRig.tex(prop), EndingParts.AT[prop], mod)
	ci.draw_set_transform(Vector2.ZERO)


func _glow(ci: CanvasItem, x: float, y: float, w: float, h: float, col: Color) -> void:
	ci.draw_texture_rect(DreamBackground.soft_texture(), Rect2(x - w * 0.5, y - h * 0.5 + _y(), w, h), false, col)


func _px(ci: CanvasItem, x: float, y: float, w: float, h: float, col: Color) -> void:
	ci.draw_rect(Rect2(_r(x), _r(y + _y()), w, h), col)


func _which(q: int) -> int:
	return mini(_scene_at(t) + q, scenes.size() - 1)


func _rain(ci: CanvasItem, n: int, slant: float, len_px: float, speed: float) -> void:
	for k in n:
		var f := fposmod(t * speed * (1.0 + (k % 5) * 0.08) + k * 0.618, 1.0)
		var px := fposmod(k * 73.3 - f * 360.0 * slant - _table(_dist, t) * 0.9, size.x + 60.0) - 30.0
		var a := Vector2(px, f * 400.0 - 40.0 + _y())
		ci.draw_line(a, a + Vector2(-slant * len_px * 1.4, len_px * 1.6), Color(0.75, 0.82, 0.93, 0.34), 0.8)


func _splashes(ci: CanvasItem) -> void:
	for k in 34:
		var f := fposmod(t * 1.9 + k * 0.37, 1.0)
		var px := fposmod(k * 57.0 + floorf(t * 1.9 + k * 0.37) * 131.0 - _table(_dist, t), size.x)
		var py := 296.0 + (k * 13) % 34
		_px(ci, px - f * 3.0, py, 1 + f * 6.0, 1, Color(0.8, 0.87, 0.96, 0.5 * (1.0 - f)))
		if f < 0.5:
			_px(ci, px, py - 3.0 * sin(f * TAU), 1, 1, Color(0.9, 0.95, 1.0, 0.7))


func _mist(ci: CanvasItem, x: float, depth: float, y: float, a: float) -> void:
	for k in 9:
		var px := fposmod(k * 190.0 - x * depth + t * (6.0 + k % 3 * 3.0), size.x + 500.0) - 250.0
		_glow(ci, px, y + (k % 3) * 16, 420, 90, Color(0.75, 0.79, 0.86, a))


## Nieve o ceniza que cae / Falling snow or ash
func _flakes(ci: CanvasItem, x: float, n: int, col: Color, speed := 0.1, drift := 16.0) -> void:
	for k in n:
		var near := k % 5 == 0
		var f := fposmod(t * (speed * 1.7 if near else speed) + k * 0.618, 1.0)
		if speed < 0.0:
			f = fposmod(f, 1.0)
		var s := 2.0 if near else 0.8 + 0.4 * (k % 2)
		_px(ci, fposmod(k * 47.0 - x * (1.2 if near else 0.7) + sin(f * 7.0 + k) * drift, size.x + 20) - 10, -10 + f * 360, s, s, Color(col, col.a * (1.0 if near else 0.75)))


## Confeti / Confetti
func _confetti(ci: CanvasItem, x: float, n: int, a := 1.0) -> void:
	for k in n:
		var f := fposmod(t * (0.16 + 0.03 * (k % 4)) + k * 0.093, 1.0)
		var c: Color = [Color("e8c050"), Color("d85a7a"), Color("5ab0d8"), Color("8ad07a"), Color("b07ad8")][k % 5]
		_px(ci, fposmod(k * 61.0 - x * 0.9 + sin(f * 11.0 + k) * 18.0, size.x + 40) - 20, -10 + f * 340, 1.0 + 2.6 * absf(cos(t * 5.0 + k)), 2.4, Color(c, a))


## Alguien con su color: el amigo que le acompaña / Someone in colour: the friend walking with him
func _friend(ci: CanvasItem, who: String, dx: float, tint: Color, o := {}) -> void:
	var p := {"key": "pal_" + who, "phase": _table(_phase, t) * 1.0 + 0.27, "mv": _go(t), "stride": _mix(t, "stride") * 1.05, "lean": 0.02, "droop": 0.0, "t": t, "tint": tint,
		"eyes": ("_blink" if EndingParts.AT.has("head_%s_blink" % who) else "_sleep") if fposmod(t + 1.3, 3.7) < 0.15 else ""}
	p.merge(o, true)
	LifeRig.draw(ci, who, Vector2(_hx() + dx, float(o.get("y", GY)) + _y()), p)


## Por dónde va un amigo que entra en la escena i: viene de fuera del plano, para no salir dos veces en
## el fundido cuando antes iba al otro lado
## Where a friend entering scene i is: he comes from off frame, so he doesn't show up twice in the
## dissolve when he was on the other side before
func _arrive(i: int, dx: float, late := 0.0) -> float:
	var from := float(scenes[i - 1][1]) + xf * 0.1 + late
	return dx + signf(dx) * 130.0 * (1.0 - _key(t, [[from, 0.0], [from + 2.4, 1.0]]))


## El amigo de cuando era niño: con cuerpo de niño / The friend from when he was a boy: with a boy's body
func _friend_small(ci: CanvasItem, who: String, dx: float, tint: Color, o := {}) -> void:
	var b: Array = EndingParts.BONES[who]
	var p := {"bones": [b[0] * 0.74, b[1] * 0.74, b[2] * 0.74, b[3] * 0.56, b[4] * 0.56], "hscale": 1.1}
	p.merge(o, true)
	_friend(ci, who, dx, tint, p)


## Dónde está ahora la mano de alguien / Where someone's hand is right now
func _hand(key: String, or_else: Vector2) -> Vector2:
	return (LifeRig.hands[key] as Vector2) - Vector2(0, _y()) if LifeRig.hands.has(key) else or_else


## Un punto de la cabeza de alguien, en unidades de su radio (delante, arriba), ahora mismo
## A point on someone's head, in units of its radius (forward, up), right now
func _on_head(key: String, who: String, at: Vector2, or_else: Vector2) -> Vector2:
	if not LifeRig.heads.has(key):
		return or_else
	var r: float = EndingParts.HEAD_R[who]
	return (LifeRig.heads[key] as Transform2D) * (Vector2(at.x + 0.16, -at.y - 1.0) * r - Vector2(0, 5)) - Vector2(0, _y())


## Un punto de la escena para que alguien ponga la mano / A point in the scene for someone to put a hand on
func _at(x: float, y: float) -> Vector2:
	return Vector2(x, y + _y())


## Desde dónde soltó algo en el momento "at": lo que se lanza sale de la mano
## Where he let go of something at moment "at": whatever is thrown leaves from the hand
func _let_go(id: String, at: float, key: String, or_else: Vector2) -> Vector2:
	if t <= at + 0.02 and t > at - 0.2:
		_marks[id] = _hand(key, or_else)
	return _marks.get(id, or_else)


## Un dibujo suelto, girado / A loose drawing, rotated
func _spin(ci: CanvasItem, prop: String, x: float, y: float, turn: float, mod := Color.WHITE, sc := 1.0) -> void:
	ci.draw_set_transform(Vector2(x, y + _y()), turn, Vector2(sc, sc) / EndingParts.D)
	ci.draw_texture(LifeRig.tex(prop), EndingParts.AT[prop], mod)
	ci.draw_set_transform(Vector2.ZERO)


# --- Los demás, siempre acompañados / Everyone else, always with company ---------------------

func _person(ci: CanvasItem, who: String, head: int, x: float, o: Dictionary) -> void:
	if x < -160.0 - 420.0 * float(t > reveal) or x > size.x + 160.0 + 420.0 * float(t > reveal):
		return
	if faceless:
		o["head"] = "head_crowd%d" % head
	elif o.has("as"):        # alguien en concreto: un guardia, un camarero / someone in particular: a guard, a waiter
		who = o["as"]
		if not o.has("eyes") and fposmod(t + head * 1.3, 3.9) < 0.14:
			o["eyes"] = "_blink"
	else:
		var kin: String = {"kid": "kid_", "teen": "teen_"}.get(who, "man_")
		var some: String = "abcd" if kin != "man_" else "abcdef"
		who = kin + some[(head + int({"forty": 3, "old": 4}.get(who, 0)) + int(o.get("look", 0))) % some.length()]
		if not o.has("eyes") and fposmod(t + head * 1.3 + x * 0.001, 3.9) < 0.14:
			o["eyes"] = "_blink"
	o["t"] = t + x * 0.01 + head
	o["droop"] = o.get("droop", 0.02)
	LifeRig.draw(ci, who, Vector2(_r(x), float(o.get("y", GY - 6.0)) + _y()), o)


## Gente que anda: "v" es su velocidad en el mundo (negativa, hacia la izquierda)
## Walking people: "v" is their speed in the world (negative, towards the left)
func _walker(ci: CanvasItem, i: int, who: String, head: int, wx: float, t0: float, v: float, o: Dictionary) -> void:
	var stride: float = o.get("stride", 21.0)
	o["stride"] = stride
	o["phase"] = absf(v) * t / LifeRig.cycle_len(stride) + wx * 0.013
	o["face"] = -1.0 if v < 0.0 else 1.0
	_person(ci, who, head, wx + v * (t - t0) - _left(i), o)


## Una pareja parada, muy juntos / A couple standing still, very close
func _couple(ci: CanvasItem, x: float, a: int, b: int) -> void:
	_person(ci, "suit", a, x - 25.0, {"mv": 0.0, "hold": "talk", "y": 298.0, "droop": 0.1, "size": 1.0})
	_person(ci, "suit", b, x + 25.0, {"mv": 0.0, "hold": "phone", "face": -1.0, "y": 298.0, "droop": -0.08, "size": 0.93})


# --- Kroker ----------------------------------------------------------------------------------

func _bones(a: Array) -> Array:
	var p: Array = EndingParts.BONES[ages[a[0]]["id"]]
	var n: Array = EndingParts.BONES[ages[a[1]]["id"]]
	var out := []
	for i in 5:
		out.append(lerpf(p[i], n[i], a[2]))
	return out


## Cómo está en el momento "now" la edad q del fundido (0, la que se va; 1, la que llega). Las dos
## comparten esqueleto mientras se funden: crece de una a otra sin perder el paso
## How age q of the dissolve (0, the leaving one; 1, the arriving one) stands at moment "now". Both
## share a skeleton while they dissolve: he grows from one into the other without breaking step
func _pose(q: int, now: float) -> Dictionary:
	var a := _age_at(now)
	var age: Dictionary = ages[a[q]]
	var id: String = age["id"]
	var r := lerpf(EndingParts.HEAD_R[ages[a[0]]["id"]], EndingParts.HEAD_R[ages[a[1]]["id"]], a[2])
	var o := {"id": id, "key": id, "bones": _bones(a), "r": r, "hscale": r / float(EndingParts.HEAD_R[id]), "phase": _table(_phase, now), "mv": _go(now), "stride": _mix(now, "stride") * lerpf(1.0, 1.5, _rush(now)),
		"lift": 6.0, "lean": _mix(now, "lean"), "droop": _mix(now, "droop"), "hold": age.get("hold", ""), "run": _rush(now), "t": now, "sit": 0.0, "lie": 0.0, "seat": 58.0,
		"at": Vector2(_hx(), GY + _y()), "shut": fposmod(now, 4.3) < 0.16 or fposmod(now, 11.0) < 0.5, "bare": false,
		"eye": Vector2(0.81 * r, -0.95 * r - 6.0)}
	if now < 8.6:
		_wake(o, now)
	_act(o, now)
	if o.has("torso"):
		o["seat"] = lerpf(o["seat"], 70.0, clampf(-float(o["torso"]) / (PI * 0.5), 0.0, 1.0))
	var shut: bool = o["shut"]
	if not o.has("eyes"):
		if not EndingParts.AT.has("head_%s_blink" % id):       # siempre sin gafas / never wears glasses
			o["eyes"] = "_sleep" if shut else ""
		else:
			o["eyes"] = ("_sleep" if shut else "_bare") if o["bare"] and EndingParts.AT.has("head_%s_bare" % id) else ("_blink" if shut else "")
	return o


## Cómo se levanta de la cama, igual en todos los finales / How he gets out of bed, the same in every ending
func _wake(o: Dictionary, now: float) -> void:
	const FLAT := -PI / 2.0
	var up: float = o["lean"]
	var hang: float = up * 0.5 + float(o["droop"])
	# Abre los ojos y se queda mirando al techo; levanta la cabeza, se incorpora y la deja caer.
	# Se pone las gafas, suspira, se arrastra hasta el borde y baja de un saltito
	# He opens his eyes and stares at the ceiling; lifts his head, sits up and lets it drop. He puts
	# his glasses on, sighs, scoots to the edge and hops down
	o["lie"] = 1.0 - smoothstep(7.0, 7.9, now)
	o["sit"] = 1.0 - smoothstep(7.95, 8.35, now)
	o["torso"] = _key(now, [[3.5, FLAT], [4.0, -1.2], [4.7, 0.2], [5.1, 0.1], [6.2, 0.12], [6.55, 0.02], [7.0, 0.2], [7.2, 0.08], [7.5, 0.24], [7.72, 0.1], [8.0, 0.3], [8.4, -0.02], [8.6, up]])
	o["nod"] = _key(now, [[3.0, FLAT], [3.7, -1.1], [4.3, -0.45], [4.75, 0.12], [5.15, 0.42], [5.5, 0.34], [5.9, 0.16], [6.25, 0.2], [6.55, 0.04], [7.1, 0.36], [7.9, 0.24], [8.25, 0.34], [8.6, hang]])
	o["at"].x -= (300.0 - _lying(o["r"], o["bones"])) * _key(now, [[6.75, 1.0], [7.15, 0.7], [7.25, 0.7], [7.65, 0.36], [7.75, 0.36], [8.3, 0.0]])
	o["at"].y += _key(now, [[6.2, 0.0], [6.55, -2.6], [6.95, 0.8], [7.15, 0.0], [7.9, 0.0], [8.05, -4.0], [8.33, 2.6], [8.55, 0.0]])
	o["at"].y += sin(now * 2.1) * 0.5 * (1.0 - smoothstep(3.0, 3.6, now))
	o["reach"] = _key(now, [[5.1, 0.0], [5.7, 1.0], [5.86, 1.0], [6.25, 0.0]])
	o["specs"] = now > 5.15 and now < 5.86
	o["bare"] = now < 5.86
	o["shut"] = now < 2.1 or (now > 2.3 and now < 2.42) or (now > 5.62 and now < 5.9) or (now > 6.35 and now < 7.0)


## Dónde quedan las caderas tumbado: la cabeza cabe en la almohada, sin tocar el cabecero
## Where his hips lie: his head fits on the pillow, clear of the headboard
func _lying(r: float, bones: Array) -> float:
	return BED - 42.0 + r * 2.3 + float(bones[0])


## El edredón, desde el pecho hasta los pies de la cama; "back" es cuánto está retirado
## The quilt, from his chest to the foot of the bed; "back" is how far it's folded away
func _quilt(ci: CanvasItem, prop: String, bed: float, r: float, lie_y: float, back: float) -> void:
	var from := lerpf(-46.0 + r * 2.3, 60.0, back)
	_prop(ci, prop, bed + from, GY - lie_y, Color.WHITE, Vector2((207.0 - from) / 172.0 * (1.0 - 0.25 * back), 1.0))


func _paint_hero(ci: CanvasItem, q: int) -> void:
	var i := _scene_at(t)
	var o := _pose(q, t)
	o["tint"] = _light((scenes[i][4] as Color).lerp(scenes[mini(i + 1, scenes.size() - 1)][4], _scene_k(i)))
	LifeRig.draw(ci, o["id"], o["at"], o)
