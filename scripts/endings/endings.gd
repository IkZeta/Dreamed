class_name Endings
extends RefCounted
## Los finales tras vencer a Evil Ad: cuál toca según cómo has jugado y su cinemática.
## The endings after beating Evil Ad: which one you get depending on how you've played, and its cutscene.
##
## - "alone": ninguna amistad al máximo. Kroker vive su vida entera solo.
##   "alone": no friendship at its maximum. Kroker lives his whole life alone.
## - "": alguna amistad al máximo; de momento, el despertar tranquilo de siempre.
##   "": some friendship at its maximum; for now, the usual peaceful waking.


static func pick() -> String:
	for id: String in Progress.friendship:
		if Progress.friend_level(id) >= Progress.FRIEND_MAX:
			return ""
	return "alone"


## La cinemática del final, o null si no tiene / The ending's cutscene, or null if it has none
static func make(id: String) -> LonelyEnding:
	return LonelyEnding.new() if id == "alone" else null
