class_name HoleMonster
extends Node2D
## Evento «El monstruo de debajo de la cama»: algo vive dentro de los agujeros. Se le ven los ojos
## y los dedos agarrados al borde, y cada pocos segundos (avisando con un aro) saca el brazo y
## agarra lo que tenga más cerca: un enemigo se lo come (cae por el agujero) y a Kroker le da un
## tirón y un arañazo. Si le das de comer tirando tú enemigos a su agujero, se harta: eructa trozos
## de estrella y se duerme el resto del sueño. Así los agujeros son peligrosos en los dos sentidos.
## "The monster under the bed" event: something lives inside the holes. You see its eyes and its
## fingers gripping the rim, and every few seconds (warning with a ring) it reaches out and grabs
## whatever is closest: an enemy gets eaten (falls down the hole) and Kroker gets yanked and
## scratched. If you feed it by throwing enemies into its hole yourself, it gets full: it burps star
## shards and sleeps for the rest of the dream. That makes holes dangerous both ways.

const FIRST := 4.0
const EVERY := Vector2(5.5, 8.0)
const WIND := 0.9             # aviso antes de agarrar / warning before grabbing
const REACH := 115.0
const LUNGE := 0.18
const PULL := 0.35
const HUNGER := 3             # enemigos que hay que darle / enemies you have to feed it
const SHARDS := 7
const DAMAGE := 2.0
const MOVE_AFTER := 2         # cambia de agujero tras tantos zarpazos / changes hole after this many grabs
const INK := Color("1a1024")
const SKIN := Color("3b1d52")
const SKIN_HI := Color("6a3a8a")
const EYE := Color("ffe066")

var run: Run
var cause := "hole_monster"   # para el diario si te despierta / for the diary if it wakes you
var _hole := Rect2()
var _has_hole := false
var _wait := FIRST
var _t := 0.0
var _wind := -1.0             # >= 0: preparándose / winding up
var _arm := -1.0              # >= 0: brazo fuera / arm out
var _arm_to := Vector2.ZERO
var _target: Node2D
var _grabs := 0
var _fed := 0
var _asleep := false
var _sleep_t := 0.0
var _peek := 0.0              # 0 escondido, 1 asomado / 0 hidden, 1 peeking


static func start(r: Run) -> HoleMonster:
	var m := HoleMonster.new()
	m.run = r
	m.add_to_group("hole_monster")
	r.world.add_child(m)
	r.world.move_child(m, r.room.get_index() + 1)
	return m


## Un enemigo ha caído por un agujero: si es el suyo y no se lo ha comido él, cuenta como comida
## An enemy fell down a hole: if it's its hole and it didn't eat it itself, it counts as food
func on_fall(e: Enemy, to: Vector2) -> void:
	if _asleep or not _has_hole or e.get_meta("eaten", false):
		return
	if not _hole.grow(12.0).has_point(to):
		return
	_fed += 1
	run.fx.text(to + Vector2(0, -40), tr("MONSTER_YUM"), Color("ffe066"), 18, true)
	Audio.play_at("monster_gulp", to, -6.0, 0.1)
	if _fed >= HUNGER:
		_fall_asleep()


func _process(delta: float) -> void:
	_t += delta
	if not run.running and not _asleep:
		_peek = move_toward(_peek, 0.0, delta * 2.0)
		queue_redraw()
		return
	if _asleep:
		_sleep_t += delta
		queue_redraw()
		return
	if not _has_hole or not _hole_ok(_hole):
		_pick_hole()
	_peek = move_toward(_peek, 1.0 if _has_hole else 0.0, delta * 2.5)
	if _has_hole and _arm < 0.0 and _wind < 0.0:
		_wait -= delta
		if _wait <= 0.0:
			_wind = 0.0
			Audio.play_at("monster_growl", _hole.get_center(), -8.0, 0.1)
	if _wind >= 0.0:
		_wind += delta
		if _wind >= WIND:
			_wind = -1.0
			_grab()
	if _arm >= 0.0:
		_arm += delta
		if _arm >= LUNGE and is_instance_valid(_target):
			_seize()
		if _arm >= LUNGE + PULL:
			_arm = -1.0
			_target = null
			_wait = randf_range(EVERY.x, EVERY.y)
			if _grabs >= MOVE_AFTER:
				_grabs = 0
				_has_hole = false
	queue_redraw()


