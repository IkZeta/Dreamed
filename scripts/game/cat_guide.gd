class_name CatGuide
extends Node
## El Gato Siniestro da los consejos dentro del sueño sin meterse en medio: se asoma por la esquina
## de abajo a la izquierda de la pantalla (primero la sonrisa, luego el resto) y lo cuenta en un
## bocadillo pegado al borde. Si Kroker o algún bicho pasan por detrás, se vuelve casi
## transparente; con un clic se despide antes. Si llegan varios consejos seguidos, los dice en
## fila, uno detrás de otro, en vez de pisarse.
## The Sinister Cat gives tips inside the dream without getting in the way: he peeks in from the
## bottom-left corner of the screen (grin first, then the rest) and says it in a bubble hugging the
## edge. If Kroker or a critter passes behind it, it turns almost see-through; a click sends him off
## early. If several tips arrive back to back, he says them in a queue, one after another, instead
## of talking over himself.

const IN := 0.9
const OUT := 1.0
const CAT_SCALE := 0.74      # tamaño del gato en pantalla / the cat's size on screen
const MARGIN := 14.0         # separación del borde / gap from the screen edge
const BUBBLE_W := 400.0
const TYPE_CPS := 60.0       # letras por segundo / letters per second
const QUEUE_MAX := 3
const PLUM := Color("241630")
const PLUM_DARK := Color("140a1c")

var run: Run
var _t := 0.0
var _life := 0.0             # cuánto le queda a este consejo / how long this tip has left
var _age := 0.0
var _out := -1.0             # >= 0: desvaneciéndose / fading away
var _text := ""
var _queue: Array[String] = []
var _ui: CanvasLayer
var _cat: Control
var _bubble: PanelContainer
var _label: RichTextLabel
var _tail: Control
var _tab: PanelContainer
var _pop := 0.0
var _clicks := 0
var _type_t := 0.0
var _see := 1.0              # 1 = opaco; baja si tapa algo / 1 = opaque; drops when it covers something


## Lo que tarda en leerse con calma / How long it takes to read calmly
static func _secs(text: String) -> float:
	return clampf(3.0 + text.length() / 22.0, 5.0, 12.0)


## Hace que aparezca; si ya está hablando, el consejo nuevo espera su turno
## Makes him appear; if he's already talking, the new tip waits its turn
static func appear(r: Run, text: String) -> void:
	for c in r.get_children():
		if c is CatGuide and (c as CatGuide)._out < 0.0:
			var g0 := c as CatGuide
			if g0._text != text and not g0._queue.has(text) and g0._queue.size() < QUEUE_MAX:
				g0._queue.append(text)
			return
	var g := CatGuide.new()
	g.run = r
	g._life = _secs(text)
	g._text = text
	r.add_child(g)
	Audio.play("giver_cat", -14.0)


func _ready() -> void:
	# Todo va en la capa de interfaz, a resolución completa / Everything lives on the UI layer, at full resolution
	_ui = CanvasLayer.new()
	_ui.layer = 5
	add_child(_ui)
	_cat = Control.new()
	_cat.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_cat.draw.connect(_draw_cat)
	_ui.add_child(_cat)
	# Cuerpo del bocadillo: ciruela con borde turquesa y sombra dura, como pixel art
	# Bubble body: plum with a turquoise border and a hard shadow, like pixel art
	_bubble = PanelContainer.new()
	_bubble.theme = UITheme.build()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(PLUM, 0.94)
	sb.border_color = NpcArt.CAT_AURA
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(14)
	sb.shadow_color = Color(PLUM_DARK, 0.7)
	sb.shadow_offset = Vector2(0, 5)
	sb.content_margin_left = 18
	sb.content_margin_right = 18
	sb.content_margin_top = 16
	sb.content_margin_bottom = 12
	_bubble.add_theme_stylebox_override("panel", sb)
	_bubble.mouse_filter = Control.MOUSE_FILTER_STOP
	_bubble.gui_input.connect(_on_click)
	_ui.add_child(_bubble)
	_label = Keywords.label("", 18, UITheme.BONE, "body")
	_label.gui_input.connect(_on_click)
	_bubble.add_child(_label)
	# Piquito hacia su boca, pestaña con su nombre y flechita de «ya está»
	# Tail towards his mouth, name tab and a little "done" arrow
	_tail = Control.new()
	_tail.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tail.draw.connect(_draw_extras)
	_ui.add_child(_tail)
	_tab = PanelContainer.new()
	var tb := StyleBoxFlat.new()
	tb.bg_color = NpcArt.CAT_AURA
	tb.set_corner_radius_all(8)
	tb.content_margin_left = 10
	tb.content_margin_right = 10
	tb.content_margin_top = 2
	tb.content_margin_bottom = 2
	tb.shadow_color = Color(PLUM_DARK, 0.7)
	tb.shadow_offset = Vector2(0, 3)
	_tab.add_theme_stylebox_override("panel", tb)
	_tab.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tab.add_child(UITheme.label("GIVER_CAT_NAME", 14, PLUM_DARK, "caps"))
	_ui.add_child(_tab)
	_say(_text)


