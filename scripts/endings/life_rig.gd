class_name LifeRig
extends RefCounted
## Esqueleto de perfil del final solitario: coloca las piezas de tools/ending_art.py. Los pies pisan
## de verdad (cinemática inversa de cadera, rodilla y tobillo), así que no patinan sobre el suelo.
## Sirve para Kroker en todas sus edades y para la gente que se cruza.
## Profile skeleton for the lonely ending: places the parts from tools/ending_art.py. The feet really
## plant (hip, knee and ankle inverse kinematics), so they don't skate over the ground. Used for
## Kroker at every age and for the passers-by.

const STANCE := 0.6          # parte del ciclo con el pie en el suelo / share of the cycle with the foot on the ground
const SIT_LEAN := 0.14
const FAR := Color(0.76, 0.73, 0.82)
## El reloj de la escena y la inercia de cada figura ("key"): los huesos persiguen a su postura como
## muelles, así nada salta de golpe y la cabeza, los brazos y el pelo llegan un poco después que el cuerpo
## The scene's clock and each figure's inertia ("key"): bones chase their pose like springs, so nothing
## snaps and the head, arms and hair arrive a little after the body
static var clock := 0.0
static var _soft := {}
static var hands := {}      # dónde ha quedado la mano de cada uno / where each one's hand ended up
static var heads := {}      # y la cabeza: para apoyar cosas en ella / and the head: to rest things on it
static var _tex := {}
static var _asked := {}


static func tex(part: String) -> Texture2D:
	if not _tex.has(part):
		var path := "res://assets/ending/%s.png" % part
		_tex[part] = ResourceLoader.load_threaded_get(path) if _asked.has(part) else load(path)
	return _tex[part]


## Va cargando los dibujos por detrás, para que no haya tirones / Loads the drawings in the background, so there are no hitches
static func preload_all() -> void:
	for part: String in EndingParts.AT:
		if not _tex.has(part) and not _asked.has(part):
			_asked[part] = true
			ResourceLoader.load_threaded_request("res://assets/ending/%s.png" % part)


## Suelta la memoria al acabar / Frees the memory when it's over
static func free_all() -> void:
	for part: String in _asked:
		if not _tex.has(part):
			ResourceLoader.load_threaded_get("res://assets/ending/%s.png" % part)
	_asked.clear()
	_tex.clear()
	_soft.clear()
	hands.clear()
	heads.clear()


## Lleva el muelle "bone" hacia "to"; w es lo tenso que está y z lo que se frena (menos de 1, se pasa y vuelve)
## Drives spring "bone" towards "to"; w is how tight it is and z how damped (below 1, it overshoots and settles)
static func _spring(m: Dictionary, bone: String, to: float, w: float, z: float, turn := false) -> float:
	var dt: float = m["dt"]
	if not m.has(bone) or dt < 0.0:
		m[bone] = Vector2(to, 0.0)
	var v: Vector2 = m[bone]
	if turn:                 # por el lado corto / the short way round
		v.x = to - wrapf(to - v.x, -PI, PI)
	var n := ceili(dt * 240.0)
	for i in n:
		v.y += ((to - v.x) * w * w - 2.0 * z * w * v.y) * dt / n
		v.x += v.y * dt / n
	m[bone] = v
	return v.x


## La inercia de una figura; si el tiempo ha dado un salto, vuelve a empezar quieta
## A figure's inertia; if time has jumped, it starts over at rest
static func _motion(o: Dictionary) -> Dictionary:
	if not o.has("key"):
		return {"dt": -1.0}
	var m: Dictionary = _soft.get_or_add(o["key"], {"at": -99.0})
	var dt: float = clock - float(m["at"])
	m["dt"] = dt if dt >= 0.0 and dt < 0.15 else -1.0
	m["at"] = clock
	return m


