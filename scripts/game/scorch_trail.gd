class_name ScorchTrail
extends Node2D
## Surco quemado que deja el láser de SuperK: una franja de suelo chamuscado con brasas que se
## alarga detrás del rayo. Los enemigos que la pisan cogen quemadura; a Kroker no le hace nada.
## Scorched furrow left by SuperK's laser: a strip of charred ground with embers that grows behind
## the beam. Enemies walking on it catch burn; it does nothing to Kroker.

const LIFE := 7.0
const FADE := 1.5
const HALF_H := 26.0      # medio alto de la franja (en el suelo, aplastada) / half height of the strip (on the ground, flattened)
const TICK := 0.5

var run: Node
var dps := 2.0
var x0 := 0.0             # inicio del surco, en coordenadas del mundo / start of the furrow, in world coordinates
var x1 := 0.0             # hasta donde ha llegado / how far it has got
var _t := 0.0
var _tick := 0.0
var _blots: Array = []    # [x, tamaño, tono] de cada mancha / [x, size, tone] of each blot
const MARGIN_X := 34.0    # medio ancho de la mancha mayor / half width of the largest blot
const MARGIN_TOP := 14.0
var _floor := Rect2()     # suelo donde puede haber quemadura / floor where there can be scorching
var _last := 0.0          # x de la última mancha / x of the last blot


func _ready() -> void:
	z_index = -1
	# Solo se quema el suelo: ni el vacío de alrededor ni por encima de la pared
	# Only the floor burns: not the void around it, nor up the wall
	_floor = run.arena_rect().grow_individual(-MARGIN_X, -MARGIN_TOP, -MARGIN_X, -HALF_H)
	global_position.y = clampf(global_position.y, _floor.position.y, maxf(_floor.position.y, _floor.end.y))
	x1 = x0
	_last = x0


## El rayo sigue avanzando: el surco llega hasta x / The beam keeps going: the furrow reaches x
func extend_to(x: float) -> void:
	x1 = x
	# Una mancha nueva cada ~22 px de surco nuevo / A new blot every ~22 px of new furrow
	while absf(x - _last) >= 22.0:
		_last += 22.0 * signf(x - _last)
		if _last < _floor.position.x or _last > _floor.end.x or run.hole_at(Vector2(_last, global_position.y), 10.0, Vector2.ZERO) != Vector2.INF:
			continue
		_blots.append([_last - global_position.x + randf_range(-6, 6), randf_range(0.8, 1.3), randf()])


func _physics_process(delta: float) -> void:
	_t += delta
	if _t > LIFE:
		queue_free()
		return
	_tick -= delta
	if _tick <= 0.0:
		_tick = TICK
		var lo := minf(x0, x1)
		var hi := maxf(x0, x1)
		for e: Node in run.enemies.get_children():
			if e is Enemy and (e as Enemy).is_targetable():
				var p := (e as Enemy).global_position
				if p.x > lo - 12.0 and p.x < hi + 12.0 and absf(p.y - global_position.y) < HALF_H + 10.0:
					(e as Enemy).burn(dps, 2.5, 15.0)
	queue_redraw()


func _draw() -> void:
	var a := clampf((LIFE - _t) / FADE, 0.0, 1.0)
	var dot := CityLive.dot_tex()
	# Chamuscado: manchas oscuras solapadas / Charring: overlapping dark blots
	for b: Array in _blots:
		var s: float = b[1]
		var r := Rect2(Vector2(b[0] - 30.0 * s, -HALF_H * s), Vector2(60.0 * s, HALF_H * 2.0 * s))
		draw_texture_rect(dot, r, false, Color(0.08, 0.04, 0.03, 0.55 * a))
	for b: Array in _blots:
		var s: float = b[1]
		var r := Rect2(Vector2(b[0] - 18.0 * s, -HALF_H * 0.55 * s), Vector2(36.0 * s, HALF_H * 1.1 * s))
		draw_texture_rect(dot, r, false, Color(0.02, 0.01, 0.01, 0.6 * a))
	# Brasas que titilan y se van apagando / Embers that flicker and die down
	var glow := clampf(1.0 - _t / (LIFE - 1.0), 0.15, 1.0)
	for b: Array in _blots:
		var k: float = b[2]
		var fl := 0.5 + 0.5 * sin(_t * (5.0 + k * 4.0) + k * 20.0)
		var p := Vector2(b[0] + (k - 0.5) * 30.0, (fposmod(k * 7.0, 1.0) - 0.5) * HALF_H)
		draw_rect(Rect2(p - Vector2(3, 2), Vector2(6, 4)), Color(1.0, 0.45 + 0.3 * fl, 0.1, (0.5 + 0.5 * fl) * glow * a))
		if k > 0.6:
			draw_rect(Rect2(p + Vector2(10, -6), Vector2(4, 3)), Color(1.0, 0.8, 0.3, fl * glow * a))
