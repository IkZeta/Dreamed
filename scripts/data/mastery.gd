class_name Mastery
extends RefCounted
## Maestría de los pijamas: cada pijama tiene tres objetivos que se cumplen jugando con él como
## arma principal (no en el entrenamiento ni en el modo Dios). Cada objetivo cumplido desbloquea un
## color nuevo de ese pijama, que se cambia en el armario del plano astral. Los contadores van en
## Progress.stats ("m_<pijama>_<clave>") y sobreviven entre partidas.
## Pajama mastery: each pajama has three goals you meet by playing with it as your main weapon (not
## in training or god mode). Every goal met unlocks a new colour of that pajama, switched in the
## astral plane's wardrobe. Counters live in Progress.stats ("m_<pajama>_<key>") and persist.

## Los tres objetivos de cada pijama: llegar hondo, tirar enemigos por agujeros y uno propio.
## "best" = el récord cuenta (no se suma) / "best" = the record counts (not added up).
const GOALS := {
	"bat": [["depth", 10, true], ["falls", 120, false], ["heavy_falls", 40, false]],
	"shield": [["depth", 10, true], ["falls", 120, false], ["parry", 30, false]],
	"book": [["depth", 10, true], ["falls", 80, false], ["heavy_falls", 25, false]],
	"vacuum": [["depth", 10, true], ["falls", 150, false], ["vacuum_falls", 60, false]],
	"finger": [["depth", 10, true], ["falls", 100, false], ["crits", 150, false]],
	"teddy": [["depth", 10, true], ["falls", 100, false], ["clumps", 10, false]],
	"ball": [["depth", 10, true], ["falls", 120, false], ["parry", 25, false]],
	"laptop": [["depth", 10, true], ["falls", 100, false], ["turret_lv", 4, true]],
	"boots": [["depth", 10, true], ["falls", 150, false], ["reflect", 30, false]],
	"druid": [["depth", 10, true], ["falls", 150, false], ["shifts", 120, false]],
	"yoyo": [["depth", 10, true], ["falls", 150, false], ["yank_falls", 40, false]],
}
const SKINS := 3


static func _weapon() -> String:
	if GameState.training or GameState.god_mode:
		return ""
	return GameState.selected_character if GOALS.has(GameState.selected_character) else ""


static func _goal(w: String, key: String) -> Array:
	for g: Array in GOALS.get(w, []):
		if g[0] == key:
			return g
	return []


static func value(w: String, key: String) -> int:
	return int(Progress.stats.get("m_%s_%s" % [w, key], 0))


static func is_done(w: String, i: int) -> bool:
	var g: Array = GOALS[w][i]
	return value(w, g[0]) >= int(g[1])


static func done_count(w: String) -> int:
	if not GOALS.has(w):
		return 0
	var n := 0
	for i in GOALS[w].size():
		if is_done(w, i):
			n += 1
	return n


## Suma (o mejora el récord de) un contador del pijama puesto / Adds to (or beats the record of) the worn pajama's counter
static func note(key: String, amount := 1) -> void:
	var w := _weapon()
	if w == "":
		return
	var g := _goal(w, key)
	if g.is_empty():
		return
	var before := done_count(w)
	var k := "m_%s_%s" % [w, key]
	var now := maxi(value(w, key), amount) if g[2] else value(w, key) + amount
	if now == value(w, key):
		return
	Progress.stats[k] = now
	if done_count(w) > before:
		Progress.save_progress()
		var head := tr_s("MASTERY_DONE")
		var body := tr_s("MASTERY_NEW_COLOR") % [done_count(w), SKINS]
		Progress.note(head, body, UITheme.GOLD, 4.0, "mastery")


static func tr_s(key: String) -> String:
	return TranslationServer.translate(key)


## Texto de un objetivo con su progreso / A goal's text with its progress
static func goal_text(w: String, i: int) -> String:
	var g: Array = GOALS[w][i]
	var key: String = g[0]
	var n := int(g[1])
	var txt := tr_s("MASTERY_" + key.to_upper()).replace("{n}", str(n))
	if is_done(w, i):
		return txt
	return "%s (%d/%d)" % [txt, mini(value(w, key), n), n]


## El color elegido para un pijama (0 = el de siempre) / The colour picked for a pajama (0 = the usual)
static func skin(w: String) -> int:
	return clampi(int(Progress.stats.get("skin_" + w, 0)), 0, done_count(w))


## Pasa al siguiente color desbloqueado; devuelve el nuevo / Moves to the next unlocked colour; returns the new one
static func cycle_skin(w: String) -> int:
	var n := done_count(w)
	if n == 0:
		return 0
	var s := (skin(w) + 1) % (n + 1)
	Progress.stats["skin_" + w] = s
	Progress.save_progress()
	return s
