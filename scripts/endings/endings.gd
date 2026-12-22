class_name Endings
extends RefCounted
## Los finales tras vencer a Evil Ad: cuál toca según cómo has jugado y su cinemática.
## The endings after beating Evil Ad: which one you get depending on how you've played, and its cutscene.
##
## - "alone": ninguna amistad al máximo. Kroker vive su vida entera solo.
##   "alone": no friendship at its maximum. Kroker lives his whole life alone.
## - "stolk", "ad", "lilkey", "svinho", "superk", "pinche": esa amistad, y ninguna más, al máximo.
##   Acaba pareciéndose demasiado a su único amigo.
##   that friendship, and no other, at its maximum. He ends up too much like his only friend.
## - "": en cualquier otro caso, el despertar tranquilo de siempre.
##   "": in any other case, the usual peaceful waking.

const FRIENDS := ["stolk", "ad", "lilkey", "svinho", "superk", "pinche"]


static func pick() -> String:
	var best := []
	for id: String in Progress.friendship:
		if Progress.friend_level(id) >= Progress.FRIEND_MAX:
			best.append(id)
	if best.is_empty():
		return "alone"
	return best[0] if best.size() == 1 and best[0] in FRIENDS else ""


## La cinemática del final, o null si no tiene / The ending's cutscene, or null if it has none
static func make(id: String) -> LifeEnding:
	match id:
		"alone":
			return LifeEnding.new(LonelyStage.new())
		"stolk":
			return LifeEnding.new(StolkStage.new())
		"ad":
			return LifeEnding.new(AdStage.new())
		"lilkey":
			return LifeEnding.new(LilKeyStage.new())
		"svinho":
			return LifeEnding.new(SvinhoStage.new())
		"superk":
			return LifeEnding.new(SuperKStage.new())
		"pinche":
			return LifeEnding.new(PincheStage.new())
	return null