## La cabeza, con el pelo que se queda atrás: se dibuja por franjas y las de arriba se corren "bend"
## The head, with the hair trailing: drawn in strips, the upper ones shifted by "bend"
static func _put_head(ci: CanvasItem, part: String, xf: Transform2D, bend: float, r: float, mod: Color) -> void:
	if absf(bend) < 0.05:
		put(ci, part, xf, mod)
		return
	var tx := tex(part)
	var dim := tx.get_size() / EndingParts.D
	var off: Vector2 = EndingParts.AT[part] / EndingParts.D
	ci.draw_set_transform_matrix(xf)
	const N := 14
	for i in N:
		var a := float(i) / N
		var b := float(i + 1) / N
		var ya := off.y + dim.y * a
		var yb := off.y + dim.y * b
		var da := bend * pow(clampf((-ya - r * 1.1) / r, 0.0, 1.6), 1.6)
		var db := bend * pow(clampf((-yb - r * 1.1) / r, 0.0, 1.6), 1.6)
		ci.draw_polygon(PackedVector2Array([Vector2(off.x + da, ya), Vector2(off.x + dim.x + da, ya), Vector2(off.x + dim.x + db, yb), Vector2(off.x + db, yb)]),
			PackedColorArray([mod]), PackedVector2Array([Vector2(0, a), Vector2(1, a), Vector2(1, b), Vector2(0, b)]), tx)


static func put(ci: CanvasItem, part: String, xf: Transform2D, mod := Color.WHITE) -> void:
	ci.draw_set_transform_matrix(xf * Transform2D(0.0, Vector2.ONE / EndingParts.D, 0.0, Vector2.ZERO))
	ci.draw_texture(tex(part), EndingParts.AT[part], mod)


## Cuánto se avanza en un ciclo de dos pasos / How far a two-step cycle moves him
static func cycle_len(stride: float) -> float:
	return 2.0 * stride / STANCE


## Dónde está un tobillo en el punto u del ciclo: x, altura e inclinación del pie
## Where an ankle is at point u of the cycle: x, height and foot pitch
static func _foot(u: float, stride: float, lift: float) -> Vector3:
	u = fposmod(u, 1.0)
	if u < STANCE:
		var k := u / STANCE
		var heel := smoothstep(0.68, 1.0, k)
		return Vector3(lerpf(stride, -stride, k), -heel * 6.0, 0.55 * heel - 0.22 * (1.0 - smoothstep(0.0, 0.12, k)))
	var w := (u - STANCE) / (1.0 - STANCE)
	return Vector3(lerpf(-stride, stride, smoothstep(0.0, 1.0, w)), -6.0 * (1.0 - w) - lift * sin(w * PI), lerpf(0.55, -0.22, w))


## Dónde queda la base del cuello en reposo, respecto a los pies: la cámara la sigue
## Where the base of the neck rests, relative to the feet: the camera follows it
static func neck_rest(who: String, o: Dictionary) -> Vector2:
	var bn: Array = o["bones"]
	var kx: float = bn[0] / EndingParts.BONES[who][0]
	var sit: float = o.get("sit", 0.0)
	var lie: float = o.get("lie", 0.0)
	var hip := Vector2(0, -7.0 * kx - (float(bn[3]) + float(bn[4])) * 0.988).lerp(Vector2(0, -float(o.get("seat", 58.0))), maxf(sit, lie))
	return hip + Vector2(0, -float(bn[0])).rotated(o.get("torso", lerpf(lerpf(o["lean"], SIT_LEAN, sit), -PI / 2.0, lie)))


