class_name DiaryPage
extends Node2D
## Páginas perdidas del diario de Kroker: muy de vez en cuando aparece en un sueño una hoja
## arrugada flotando. Al pasar por encima, Kroker la recoge. Cada una cuenta algo de su vida
## despierto que explica de dónde sale alguien del sueño. Se guardan en el álbum (sección Páginas)
## y, con todas, el monólogo del sueño 20 y el diario final cambian un poco.
## Kroker's lost diary pages: now and then a crumpled sheet appears floating in a dream. Walking
## over it, Kroker picks it up. Each one tells something about his waking life that explains where
## someone in the dream comes from. They're kept in the album (Pages section) and, with all of
## them, the dream-20 monologue and the final diary change a little.

const COUNT := 10
const CHANCE := 0.16          # por sueño en que puede salir / per dream where it can show up
const PER_RUN := 2
const PICK_R := 46.0
const INK := Color("1a1024")
const PAPER := Color("f4ecd8")

var run: Run
var page := 1
var _t := 0.0
var _taken := -1.0


static func found(n: int) -> bool:
	return Progress.has_sticker("page", str(n))


static func found_count() -> int:
	var c := 0
	for n in range(1, COUNT + 1):
		if found(n):
			c += 1
	return c


static func all_found() -> bool:
	return found_count() >= COUNT


## La siguiente que falta, en orden de la historia (0 si ya están todas)
## The next missing one, in story order (0 if they're all found)
static func next_missing() -> int:
	for n in range(1, COUNT + 1):
		if not found(n):
			return n
	return 0


static func _this_run() -> int:
	var c := 0
	for s: Array in GameState.new_stickers:
		if s[0] == "page":
			c += 1
	return c


## Puede que salga una en este sueño: lo decide y la coloca al rato
## Maybe one shows up this dream: decides it and places it after a while
static func maybe_spawn(r: Run, depth: int) -> void:
	if GameState.training or GameState.god_mode or depth < 2 or r._wave.get("boss", false):
		return
	if next_missing() == 0 or _this_run() >= PER_RUN or randf() > CHANCE:
		return
	r.get_tree().create_timer(randf_range(8.0, 18.0), false).timeout.connect(func() -> void:
		if not is_instance_valid(r) or not r.running or not r.player.alive:
			return
		var p := DiaryPage.new()
		p.run = r
		p.page = next_missing()
		var view := r.view_rect().grow(-140.0)
		var at := r.player.global_position
		for tries in 20:
			var c := Vector2(randf_range(view.position.x, view.end.x), randf_range(view.position.y, view.end.y))
			c = r.clamp_to_arena(c, 30.0)
			if c.distance_to(r.player.global_position) > 260.0 and r.hole_at(c, 30.0, Vector2.ZERO) == Vector2.INF:
				at = c
				break
		p.position = at
		r.world.add_child(p)
		Audio.play_at("page_pickup", at, -14.0))


func _process(delta: float) -> void:
	_t += delta
	if _taken >= 0.0:
		_taken += delta
		if _taken > 0.6:
			queue_free()
		queue_redraw()
		return
	if not run.running:
		queue_redraw()
		return
	if run.player.alive and run.player.global_position.distance_to(global_position) < PICK_R:
		_take()
	queue_redraw()


func _take() -> void:
	_taken = 0.0
	if Progress.sticker("page", str(page)):
		GameState.new_stickers.append(["page", str(page)])
	Audio.play("page_pickup", -4.0)
	run.fx.text(global_position + Vector2(0, -70), TranslationServer.translate("PAGE_FOUND") % [found_count(), COUNT], Color("f4ecd8"), 22, true)
	run.fx.ring(global_position + Vector2(0, -30), 30.0, Color("ffe3a3"), 0.5, 2.0)
	Progress.note(TranslationServer.translate("PAGE_FOUND_HEAD"), TranslationServer.translate("DIARY_PAGE_TITLE") % page, Color("f4ecd8"), 3.0, "")


func _draw() -> void:
	var a := 1.0
	var lift := 0.0
	if _taken >= 0.0:
		a = 1.0 - _taken / 0.6
		lift = _taken * 90.0
	var bob := sin(_t * 2.2) * 4.0 - 30.0 - lift
	# Sombra y halo / Shadow and glow
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.35))
	draw_circle(Vector2.ZERO, 14.0, Color(0.05, 0.02, 0.12, 0.25 * a))
	draw_set_transform(Vector2.ZERO)
	draw_texture_rect(DreamBackground.soft_texture(), Rect2(Vector2(-34, bob - 34), Vector2(68, 68)), false, Color(1.0, 0.92, 0.7, (0.35 + 0.15 * sin(_t * 4.0)) * a))
	# La hoja, un poco arrugada y girando despacio / The sheet, a bit crumpled and slowly turning
	var rot := sin(_t * 1.3) * 0.25
	draw_set_transform(Vector2(0, bob), rot, Vector2(0.75 + 0.25 * absf(cos(_t * 0.9)), 1.0))
	var sheet := PackedVector2Array([Vector2(-11, -14), Vector2(9, -15), Vector2(12, -2), Vector2(10, 14), Vector2(-10, 15), Vector2(-12, 1)])
	var outl := PackedVector2Array()
	for p in sheet:
		outl.append(p * 1.15)
	draw_colored_polygon(outl, Color(INK, a))
	draw_colored_polygon(sheet, Color(PAPER, a))
	draw_colored_polygon(PackedVector2Array([Vector2(9, -15), Vector2(12, -2), Vector2(4, -8)]), Color(PAPER.darkened(0.15), a))
	for k in 4:
		var y := -8.0 + k * 5.0
		draw_line(Vector2(-8, y), Vector2(7 - (k % 2) * 4, y + 0.5), Color("8fa8d8", 0.8 * a), 1.0)
	draw_line(Vector2(-6, -13), Vector2(-6, 14), Color("e88a8a", 0.7 * a), 1.0)
	draw_set_transform(Vector2.ZERO)
	# Destellos / Sparkles
	for k in 3:
		var ph := fmod(_t * 0.8 + k * 0.33, 1.0)
		var sp := Vector2(cos(k * 2.1 + _t) * 18.0, bob - 10.0 - ph * 26.0)
		draw_rect(Rect2(sp, Vector2(2, 2)), Color(1.0, 0.95, 0.75, (1.0 - ph) * a))
