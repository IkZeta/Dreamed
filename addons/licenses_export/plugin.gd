@tool
extends EditorPlugin
## Al exportar, deja una copia de LICENSES.txt junto al ejecutable, para que los avisos de
## licencia se puedan leer sin abrir el juego (y vayan en el depot de Steam).
## On export, leaves a copy of LICENSES.txt next to the executable, so the license notices can be
## read without opening the game (and ship in the Steam depot).
##
## Además quita del juego exportado las cargas automáticas que solo sirven en el editor
## (MCPRuntime, del plugin Godot MCP): sin esto el juego exportado buscaría un script que no va
## dentro (addons/ se excluye) o, peor, se conectaría a un servidor MCP local. Solo cambia los
## ajustes mientras dura la exportación; project.godot no se toca.
## It also drops editor-only autoloads (MCPRuntime, from the Godot MCP plugin) from the exported
## game: otherwise the export would look for a script that isn't shipped (addons/ is excluded)
## or, worse, connect to a local MCP server. Settings only change while exporting;
## project.godot is left alone.

var _exp: LicensesExport


func _enter_tree() -> void:
	_exp = LicensesExport.new()
	add_export_plugin(_exp)


func _exit_tree() -> void:
	remove_export_plugin(_exp)
	_exp = null


class LicensesExport extends EditorExportPlugin:
	const EDITOR_ONLY_AUTOLOADS: Array[String] = ["MCPRuntime"]

	var _dir := ""
	var _hidden := {}

	func _get_name() -> String:
		return "LicensesExport"

	func _export_begin(_features: PackedStringArray, _is_debug: bool, path: String, _flags: int) -> void:
		_dir = path.get_base_dir()
		_hidden.clear()
		for n: String in EDITOR_ONLY_AUTOLOADS:
			var key := "autoload/" + n
			if ProjectSettings.has_setting(key):
				_hidden[key] = ProjectSettings.get_setting(key)
				ProjectSettings.set_setting(key, null)

	func _export_end() -> void:
		for key: String in _hidden:
			ProjectSettings.set_setting(key, _hidden[key])
		_hidden.clear()
		if _dir.is_empty():
			return
		var src := ProjectSettings.globalize_path("res://LICENSES.txt")
		var dst := ProjectSettings.globalize_path(_dir).path_join("LICENSES.txt")
		if not _dir.is_absolute_path():
			dst = ProjectSettings.globalize_path("res://").path_join(_dir).path_join("LICENSES.txt")
		var err := DirAccess.copy_absolute(src, dst)
		if err != OK:
			push_warning("LICENSES.txt no se pudo copiar / could not be copied: %s" % error_string(err))
		_dir = ""
