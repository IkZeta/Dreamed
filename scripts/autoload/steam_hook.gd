extends Node
## Puente con Steam (GodotSteam). Es opcional: si la extensión GodotSteam no está instalada, o el
## App ID está a 0, o Steam no está abierto, no hace nada y el juego funciona igual.
## Hace dos cosas: abre Steam al arrancar y pasa a Steam los logros del juego (los que se
## consiguen ahora y los que ya estaban conseguidos de antes). Cada logro de Steam se llama como
## en el juego, en mayúsculas y con «ACH_» delante (first_dream -> ACH_FIRST_DREAM); la lista para
## dar de alta en Steamworks está en docs/steam_achievements.csv (tools/steam_achievements.gd).
## El guardado en la nube no necesita código: se configura como Steam Auto-Cloud (ver README).
## Bridge to Steam (GodotSteam). Optional: if the GodotSteam extension isn't installed, the App ID
## is 0 or Steam isn't running, it does nothing and the game works the same.
## It does two things: opens Steam on start and passes the game's achievements on to Steam (new
## ones and the ones already earned before). Each Steam achievement is named like in the game,
## upper-case with "ACH_" in front (first_dream -> ACH_FIRST_DREAM); the list to register in
## Steamworks is docs/steam_achievements.csv (tools/steam_achievements.gd).
## Cloud saves need no code: they're set up as Steam Auto-Cloud (see README).

const APP_ID_SETTING := "dreamed/steam_app_id"

var on := false
var _steam: Object


static func api_name(id: String) -> String:
	return "ACH_" + id.to_upper()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	var app_id := int(ProjectSettings.get_setting(APP_ID_SETTING, 0))
	if app_id <= 0 or not Engine.has_singleton("Steam"):
		return
	_steam = Engine.get_singleton("Steam")
	var res: Variant = _steam.call("steamInitEx", app_id, false)
	var status := int(res.get("status", -1)) if res is Dictionary else -1
	if status != 0:
		print("Steam: no disponible / not available (%s)" % (res.get("verbal", "?") if res is Dictionary else str(res)))
		return
	on = true
	set_process(true)
	Progress.achievement_unlocked.connect(_on_achievement)
	_sync_all.call_deferred()


func _process(_delta: float) -> void:
	_steam.call("run_callbacks")


## Pasa a Steam los logros que ya estaban conseguidos (p. ej., de antes de instalar desde Steam)
## Passes to Steam the achievements already earned (e.g. from before installing through Steam)
func _sync_all() -> void:
	var changed := false
	for a: Dictionary in Progress.ACHIEVEMENTS:
		if Progress.has_achieved(a["id"]):
			changed = _award(a["id"]) or changed
	if changed:
		_steam.call("storeStats")


func _on_achievement(id: String) -> void:
	if _award(id):
		_steam.call("storeStats")


func _award(id: String) -> bool:
	var got: Variant = _steam.call("getAchievement", api_name(id))
	if got is Dictionary and got.get("achieved", false):
		return false
	return bool(_steam.call("setAchievement", api_name(id)))
