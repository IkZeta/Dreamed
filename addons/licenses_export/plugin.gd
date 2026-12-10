@tool
extends EditorPlugin
## Al exportar, deja una copia de LICENSES.txt junto al ejecutable, para que los avisos de
## licencia se puedan leer sin abrir el juego (y vayan en el depot de Steam).
## On export, leaves a copy of LICENSES.txt next to the executable, so the license notices can be
## read without opening the game (and ship in the Steam depot).

var _exp: LicensesExport


func _enter_tree() -> void:
	_exp = LicensesExport.new()
	add_export_plugin(_exp)


func _exit_tree() -> void:
	remove_export_plugin(_exp)
	_exp = null


class LicensesExport extends EditorExportPlugin:
	var _dir := ""

	func _get_name() -> String:
		return "LicensesExport"

	func _export_begin(_features: PackedStringArray, _is_debug: bool, path: String, _flags: int) -> void:
		_dir = path.get_base_dir()

	func _export_end() -> void:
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