func _hole_ok(r: Rect2) -> bool:
	return run.view_rect().grow(-30.0).has_point(r.get_center()) and not run.hole_covered(r)


## El agujero a la vista más cercano a Kroker, sin repetir si se puede / The visible hole nearest Kroker, not repeating if possible
func _pick_hole() -> void:
	var holes: Array = run.room.holes_list()
	var best := Rect2()
	var best_d := INF
	var p := run.player.global_position
	for i in run.room.hole_count():
		var r := Bedroom.rect_world(holes[i])
		if not _hole_ok(r):
			continue
		var d := r.get_center().distance_to(p)
		if _has_hole and r == _hole:
			d += 400.0
		if d < best_d:
			best_d = d
			best = r
	_has_hole = best_d < INF
	if _has_hole and best != _hole:
		_hole = best
		_peek = 0.0
		Progress.tip("monster")


func _grab() -> void:
	var c := _hole.get_center()
	_target = null
	var best := REACH + 40.0
	var pl := run.player
	if pl.alive and (pl.global_position - c).length() < REACH * 0.85:
		best = (pl.global_position - c).length()
		_target = pl
	for e: Node in run.foes():
		var en := e as Enemy
		if en == null or en.state != Enemy.State.ALIVE or en.is_boss() or not en.can_fall() or not en.is_targetable():
			continue
		var d := (en.global_position - c).length()
		if d < REACH and d < best:
			best = d
			_target = en
	_arm = 0.0
	_grabs += 1
	_arm_to = (_target.global_position if _target else c + Vector2(randf_range(-1, 1), randf_range(-0.4, 0.6)).normalized() * REACH * 0.7)
	Audio.play_at("monster_snap", c, -6.0, 0.1)


func _seize() -> void:
	var c := _hole.get_center()
	if _target is Enemy:
		var en := _target as Enemy
		if en.state == Enemy.State.ALIVE:
			en.set_meta("eaten", true)
			en.no_drop = true
			en._start_fall(c)
			Progress.add_stat("monster_eats")
	elif _target is Player:
		var pl := _target as Player
		if (pl.global_position - c).length() < REACH + 20.0:
			pl.take_damage(DAMAGE * GameState.enemy_dmg_mult(), self)
			pl.shove((c - pl.global_position).normalized() * 320.0)
	_target = null


func _fall_asleep() -> void:
	_asleep = true
	_sleep_t = 0.0
	_wind = -1.0
	_arm = -1.0
	var c := _hole.get_center()
	run.fx.text(c + Vector2(0, -70), tr("MONSTER_FULL"), Color("ffe066"), 24, true)
	run.fx.ring(c, 40.0, Color("ffe066"), 0.5, 2.0)
	Audio.play_at("monster_burp", c, -4.0, 0.05)
	run.drop_shards(c + Vector2(0, -40), SHARDS)
	Progress.add_stat("monster_fed")