## o: bones [torso, brazo, antebrazo, muslo, espinilla], stride, lift, phase (0..1), mv (0..1 andando),
## lean, droop (cabeza), sit, lie, seat (altura de la cadera sentado), arms, hold, eyes, tint, head, hscale, run
static func draw(ci: CanvasItem, who: String, at: Vector2, o: Dictionary) -> void:
	var own: Array = EndingParts.BONES[who]
	var bn: Array = o.get("bones", own)
	var kx: float = bn[0] / own[0]
	var m := _motion(o)
	var stiff: float = o.get("stiff", 1.0)      # más tenso para los gestos secos: cortar, batir / tighter for sharp gestures: chopping, whisking
	# Se da la vuelta: el cuerpo se estrecha, pasa y se abre hacia el otro lado / Turning round: the body narrows, passes and opens up the other way
	var turned := clampf(_spring(m, "face", o.get("face", 1.0), 24.0, 0.9), -1.0, 1.0)
	var face := (1.0 if turned >= 0.0 else -1.0) * lerpf(0.6, 1.0, smoothstep(0.0, 0.9, absf(turned)))
	var turning := 1.0 - absf(turned)
	var size: float = o.get("size", 1.0)
	var tint: Color = o.get("tint", Color.WHITE)
	var dark := Color(tint.r * FAR.r, tint.g * FAR.g, tint.b * FAR.b, tint.a)
	var base := Transform2D(0.0, Vector2(face * size, size), 0.0, at) * Transform2D(float(o.get("tilt", 0.0)), Vector2.ZERO)
	var g: float = o.get("phase", 0.0)
	var mv: float = o.get("mv", 1.0)
	var stride: float = o.get("stride", 18.0)
	var lift: float = o.get("lift", 7.0)
	var sit: float = o.get("sit", 0.0)
	var lie: float = o.get("lie", 0.0)
	var run: float = o.get("run", 0.0)
	var t: float = o.get("t", 0.0)
	var ankle := 7.0 * kx
	var leg: float = bn[3] + bn[4]
	# La cadera sube y baja con los pasos; quieto, respira / The hip rises and falls with the steps; standing, he breathes
	var bob := (cos(g * TAU * 2.0) * 1.9 + 1.9) * mv + sin(t * 1.6) * 0.5 * (1.0 - mv)
	var hip := Vector2(0, -ankle - leg * (0.988 - 0.03 * run) + bob - absf(sin(g * TAU)) * 7.0 * run)
	hip = hip.lerp(Vector2(0, -float(o.get("seat", 58.0))), maxf(sit, lie))
	hip.y += float(o.get("crouch", 0.0))      # se agacha: las rodillas doblan solas / he crouches: the knees bend by themselves
	hip.x += sin(g * TAU * 2.0 + 0.9) * 1.3 * mv
	var lean: float = lerpf(float(o.get("lean", 0.1)) + sin(g * TAU * 2.0 + 0.6) * 0.012 * mv + sin(t * 1.6) * 0.008 + 0.13 * run, SIT_LEAN, sit)
	lean = lerpf(lean, -PI / 2.0, lie)
	# "torso" y "nod" mandan sobre el resto: para incorporarse, las piernas, la espalda y la cabeza van cada una a su ritmo
	# "torso" and "nod" override the rest: to sit up, legs, back and head each move at their own pace
	lean = _spring(m, "lean", o.get("torso", lean), 24.0 * stiff, 0.72)
	var laugh: float = o.get("laugh", 0.0)      # la risa le sacude los hombros / laughter shakes his shoulders
	var ha := absf(sin(t * 10.5)) * laugh
	var back := clampf(-lean / (PI * 0.5), 0.0, 1.0)      # cuánto está recostado / how far he's lying back
	var legs := []
	for i in 2:
		var f := _foot(g + 0.5 * i, stride, lift + 16.0 * run)
		var idle := Vector3(3.0 if i == 0 else -5.0, 0, 0)
		f = idle.lerp(f, mv)
		var to := Vector2(f.x, -ankle + f.y) - hip
		var l1: float = bn[3]
		var l2: float = bn[4]
		var d := clampf(to.length(), absf(l1 - l2) + 1.0, l1 + l2 - 0.2)
		var dir := atan2(-to.x, to.y)             # 0 = recto abajo, negativo = delante / 0 = straight down, negative = forward
		var bend := acos(clampf((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0))
		var th := dir - bend
		var knee := hip + Vector2(0, l1).rotated(th)
		var an := hip + to.normalized() * d
		var sh := atan2(-(an - knee).x, (an - knee).y)
		var rest := maxf(sit, lie)
		th = lerpf(th, -PI / 2.0 + 0.1 * (1.0 - lie) * i, rest)
		sh = lerpf(lerpf(sh, 0.06 - 0.1 * i, sit), -PI / 2.0, lie)
		sh = lerpf(sh, -PI / 2.0 + 0.2 + 0.3 * i, float(o.get("flat", 0.0)))      # sentado en el suelo / sitting on the ground
		knee = hip + Vector2(0, l1).rotated(th)
		an = knee + Vector2(0, l2).rotated(sh)
		legs.append([th, knee, sh, an, lerpf(f.z, 0.0 if lie < 0.5 else -PI / 2.0 + 0.3, rest)])
	var up := Vector2(sin(lean), -cos(lean))
	var side := Vector2(cos(lean), sin(lean))
	var neck: Vector2 = hip + up * (float(bn[0]) - 1.0) + side * 1.0
	neck.y += 1.5 * turning - 0.8 * ha
	var sho: Vector2 = hip + up * (float(bn[0]) - 9.0 * kx) - side * 2.5
	sho.y -= 2.2 * ha
	# Brazos: los hombros van con ellos / Arms: the shoulders go with them
	var sw := cos(g * TAU) * (0.38 + 0.67 * run) * mv
	var sho2 := sho + side * (4.0 + 5.0 * sw)
	sho -= side * 5.0 * sw
	var arm := [[sw, sw - 0.22 - 1.3 * run - 0.5 * maxf(0.0, -sw)], [-sw, -sw - 0.22 - 1.3 * run - 0.5 * maxf(0.0, sw)]]
	match o.get("hold", ""):
		"strap":      # agarrado al asa de la mochila / holding the backpack strap
			arm[0] = [0.34 + sw * 0.1, -2.35 + sw * 0.1]
		"pocket":     # manos en el bolsillo / hands in the pocket
			arm[0] = [0.42 + sw * 0.12, -0.95 + sw * 0.08]
			arm[1] = [0.3 - sw * 0.12, -1.05 - sw * 0.08]
		"case":
			arm[0] = [sw * 0.4 + 0.04, sw * 0.42 - 0.04]
		"cane":
			arm[0] = [-0.24 + sw * 0.16, -0.62 + sw * 0.22]
		"umbrella":
			arm[0] = [-0.35, -2.2]
		"phone":
			arm[0] = [-0.3, -2.0 + sin(t * 1.3) * 0.05]
		"talk":
			arm[0] = [-0.2 + sin(t * 2.1) * 0.12, -1.2 + sin(t * 2.7) * 0.3]
	for i in 2:
		arm[i][0] = lerpf(lerpf(arm[i][0], -0.5 + 0.08 * i, maxf(sit, lie)), -PI / 2.0 + 0.12, back) + lean * 0.35 * (1.0 - back)
		arm[i][1] = lerpf(lerpf(arm[i][1], -1.15 + 0.1 * i, maxf(sit, lie)), -PI / 2.0 + 0.05, back) + lean * 0.2 * (1.0 - back)
	var flail: float = o.get("flail", 0.0)
	if flail > 0.0:
		arm[0] = [lerpf(arm[0][0], -2.3, flail), lerpf(arm[0][1], -2.7, flail)]
		arm[1] = [lerpf(arm[1][0], -1.5, flail), lerpf(arm[1][1], -1.9, flail)]

	var surrender: float = o.get("surrender", 0.0)      # las dos manos en alto, por delante / both hands up, in front
	if surrender > 0.0:
		arm[0] = [lerpf(arm[0][0], -1.45, surrender), lerpf(arm[0][1], -2.45, surrender)]
		arm[1] = [lerpf(arm[1][0], -1.75, surrender), lerpf(arm[1][1], -2.7, surrender)]

	# La mano sube a las gafas (o las baja) / The hand goes up to his glasses (or brings them down)
	var hs: float = o.get("hscale", 1.0)
	var droop: float = lerpf(float(o.get("droop", 0.3)) + sin(g * TAU * 2.0 - 0.7) * 0.018 * mv, 0.0, back)
	var nod: float = _spring(m, "nod", float(o.get("nod", lean * lerpf(0.5, 1.0, back) + droop)) + 0.1 * turning - 0.05 * ha, 15.0 * stiff, 0.6)
	var reach: float = o.get("reach", 0.0)
	if reach > 0.0:
		# "reach_at" es un punto de la escena; "reach_to", respecto al hombro / "reach_at" is a point in the scene; "reach_to", relative to the shoulder
		var to: Vector2
		if o.has("reach_at"):
			to = base.affine_inverse() * (o["reach_at"] as Vector2) - sho
		elif o.has("reach_to"):
			to = o["reach_to"]
		else:
			to = neck + (o["eye"] as Vector2).rotated(nod) - sho
		if o.has("reach_to") or o.has("reach_at"):      # El hombro acompaña al brazo que se estira / The shoulder goes along with the reaching arm
			var push := to.limit_length(50.0) * Vector2(0.07, 0.05 if to.y < 0.0 else 0.0) * reach
			sho += push
			if o.has("reach_at"):
				to -= push
		arm[0] = _aim(arm[0], to, reach, side * 9.0, bn[1], bn[2])
	var reach2: float = o.get("reach2", 0.0)      # el brazo del fondo / the far arm
	if reach2 > 0.0:
		var to: Vector2 = base.affine_inverse() * (o["reach2_at"] as Vector2) - sho2 if o.has("reach2_at") else o["reach2_to"]
		arm[1] = _aim(arm[1], to, reach2, side * 9.0, bn[1], bn[2])

	for i in 2:
		arm[i][0] = _spring(m, "arm%d" % i, arm[i][0], 25.0 * stiff, 0.74, true)
		arm[i][1] = _spring(m, "fore%d" % i, arm[i][1], 21.0 * stiff, 0.66, true)
	# El pelo persigue a la cabeza / The hair chases the head
	var hair := clampf((_spring(m, "hair", nod + lean * 0.4, 10.0, 0.3) - nod - lean * 0.4) * 16.0 - cos(g * TAU * 2.0 - 1.0) * 0.7 * mv * (1.0 + run), -6.0, 6.0) * (1.0 - back)
	# La postura de cada mano, y la muñeca, que se queda atrás / Each hand's pose, and the wrist, which trails
	var held: bool = o.has("item") or o.get("specs", false) or o.get("hold", "") in ["strap", "case", "cane", "umbrella", "phone"]
	var pose: String = o.get("hand", "fist" if held or run > 0.4 else ("open" if reach > 0.3 or flail > 0.3 or surrender > 0.3 else "relax"))
	var pose2: String = o.get("hand2", "fist" if run > 0.4 else ("open" if reach2 > 0.3 or flail > 0.3 or surrender > 0.3 else "relax"))
	var drag := [0.0, 0.0]
	for i in 2:
		drag[i] = clampf(-(m["fore%d" % i] as Vector2).y * 0.05, -0.5, 0.5)
	# Orden: brazo y pierna del fondo, pierna de delante, torso, cabeza, brazo de delante
	# Order: far arm and leg, near leg, torso, head, near arm
	var hand2 := _arm(ci, who, base, sho2, arm[1], bn, own, kx, dark, pose2, float(drag[1]) + float(o.get("wrist2", 0.0)))
	if o.has("item2"):       # lo que lleva en la otra / what he holds in the other one
		put(ci, o["item2"], base * Transform2D(float(o.get("item2_fix", 0.0)), Vector2(kx, kx), 0.0, hand2), dark)
	_leg(ci, who, base, hip + side * 2.0, legs[1], bn, own, kx, dark)
	_leg(ci, who, base, hip, legs[0], bn, own, kx, tint)
	# El cuello va por detrás del torso: lo tapa la ropa / The neck goes behind the torso: the clothes cover it
	put(ci, "neck_" + who, base * Transform2D(lerpf(lean, nod, 0.4), Vector2(kx, kx), 0.0, neck), tint)
	put(ci, "torso_" + who, base * Transform2D(lean, Vector2(kx, kx), 0.0, hip), tint)
	_put_head(ci, o.get("head", "head_" + who) + String(o.get("eyes", "")), base * Transform2D(nod, Vector2(hs, hs), 0.0, neck), hair if o.has("key") else 0.0, EndingParts.HEAD_R.get(who, 20.0), tint)
	if o.has("mouth"):       # canta, ríe, grita / he sings, laughs, shouts
		put(ci, "mouth_%s_%s" % [o["mouth"], who], base * Transform2D(nod, Vector2(hs, hs), 0.0, neck), tint)
	if o.has("key"):
		heads[o["key"]] = base * Transform2D(nod, Vector2(hs, hs), 0.0, neck)
	if o.has("carry"):       # a quién lleva, entre el cuerpo y el brazo / whoever he carries, between body and arm
		(o["carry"] as Callable).call(ci)
	var hand := _arm(ci, who, base, sho, arm[0], bn, own, kx, tint, pose, 0.0 if held else float(drag[0]) + float(o.get("wrist", 0.0)))
	if o.has("key"):
		hands[String(o["key"]) + "2"] = base * hand2
	if o.has("key"):
		hands[o["key"]] = base * (hand + Vector2(0, 2).rotated(arm[0][1]))
	if o.has("item"):        # lo que lleva en la mano / what he's holding
		put(ci, o["item"], base * Transform2D(float(o["item_fix"]) if o.has("item_fix") else arm[0][1] + float(o.get("item_turn", 0.0)), Vector2(kx, kx), 0.0, hand + Vector2(0, 2).rotated(arm[0][1])), tint)
		_hand_over(ci, who, base, sho, arm[0], bn, own, kx, tint)
	if o.get("specs", false):
		put(ci, "glasses", base * Transform2D(nod, Vector2(hs, hs), 0.0, hand + Vector2(0, 7).rotated(arm[0][1])), tint)
		_hand_over(ci, who, base, sho, arm[0], bn, own, kx, tint)
	match o.get("hold", ""):
		"case":
			put(ci, "case", base * Transform2D(sw * 0.25, Vector2(kx, kx), 0.0, hand + Vector2(0, -3)), tint)
			_hand_over(ci, who, base, sho, arm[0], bn, own, kx, tint)
		"umbrella":
			put(ci, "umbrella", base * Transform2D(0.05, hand + Vector2(1, 12)), tint)
		"cane":
			if flail <= 0.0:
				# El bastón se apoya a la vez que la pierna del fondo / The cane plants along with the far leg
				var c := _foot(g + 0.5, stride * 0.9, 5.0)
				var tip := Vector2(lerpf(26.0, 24.0 + c.x * 0.8, mv), c.y * mv + 1.0)
				ci.draw_set_transform_matrix(base)
				var top := hand + Vector2(0, -4)
				ci.draw_line(top, tip, Color("15121c") * Color(1, 1, 1, tint.a), 5.0)
				ci.draw_line(top, tip, Color("7a5a3e") * tint, 3.0)
				ci.draw_line(top + Vector2(-1, 0), tip + Vector2(-1, 0), Color("a8805a") * tint, 1.0)
				ci.draw_line(top + Vector2(-7, 1), top + Vector2(3, -1), Color("15121c") * Color(1, 1, 1, tint.a), 5.0)
				ci.draw_line(top + Vector2(-6, 1), top + Vector2(2, -1), Color("7a5a3e") * tint, 3.0)
				_hand_over(ci, who, base, sho, arm[0], bn, own, kx, tint)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)