func _exit_tree() -> void:
	if is_instance_valid(_ui):
		_ui.queue_free()


## Un clic en el bocadillo: siguiente consejo, o se despide / A click on the bubble: next tip, or he leaves
func _on_click(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and (ev as InputEventMouseButton).pressed and _out < 0.0:
		_life = 0.0
		_bubble.accept_event()


func _say(text: String) -> void:
	_text = text
	Keywords.set_text(_label, text)
	_label.visible_characters = 0
	_type_t = 0.0
	_clicks = 0
	_pop = 0.0
	# Ancho según lo largo que sea: los consejos cortos, en un bocadillo más estrecho
	# Width by length: short tips get a narrower bubble
	_label.custom_minimum_size.x = clampf(150.0 + text.length() * 2.4, 280.0, BUBBLE_W)


func _process(delta: float) -> void:
	_t += delta
	_age += delta
	if _out < 0.0:
		_life -= delta
		if not run.player.alive:
			_queue.clear()
			_life = 0.0
		if _life <= 0.0:
			if _queue.is_empty():
				_out = 0.0
				Audio.play("cat_vanish", -16.0, 0.05)
			else:
				var nxt: String = _queue.pop_front()
				_life = _secs(nxt)
				_say(nxt)
				Audio.play("ui_click", -22.0, 0.1)
	else:
		_out += delta
		if _out >= OUT:
			queue_free()
			return
	# Va escribiendo cuando ya se le ve la cara, con un ronroneo suave cada pocas letras
	# Types out once his face is showing, with a soft purr every few letters
	if _age > 0.35:
		_type_t += delta
		var n := int(_type_t * TYPE_CPS)
		if n < _label.get_total_character_count() and n / 4 > _clicks:
			_clicks = n / 4
			Audio.play("ui_click", -30.0, 0.25)
		_label.visible_characters = n
	var a := clampf((_age - 0.25) / 0.3, 0.0, 1.0)
	if _out >= 0.0:
		a = clampf(1.0 - _out / (OUT * 0.5), 0.0, 1.0)
	_place(a, delta)
	_cat.queue_redraw()


## Dónde va cada cosa; si tapa a Kroker o a algún bicho, se aclara
## Where everything goes; if it covers Kroker or a critter, it fades out
func _place(alpha: float, delta: float) -> void:
	var vp := run.get_viewport().get_visible_rect().size
	_cat.size = vp
	_tail.size = vp
	_bubble.reset_size()
	var sz := _bubble.size
	var mouth := _mouth(vp)
	var x := mouth.x + 46.0
	var y := vp.y - MARGIN - sz.y
	# Saltito al aparecer (cada consejo nuevo) / Pop when appearing (every new tip)
	_pop = minf(1.0, _pop + delta * 5.0)
	var sc := 0.75 + 0.25 * (1.0 - pow(1.0 - _pop, 3.0)) + 0.05 * sin(_pop * PI)
	var base := Vector2(x, clampf(mouth.y, y + 22.0, y + sz.y - 22.0))
	_bubble.pivot_offset = base - Vector2(x, y)
	_bubble.scale = Vector2(sc, sc)
	_bubble.position = Vector2(x, y).round()
	# ¿Tapa algo? Kroker cuenta mucho; los bichos, algo / Covering anything? Kroker matters a lot; critters, some
	var cover := Rect2(Vector2(MARGIN, y), Vector2(x + sz.x - MARGIN, vp.y - y)).grow(30.0)
	var want := 1.0
	if cover.has_point(_on_screen(run.player, -40.0)):
		want = 0.22
	else:
		for e in run._actors.get_children():
			if e is Enemy and cover.has_point(_on_screen(e as Node2D, -20.0)):
				want = 0.45
				break
	_see = move_toward(_see, want, delta * 3.0)
	var shown := alpha * _see
	_bubble.modulate.a = shown
	_cat.modulate.a = alpha * lerpf(0.4, 1.0, _see)
	_tab.reset_size()
	_tab.position = _bubble.position + Vector2(18, -_tab.size.y * 0.55)
	_tab.pivot_offset = base - _tab.position
	_tab.scale = _bubble.scale
	_tab.modulate.a = shown
	_tail.set_meta("base", base)
	_tail.set_meta("tip", mouth + Vector2(16.0, 0.0))
	_tail.modulate.a = shown * clampf((_pop - 0.3) / 0.4, 0.0, 1.0)
	_tail.queue_redraw()


## Dónde está algo del mundo en la pantalla / Where something in the world is on screen
func _on_screen(n: Node2D, up: float) -> Vector2:
	return (n.get_global_transform_with_canvas() * Vector2(0, up)) * float(Run.PIXEL_SHRINK)


## Transformación del dibujo del gato: tumbado en la esquina, mirando al bocadillo
## Transform for the cat drawing: lounging in the corner, looking at the bubble
func _cat_xf(vp: Vector2) -> Transform2D:
	return Transform2D(0.0, Vector2(-CAT_SCALE, CAT_SCALE), 0.0, Vector2(MARGIN + 190.0 * CAT_SCALE, vp.y - MARGIN + 4.0 - 288.0 * CAT_SCALE))


func _mouth(vp: Vector2) -> Vector2:
	return _cat_xf(vp) * (Vector2(100, 214 - 34) + NpcArt.CAT_FACE)


func _draw_cat() -> void:
	# Aparece la sonrisa, luego el cuerpo; al irse, al revés / The grin appears, then the body; leaving, the reverse
	var body := clampf((_age - 0.35) / (IN - 0.35), 0.0, 1.0)
	var face := clampf(_age / 0.35, 0.0, 1.0)
	if _out >= 0.0:
		body = minf(body, clampf(1.0 - _out / (OUT * 0.6), 0.0, 1.0))
		face = clampf(1.0 - (_out - OUT * 0.5) / (OUT * 0.5), 0.0, 1.0)
	var talking := _out < 0.0 and _label != null and _label.visible_characters < _label.get_total_character_count()
	NpcArt.draw(_cat, _cat_xf(_cat.size), "cat", _t, {"body": body, "face": face, "talk": talking})


func _draw_extras() -> void:
	var tip: Vector2 = _tail.get_meta("tip", Vector2.ZERO)
	var base: Vector2 = _tail.get_meta("base", Vector2.ZERO)
	# Piquito hacia la boca, saliendo del borde izquierdo del bocadillo
	# Tail towards the mouth, coming out of the bubble's left edge
	var dir := (tip - base).normalized()
	var perp := Vector2(-dir.y, dir.x)
	var a := base + perp * 12.0 - dir * 4.0
	var b := base - perp * 12.0 - dir * 4.0
	var mid := base.lerp(tip, 0.5)
	var pts := PackedVector2Array([a, mid + perp * 4.0, tip, mid - perp * 3.0, b])
	_tail.draw_colored_polygon(pts, Color(PLUM, 0.94))
	_tail.draw_polyline(PackedVector2Array([a + dir * 3.0, pts[1], tip, pts[3], b + dir * 3.0]), NpcArt.CAT_AURA, 3.0)
	var r := _bubble.get_rect()
	# Flechita que bota cuando ha terminado; si hay más en cola, puntitos de «sigue»
	# A little arrow bobbing once he's done; if more are queued, "more" dots
	if _label.visible_characters >= _label.get_total_character_count() and _label.get_total_character_count() > 0:
		var c := r.end - Vector2(20, 14 - absf(sin(_t * 5.0)) * 3.0)
		_tail.draw_colored_polygon(PackedVector2Array([c + Vector2(-6, -4), c + Vector2(6, -4), c + Vector2(0, 3)]), NpcArt.CAT_AURA)
		for k in _queue.size():
			_tail.draw_rect(Rect2(c + Vector2(-22.0 - k * 9.0, -3.0), Vector2(4, 4)), Color(NpcArt.CAT_AURA, 0.7))
	# Motitas de estrella en las esquinas, como en su pelo / Star specks at the corners, like in his fur
	for k in 3:
		var p := r.position + Vector2(r.size.x - 16.0 - k * 9.0, 9.0)
		_tail.draw_rect(Rect2(p, Vector2(2, 2)), Color(NpcArt.CAT_AURA, 0.35 + 0.35 * sin(_t * 3.0 + k)))
