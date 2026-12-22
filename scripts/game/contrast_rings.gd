class_name ContrastRings
extends Node2D
## Alto contraste (accesibilidad): un aro claro a los pies de Kroker y uno del color de peligro a los
## de cada enemigo, dibujados en el suelo, debajo de los personajes.
## High contrast (accessibility): a light ring at Kroker's feet and a danger-coloured one at each
## enemy's, drawn on the floor, under the characters.

var run: Run


func _process(_delta: float) -> void:
	visible = Settings.high_contrast
	if visible:
		queue_redraw()


func _draw() -> void:
	if run == null or run.player == null:
		return
	var warn := Settings.warning_color()
	for e: Node in run.enemies.get_children():
		if e is Enemy and (e as Enemy).is_targetable():
			_ring((e as Enemy).global_position, (e as Enemy).radius + 8.0, warn)
	if run.player.visible and run.player.alive:
		_ring(run.player.global_position, 36.0, Color("8ff6ff"))


func _ring(at: Vector2, r: float, col: Color) -> void:
	draw_set_transform(at, 0.0, Vector2(1.0, 0.45))
	draw_circle(Vector2.ZERO, r, Color(col, 0.28))
	draw_arc(Vector2.ZERO, r, 0.0, TAU, 28, col, 5.0)
	draw_set_transform(Vector2.ZERO)