static func _leg(ci: CanvasItem, who: String, base: Transform2D, hip: Vector2, l: Array, bn: Array, own: Array, kx: float, mod: Color) -> void:
	var off: Vector2 = hip * 0.0
	if absf(l[4]) < 0.8:      # tumbado, descalzo / lying down, no shoes
		put(ci, "shoe_" + who, base * Transform2D(float(l[4]), Vector2(kx, kx), 0.0, l[3] + off), mod)
	put(ci, "shin_" + who, base * Transform2D(float(l[2]), Vector2(kx, bn[4] / own[4]), 0.0, l[1] + off), mod)
	put(ci, "thigh_" + who, base * Transform2D(float(l[0]), Vector2(kx, bn[3] / own[3]), 0.0, hip), mod)


## El brazo es un tubo continuo, del hombro a la muñeca, que se dobla redondo por el codo; la mano va
## aparte y cambia de postura ("relax", "fist", "open"). Devuelve la punta de la mano
## The arm is one continuous tube, from shoulder to wrist, bending round at the elbow; the hand is
## separate and changes pose ("relax", "fist", "open"). Returns the tip of the hand
static func _arm(ci: CanvasItem, who: String, base: Transform2D, sho: Vector2, a: Array, bn: Array, own: Array, kx: float, mod: Color, pose := "relax", wrist := 0.0) -> Vector2:
	var el: Vector2 = sho + Vector2(0, bn[1]).rotated(a[0])
	var tip: Vector2 = el + Vector2(0, bn[2]).rotated(a[1])
	if who == "ad":          # el robot sí va por piezas / the robot does come in parts
		put(ci, "arm_" + who, base * Transform2D(float(a[0]), Vector2(kx, bn[1] / own[1]), 0.0, sho), mod)
		put(ci, "fore_" + who, base * Transform2D(float(a[1]), Vector2(kx, bn[2] / own[2]), 0.0, el), mod)
		return tip
	var look: Array = EndingParts.ARM[who]
	var aw: float = float(look[0]) * 1.22 * kx
	var wr := el + Vector2(0, float(bn[2]) - 8.0 * aw / 17.0).rotated(a[1])
	_palm(ci, who, base, el, a, bn, kx, mod, pose, wrist)
	# El recorrido, con el codo redondeado / The path, with a rounded elbow
	var pts := PackedVector2Array()
	var wid := PackedFloat32Array()
	var p0 := el.lerp(sho, 0.4)
	var p1 := el.lerp(wr, 0.4)
	const N := 5
	for i in N:
		pts.append(sho.lerp(p0, float(i) / N))
		wid.append(aw * lerpf(0.5, 0.44, float(i) / N))
	for i in 9:
		var k := i / 8.0
		pts.append(p0.lerp(el, k).lerp(el.lerp(p1, k), k))
		wid.append(aw * lerpf(0.44, 0.38, k))
	for i in range(1, N + 1):
		pts.append(p1.lerp(wr, float(i) / N))
		wid.append(aw * lerpf(0.38, 0.33, float(i) / N))
	var n := pts.size()
	var bare: bool = look[4]
	var last := 5 if bare else n        # hasta dónde llega la manga / how far the sleeve goes
	var top: Color = look[1]
	var sk: Color = look[2]
	ci.draw_set_transform_matrix(base)
	var ink := Color("15121c") * mod
	var seam := top.darkened(0.42) * mod
	for i in n:
		ci.draw_circle(pts[i], wid[i] + 0.8, seam if i < 3 else ink)
	if bare:                 # manga corta: primero el brazo / short sleeve: the arm first
		for i in range(last - 1, n):
			ci.draw_circle(pts[i], wid[i], sk.darkened(0.24) * mod)
		for i in range(last - 1, n):
			ci.draw_circle(pts[i] + Vector2(0.9, -0.5), wid[i] - 1.1, sk * mod)
		for i in last:
			ci.draw_circle(pts[i], wid[i] + 1.7, seam if i < 3 else ink)
	var fat := 0.9 if bare else 0.0
	for i in last:
		ci.draw_circle(pts[i], wid[i] + fat, top.darkened(0.32) * mod)
	for i in last:
		ci.draw_circle(pts[i] + Vector2(1.0, -0.6), wid[i] + fat - 1.3, top * mod)
	var across := (pts[n - 1] - pts[n - 2]).normalized().orthogonal()
	if look[6] != "":        # la raya del pijama / the pyjama stripe
		ci.draw_polyline(pts, Color(String(look[6])) * mod, 2.8 * kx)
	if not bare:
		# Arrugas por dentro del codo, más marcadas cuanto más dobla / Creases inside the elbow, deeper the more it bends
		var bent := absf(angle_difference(a[0], a[1]))
		if bent > 0.35:
			var inn := (sho.direction_to(el) * -1.0 + el.direction_to(wr)).normalized()
			for q: float in [-0.35, 0.3]:
				var c := pts[9] + inn * aw * 0.36
				ci.draw_line(c, c + (-inn).rotated(q) * aw * minf(bent, 1.4) * 0.34, top.darkened(0.45) * mod, 0.9)
		var cuff: Color = look[3]
		var h := wid[n - 1] + 0.3
		ci.draw_line(pts[n - 1] - across * (h + 0.8), pts[n - 1] + across * (h + 0.8), ink, 4.6 * kx)
		ci.draw_line(pts[n - 1] - across * h, pts[n - 1] + across * h, cuff * mod, 3.0 * kx)
	else:
		var d := (pts[last - 1] - pts[last - 2]).normalized().orthogonal()
		ci.draw_line(pts[last - 1] - d * (wid[last - 1] + 0.6), pts[last - 1] + d * (wid[last - 1] + 0.6), top.darkened(0.4) * mod, 1.2)
	return tip