func _draw() -> void:
	if not _has_hole:
		return
	var c := _hole.get_center()
	var half := _hole.size / 2.0
	var a := _peek
	if _asleep:
		a = clampf(1.0 - (_sleep_t - 3.0) / 1.5, 0.0, 1.0)
		if a <= 0.0:
			return
	# Aro de aviso mientras se prepara / Warning ring while winding up
	if _wind >= 0.0:
		var k := _wind / WIND
		draw_set_transform(c, 0.0, Vector2(1.0, 0.45))
		draw_arc(Vector2.ZERO, REACH, 0.0, TAU, 40, Color(Settings.warning_color(), 0.35 + 0.45 * k), 3.0)
		draw_arc(Vector2.ZERO, REACH * k, 0.0, TAU, 40, Color(Settings.warning_color(), 0.5), 2.0)
		draw_set_transform(Vector2.ZERO)
	# Ojos en la oscuridad del agujero / Eyes in the hole's darkness
	var eye_y := c.y - half.y * 0.15
	var open := 1.0
	if _asleep:
		open = 0.0
	else:
		var bl := fmod(_t + 0.7, 3.4)
		if bl < 0.12:
			open = 0.15
	var wide := 1.0 + (0.5 * _wind / WIND if _wind >= 0.0 else 0.0)
	var look := Vector2.ZERO
	if is_instance_valid(run.player):
		look = (run.player.global_position - c).normalized() * Vector2(2.5, 1.2)
	for sx: float in [-1.0, 1.0]:
		var ep := Vector2(c.x + sx * 11.0, eye_y)
		var col := EYE.lerp(Color("ff5a4a"), clampf((wide - 1.0) * 2.0, 0.0, 1.0))
		if open > 0.2:
			draw_set_transform(ep, 0.0, Vector2(1.0, open))
			draw_circle(Vector2.ZERO, 6.5 * wide, Color(col, 0.25 * a))
			draw_circle(Vector2.ZERO, 4.5 * wide, Color(col, a))
			draw_circle(look, 2.0, Color(INK, a))
			draw_set_transform(Vector2.ZERO)
		else:
			draw_arc(ep + Vector2(0, 2), 4.0, PI + 0.4, TAU - 0.4, 8, Color(col, a), 2.0)
	if _asleep:
		for k in 3:
			var ph := fmod(_sleep_t * 0.6 + k * 0.33, 1.0)
			var zp := c + Vector2(14 + ph * 22.0 + k * 3.0, -20 - ph * 40.0)
			draw_string(UITheme.font("caps"), zp, "z", HORIZONTAL_ALIGNMENT_LEFT, -1, 14 + k * 3, Color(UITheme.BONE, a * (1.0 - ph)))
		return
	# Comida que le falta: dientecitos encima del agujero / Food still owed: little teeth above the hole
	for i in HUNGER:
		var tp := Vector2(c.x - 14.0 + i * 14.0, c.y - half.y - 16.0)
		var fed := i < _fed
		var tooth := PackedVector2Array([tp + Vector2(-5, -4), tp + Vector2(5, -4), tp + Vector2(0, 5)])
		draw_colored_polygon(PackedVector2Array([tooth[0] + Vector2(-1.5, -1.5), tooth[1] + Vector2(1.5, -1.5), tooth[2] + Vector2(0, 2)]), Color(INK, 0.8 * a))
		draw_colored_polygon(tooth, Color(EYE if fed else Color("f4f0ff", 0.35), a))
	# Dedos agarrados al borde de delante / Fingers gripping the front rim
	if _arm < 0.0:
		for i in 4:
			var fx := c.x - 24.0 + i * 16.0
			var tap := maxf(0.0, sin(_t * 3.0 + i * 0.9)) * 2.0 * (0.0 if i % 2 else 1.0)
			var base := Vector2(fx, c.y + half.y - 4.0)
			var tip := base + Vector2(1.0, 9.0 - tap) * a
			draw_line(base, tip, Color(INK, a), 7.0)
			draw_line(base, tip, Color(SKIN, a), 5.0)
			draw_circle(tip, 2.0, Color("e8e0ff", a))
	else:
		_draw_arm(c)


func _draw_arm(c: Vector2) -> void:
	var out := clampf(_arm / LUNGE, 0.0, 1.0)
	if _arm > LUNGE:
		out = 1.0 - clampf((_arm - LUNGE) / PULL, 0.0, 1.0)
	var to := c.lerp(_arm_to, out)
	var mid := c.lerp(to, 0.5) + Vector2(0, -18.0 * out)
	var pts := PackedVector2Array()
	for i in 9:
		var f := i / 8.0
		pts.append(c.lerp(mid, f).lerp(mid.lerp(to, f), f))
	draw_polyline(pts, INK, 15.0)
	draw_polyline(pts, SKIN, 11.0)
	draw_polyline(pts, SKIN_HI, 3.0)
	# Mano con garras / Clawed hand
	var dir := (to - c).normalized()
	if dir == Vector2.ZERO:
		dir = Vector2.DOWN
	var perp := Vector2(-dir.y, dir.x)
	var closed := clampf((_arm - LUNGE * 0.7) * 6.0, 0.0, 1.0)
	draw_circle(to, 9.0, INK)
	draw_circle(to, 7.0, SKIN)
	for k in [-1.0, 0.0, 1.0]:
		var spread: float = k * (0.7 - 0.5 * closed)
		var d := dir.rotated(spread)
		var f1 := to + d * 7.0
		var f2 := f1 + d.rotated(-0.6 * closed) * 9.0
		draw_line(f1, f2, INK, 4.0)
		draw_line(f1, f2, Color("e8e0ff"), 2.0)
	draw_line(to + perp * 7.0, to + perp * 12.0 + dir * 4.0, INK, 4.0)