## La mano en su muñeca / The hand on its wrist
static func _palm(ci: CanvasItem, who: String, base: Transform2D, el: Vector2, a: Array, bn: Array, kx: float, mod: Color, pose: String, wrist: float) -> void:
	var look: Array = EndingParts.ARM[who]
	var k: float = float(look[0]) * 1.22 * kx / 17.0
	var wr := el + Vector2(0, float(bn[2]) - 8.0 * k).rotated(a[1])
	put(ci, "hand_%s_%s" % [pose, look[5]], base * Transform2D(float(a[1]) + wrist, Vector2(k, k) * 1.08, 0.0, wr), mod)


## La mano, otra vez por encima de lo que agarra / The hand again, over what it's holding
static func _hand_over(ci: CanvasItem, who: String, base: Transform2D, sho: Vector2, a: Array, bn: Array, own: Array, kx: float, mod: Color) -> void:
	var el: Vector2 = sho + Vector2(0, bn[1]).rotated(a[0])
	if who == "ad":
		put(ci, "fore_" + who, base * Transform2D(float(a[1]), Vector2(kx, bn[2] / own[2]), 0.0, el), mod)
	else:
		_palm(ci, who, base, el, a, bn, kx, mod, "fist", 0.0)


## Los ángulos con los que la mano llega a "to" (respecto al hombro), saliendo de la postura "rest"
## The angles that take the hand to "to" (relative to the shoulder), starting from the "rest" pose
static func _aim(rest: Array, to: Vector2, k: float, bulge: Vector2, up_l: float, fo_l: float) -> Array:
	var from := Vector2(0, up_l).rotated(rest[0]) + Vector2(0, fo_l).rotated(rest[1])
	to = from.lerp(to, k) + bulge * sin(k * PI)
	var d := clampf(to.length(), absf(up_l - fo_l) + 1.0, up_l + fo_l - 0.5)
	var dir := atan2(-to.x, to.y)
	var th := dir + acos(clampf((up_l * up_l + d * d - fo_l * fo_l) / (2.0 * up_l * d), -1.0, 1.0))
	var fo := to.normalized() * d - Vector2(0, up_l).rotated(th)
	return [th, atan2(-fo.x, fo.y)]
