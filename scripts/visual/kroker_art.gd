class_name KrokerArt
extends RefCounted
## Dibuja a Kroker: un niño con gafas y pelo negro, siempre en pijama.
## Iluminado por la luna desde arriba a la izquierda, con sombras suaves y frías.
## Draws Kroker: a boy with glasses and black hair, always in pajamas.
## Moonlit from the upper left, with soft, cool shadows.
##
## Lienzo virtual de 200 x 300, pies en y = 288. Se dibuja con sprites recortables
## (tools/make_sprites.py) que se mueven en sus articulaciones.
## 200 x 300 virtual canvas, feet at y = 288. Drawn with cut-out sprites
## (tools/make_sprites.py) that move at their joints.

const SKIN := Color("f1cfbb")
const HAIR := Color("16141f")

## Pijamas: base, dibujo, ribete, zapatillas y estampado.
## Pajamas: base, pattern, piping, slippers and print type.
## Sufijo del color de maestría que se está dibujando / Suffix of the mastery colour being drawn
static var _skin := ""

const PAJAMAS := {
	"": {"base": Color("8e99dc"), "pattern": Color("ffffff"), "piping": Color("2f3a7a"), "slippers": Color("3b3f73"), "print": "plain"},
	"bat": {"base": Color("33457f"), "pattern": Color("ece6f4"), "piping": Color("ece6f4"), "slippers": Color("c9536b"), "print": "stripes"},
	"shield": {"base": Color("b46e8f"), "pattern": Color("7c4063"), "piping": Color("f6e9ef"), "slippers": Color("6d3a5a"), "print": "plaid"},
	"book": {"base": Color("2b3d8f"), "pattern": Color("f6d993"), "piping": Color("f6d993"), "slippers": Color("1d2560"), "print": "stars"},
	"vacuum": {"base": Color("62a9a1"), "pattern": Color("f4f1e6"), "piping": Color("f4f1e6"), "slippers": Color("2f6e69"), "print": "dots"},
	"finger": {"base": Color("3a2457"), "pattern": Color("ff5f7a"), "piping": Color("7ff5ff"), "slippers": Color("ff5f7a"), "print": "bolts"},
	"teddy": {"base": Color("b8845e"), "pattern": Color("f4e2c8"), "piping": Color("f4e2c8"), "slippers": Color("6e432c"), "print": "paws"},
	"ball": {"base": Color("f2c94c"), "pattern": Color("2f9e5b"), "piping": Color("2f9e5b"), "slippers": Color("2f5fb3"), "print": "stripes"},
	"laptop": {"base": Color("2b2f45"), "pattern": Color("5ff2a0"), "piping": Color("5ff2a0"), "slippers": Color("4a4f72"), "print": "dots"},
	"boots": {"base": Color("2f5450"), "pattern": Color("d8a040"), "piping": Color("e8c070"), "slippers": Color("3a2a22"), "print": "plaid"},
	"druid": {"base": Color("3e5f3e"), "pattern": Color("b8d870"), "piping": Color("e8d8a0"), "slippers": Color("5a3a22"), "print": "leaves"},
	"yoyo": {"base": Color("e8a8c0"), "pattern": Color("7a3a6a"), "piping": Color("fbf3dc"), "slippers": Color("7a3a6a"), "print": "dots"},
}

## Color de acento del arma / Weapon accent color
const ACCENT := {
	"": Color("f6d993"),
	"bat": Color("f6d993"),
	"shield": Color("f6d993"),
	"book": Color("fff0b8"),
	"vacuum": Color("b9f0ea"),
	"finger": Color("ff8fa2"),
	"teddy": Color("f4e9da"),
	"ball": Color("ffffff"),
	"laptop": Color("5ff2a0"),
	"boots": Color("e0b860"),
	"druid": Color("b8d870"),
	"yoyo": Color("ffb0bf"),
}

static var _ci: CanvasItem
static var _xf: Transform2D
static var _local := Transform2D.IDENTITY
## Kroker achatado: cuerpo (piernas, torso y brazos) más bajo y un pelín más ancho, cabeza intacta
## que baja lo que ha encogido el cuerpo. Las armas no se deforman: van a la mano ya colocada.
## Squatter Kroker: body (legs, torso and arms) shorter and a touch wider, the head untouched and
## lowered by what the body shrank. Weapons aren't deformed: they go to the already placed hand.
const SQUASH_Y := 0.82
const SQUASH_X := 1.06
const BODY_SQ := Transform2D(0.0, Vector2(SQUASH_X, SQUASH_Y), 0.0, Vector2(100.0 * (1.0 - SQUASH_X), 288.0 * (1.0 - SQUASH_Y)))
## Piernas a la mitad: a la pernera se le quita este trozo por arriba (lo tapa el pijama) y todo lo
## que va encima baja lo mismo. Las zapatillas no se tocan.
## Legs at half length: this much is taken off the top of the trouser leg (the pajama top hides the
## cut) and everything above moves down by the same amount. The slippers are untouched.
const LEG_CUT := 15.0
## Ancho de la camiseta y los brazos (menos = más estrecha) / Width of the shirt and arms (less = narrower)
const SHIRT_X := 0.9
## Cuántos píxeles de juego sube el cuerpo respecto a las piernas más cortas que se probaron (29):
## así la zona de golpe y las armas siguen a LEG_CUT solas
## How many game pixels the body rises from the shortest legs tried (29): this way the hurt zone
## and the weapons follow LEG_CUT by themselves
const BODY_UP := (29.0 - LEG_CUT) * SQUASH_Y * 0.5
const UPPER_SQ := Transform2D(0.0, Vector2(SHIRT_X, SQUASH_Y), 0.0, Vector2(100.0 * (1.0 - SHIRT_X), 288.0 * (1.0 - SQUASH_Y) + LEG_CUT * SQUASH_Y))
## Piernas más juntas, a juego con la camiseta estrecha / Legs closer together, to match the narrow shirt
const LEG_X := 0.88
const LEG_SQ := Transform2D(0.0, Vector2(LEG_X, SQUASH_Y), 0.0, Vector2(100.0 * (1.0 - LEG_X), 288.0 * (1.0 - SQUASH_Y)))
const HEAD_SQ := Transform2D(0.0, Vector2(1.02, 1.0), 0.0, Vector2(-2.0, (288.0 - 184.0) * (1.0 - SQUASH_Y) + LEG_CUT * SQUASH_Y))
static var _sq := Transform2D.IDENTITY
## Intro con la pistola de dedos: la levanta junto a la cara, hace girar el dedo, "recarga" y
## sopla el humo (1 → 0) / Finger-gun intro: raises it by his face, twirls the finger, "reloads"
## and blows the smoke away (1 → 0)
static var _reload := 0.0
## El yoyó está fuera, en la cuerda (no se dibuja en la mano) / The yo-yo is out on its string (not drawn in the hand)
static var yoyo_out := false
## 0..1: cuánto está haciendo el truco de la vuelta al mundo / 0..1: how much he's doing the around-the-world trick
static var yoyo_idle := 0.0


## Opciones de pose / Pose options:
##  facing (1/-1), flash (0..1 destello de daño), attack (0..1 golpe), cast (0..1 lanzar rayo),
##  aim (Vector2 dirección de la aspiradora), sucking (bool), walk (fase del paso en radianes),
##  moving (0..1 cuánto camina), stretch (0..1 estirarse), lean (inclinación en radianes),
##  glasses (bool gafas puestas), armed (bool lleva el arma), yawn (0..1 bostezo)
static var hires := false


## La pieza con más resolución si se pide y existe / The higher-resolution part if asked for and available
static func _sp(name: String) -> String:
	return "hk_" + name if hires and SpriteRects.RECTS.has("hk_" + name) else name


## Pose de gateo («crawl» 0..1, «crawl_phase» en radianes): rodillas en el suelo con las piernas
## hacia atrás, el cuerpo inclinado hacia delante y las manos apoyadas, alternando brazo y pierna.
## Crawling pose ("crawl" 0..1, "crawl_phase" in radians): knees on the floor with the legs going
## back, the body tilted forward and the hands on the floor, alternating arm and leg.
const CRAWL_TILT := 0.8
const CRAWL_LEG := 0.5
const CRAWL_DROP := -3.0 + BODY_UP * 1.4
## Con las piernas cortas, las manos se apoyan más adelante / With short legs, the hands rest further ahead
const CRAWL_REACH := 0.75
const HIP := Vector2(100, 288.0 - (61.0 - LEG_CUT) * SQUASH_Y)
## Donde empieza lo que se ve de la pernera / Where the visible trouser leg starts
const LEG_TOP := 222.0 + LEG_CUT


static func draw(ci: CanvasItem, xf: Transform2D, outfit: String, t: float, opts := {}) -> void:
	_ci = ci
	_sq = Transform2D.IDENTITY
	# "hires": piezas con el doble de resolución, para cuando se ve en grande junto a otros personajes
	# "hires": parts at twice the resolution, for when he's shown large next to other characters
	hires = opts.get("hires", false)
	_local = Transform2D.IDENTITY
	var facing: float = opts.get("facing", 1.0)
	var flash: float = opts.get("flash", 0.0)
	var walk: float = opts.get("walk", 0.0)
	var moving: float = opts.get("moving", 0.0)
	var stretch: float = opts.get("stretch", 0.0)
	var attack: float = opts.get("attack", 0.0)
	var cast: float = opts.get("cast", 0.0)
	var lean: float = opts.get("lean", 0.0)
	var armed: bool = opts.get("armed", true)
	var crawl: float = opts.get("crawl", 0.0)
	var cph: float = opts.get("crawl_phase", 0.0)
	_reload = opts.get("reload", 0.0)
	var breath := 1.0 + sin(t * 1.8) * 0.008
	_xf = xf * Transform2D(0.0, Vector2(facing, breath), 0.0, Vector2(100.0 - 100.0 * facing, 288.0 * (1.0 - breath)))
	var o := outfit if PAJAMAS.has(outfit) and outfit != "" else "bat"
	# Color de maestría elegido en el armario / Mastery colour picked in the wardrobe
	var skin: int = opts.get("skin", Mastery.skin(o))
	_skin = "_s%d" % skin if skin > 0 else ""
	var mod := Sprites.flash_color(flash)

	# Sombra suave en el suelo / Soft ground shadow
	# (si levita, la sombra se queda en el suelo y se encoge) / (if hovering, the shadow stays on the floor and shrinks)
	var hover: float = opts.get("hover", 0.0)
	if opts.get("shadow", true):
		_use(Transform2D(0.0, Vector2(1.0, 0.2) * (1.0 - minf(0.35, hover * 0.012)), 0.0, Vector2(100, 288 + hover)))
		ci.draw_circle(Vector2.ZERO, 44, Color(0.05, 0.03, 0.18, 0.35 * (1.0 - minf(0.4, hover * 0.015))))
		_use(Transform2D.IDENTITY)

	# Segunda arma (desde El Chef): va en la mano libre / Second weapon (after The Chef): goes in the free hand
	var second: String = opts.get("second", "")
	var anim2: float = opts.get("anim2", 0.0)
	var show2: bool = second != "" and not opts.get("hide2", false)
	if (outfit == "vacuum" and armed) or (second == "vacuum" and show2):
		_sq = BODY_SQ
		_vacuum_tank(t, mod)
		_sq = Transform2D.IDENTITY

	# Rebote al andar, inclinación hacia delante y un leve aplastamiento al apoyar cada pie
	# Walking bounce, a forward lean and a slight squash as each foot lands
	var bob := -absf(sin(walk)) * 5.0 * moving
	var land := (1.0 - absf(sin(walk))) * moving
	var lean_fwd := 0.06 * moving
	_xf = _xf * Transform2D(lean + lean_fwd, Vector2(1.0 + 0.025 * land, 1.0 - 0.03 * land), 0.0, Vector2(100, 288 + bob)) * Transform2D(0.0, Vector2(-100, -288))
	# Gateando: baja hasta tener las rodillas en el suelo, con un leve vaivén a cada paso
	# Crawling: drops until the knees are on the floor, with a slight sway on every step
	if crawl > 0.0:
		_xf = _xf * Transform2D(0.0, Vector2(0, (CRAWL_DROP - absf(sin(cph)) * 3.0) * crawl))

	# Qué lleva cada mano: el pijama decide la suya y la segunda arma va en la otra
	# What each hand holds: the pajama picks its hand and the second weapon goes in the other
	var hs := hands(outfit if armed else "", second if show2 else "")
	var main_hand: String = hs["main"] if armed else hand_of(outfit)
	var w_l := ""
	var w_r := ""
	var a_l := 0.0
	var a_r := 0.0
	if armed:
		if main_hand == "l":
			w_l = outfit
			a_l = attack if outfit in ["shield", "teddy", "bat"] else cast
		else:
			w_r = outfit
			a_r = cast if outfit in ["book", "finger", "laptop"] else attack
	if show2:
		if hs["second"] == "r":
			w_r = second
			a_r = anim2
		else:
			w_l = second
			a_l = anim2

	# Ángulos de piernas y brazos / Leg and arm angles
	var swing := sin(walk) * 0.48 * moving
	# La pierna que va hacia delante se levanta / The leg moving forward lifts
	var lift_l := maxf(0.0, -sin(walk + 0.4)) * 9.0 * moving
	var lift_r := maxf(0.0, sin(walk + 0.4)) * 9.0 * moving
	# Los brazos se abren hacia fuera al andar y apenas cruzan por delante del pecho
	# The arms open outwards when walking and barely cross in front of the chest
	var sw_l := -swing * (0.7 if swing < 0.0 else 0.2)
	var sw_r := swing * (0.7 if swing < 0.0 else 0.2)
	var arm_l := _arm_pose(w_l, sw_l + 2.7 * stretch, a_l, swing)
	# Lo que se lleva por delante con la derecha (libro, dedo, portátil, mando), en la izquierda va en
	# espejo: el brazo se abre hacia fuera en vez de cruzar por detrás del cuerpo y quedar tapado
	# Things held forward in the right hand (book, finger, laptop, remote) go mirrored in the left: the
	# arm opens outwards instead of crossing behind the body and being hidden
	if w_l in MIRROR_LEFT:
		arm_l = -_arm_pose(w_l, -sw_l - 2.7 * stretch, a_l, -swing)
	var arm_r := _arm_pose(w_r, sw_r - 2.7 * stretch, a_r, swing)
	# Gateando, los brazos van rectos al suelo (contra la inclinación del cuerpo) y se turnan
	# Crawling, the arms go straight to the floor (against the body's tilt) and take turns
	if crawl > 0.0:
		arm_l = lerpf(arm_l, -CRAWL_TILT - CRAWL_REACH + sin(cph) * 0.35, crawl)
		arm_r = lerpf(arm_r, -CRAWL_TILT - CRAWL_REACH - sin(cph) * 0.35, crawl)
	# Kroker es bajito: hombros y caderas más abajo, brazos y piernas cortos
	# Kroker is short: shoulders and hips sit lower, arms and legs are short
	const SH_L := Vector2(79, 184)
	const SH_R := Vector2(121, 184)
	var hand_l := SH_L + Vector2(-5, 53.3).rotated(arm_l)
	var hand_r := SH_R + Vector2(5, 53.3).rotated(arm_r)
	# Las manos, ya en el cuerpo achatado (ahí se dibujan las armas, sin deformar)
	# The hands, already on the squashed body (weapons are drawn there, undeformed)
	var whand_l := UPPER_SQ * hand_l
	var whand_r := UPPER_SQ * hand_r
	_sq = LEG_SQ

	# Piernas (con las botas steampunk, patadas y llamas de los motores)
	# Legs (with the steampunk boots, kicks and engine flames)
	var boots: bool = opts.get("boots", outfit == "boots")
	var thrust: float = opts.get("thrust", 0.0)
	var leg_c := CRAWL_LEG * crawl
	var leg_sw := sin(cph) * 0.22 * crawl
	_limb(swing - 1.25 * float(opts.get("kick_l", 0.0)) + leg_c - leg_sw, Vector2(87, 227 + LEG_CUT), lift_l * (1.0 - crawl))
	Sprites.draw_below(ci, _sp("kroker_leg_l_" + o + _skin), LEG_TOP, mod)
	if boots:
		_boot("l", t, thrust, mod)
	_limb(-swing - 1.25 * float(opts.get("kick_r", 0.0)) + leg_c + leg_sw, Vector2(113, 227 + LEG_CUT), lift_r * (1.0 - crawl))
	Sprites.draw_below(ci, _sp("kroker_leg_r_" + o + _skin), LEG_TOP, mod)
	if boots:
		_boot("r", t, thrust, mod)

	_sq = UPPER_SQ
	# Gateando, de cintura para arriba se inclina hacia delante / Crawling, from the waist up he tilts forward
	if crawl > 0.0:
		_xf = _xf * Transform2D(CRAWL_TILT * crawl, HIP) * Transform2D(0.0, -HIP)
	_use(Transform2D.IDENTITY)

	# En la mano izquierda, todo menos la almohada y el oso va por detrás del cuerpo
	# In the left hand, everything but the pillow and the teddy goes behind the body
	var aim_main: Vector2 = opts.get("aim", Vector2(1, 0.5))
	var aim_2: Vector2 = opts.get("aim2", Vector2(1, 0.5))
	var suck_main: bool = opts.get("sucking", false)
	var suck_2: bool = opts.get("sucking2", false)
	var l_behind := w_l != "" and not w_l in ["shield", "teddy", "boots"]
	if l_behind:
		_sq = Transform2D.IDENTITY
		_weapon(ci, w_l, t, whand_l, arm_l, Vector2(-5, 53.3).rotated(arm_l).normalized(), a_l,
			aim_2 * Vector2(facing, 1), suck_2, mod, true)
		# Cada arma deja puesta su transformación: el torso va sin ella / Each weapon leaves its transform set: the torso goes without it
		_sq = UPPER_SQ
		_use(Transform2D.IDENTITY)

	# Pijama / Pajamas
	Sprites.draw(ci, _sp("kroker_torso_" + o + _skin), mod)
	# Mangas por delante de la camiseta, unidas a ella en el hombro / Sleeves in front of the shirt, joined to it at the shoulder
	_limb(arm_l, SH_L)
	Sprites.draw(ci, _sp("kroker_arm_l_" + o + _skin), mod)
	_limb(arm_r, SH_R)
	Sprites.draw(ci, _sp("kroker_arm_r_" + o + _skin), mod)
	_use(Transform2D.IDENTITY)
	# Collar de druida al cuello (el colgante brilla del color de la forma)
	# Druid collar around the neck (the pendant glows in the form's colour)
	var druid_col: Color = opts.get("druid", Color(0, 0, 0, 0))
	if druid_col.a > 0.0:
		_collar(t, druid_col, mod)

	# Cabeza (se inclina un poco al estirarse) / Head (tilts back when stretching)
	# La cabeza rebota con un poco de retraso al andar / The head bounces with a slight lag when walking
	var nod := sin(walk * 2.0 - 0.9) * 1.6 * moving
	_sq = HEAD_SQ
	# (gateando levanta la cabeza para mirar adelante / crawling, he lifts his head to look ahead)
	_use(Transform2D(-0.12 * stretch - 0.04 * moving * sin(walk * 2.0 - 0.6) - 0.5 * crawl, Vector2(100, 170 + nod)) * Transform2D(0.0, Vector2(-100, -170)))
	_head(t, opts.get("glasses", true), opts.get("yawn", stretch), mod, opts.get("asleep", false))
	if opts.get("shades", false):
		_shades(t)
	if opts.get("fedora", false):
		_fedora()
	_sq = Transform2D.IDENTITY
	_use(Transform2D.IDENTITY)

	# Armas en las manos / Weapons in the hands
	if w_l != "" and not l_behind:
		var mine := w_l == outfit and main_hand == "l"
		_weapon(ci, w_l, t, whand_l, arm_l, Vector2(-5, 53.3).rotated(arm_l).normalized(), a_l,
			(aim_main if mine else aim_2) * Vector2(facing, 1), suck_main if mine else suck_2, mod)
	if w_r != "":
		var mine := w_r == outfit and main_hand == "r"
		_weapon(ci, w_r, t, whand_r, arm_r, Vector2(5, 53.3).rotated(arm_r).normalized(), a_r,
			(aim_main if mine else aim_2) * Vector2(facing, 1), suck_main if mine else suck_2, mod)

	ci.draw_set_transform_matrix(Transform2D.IDENTITY)


## Collar de cuero con colmillo, garra y pluma; el colgante del medio brilla del color de la forma
## Leather collar with a fang, a claw and a feather; the middle pendant glows in the form's colour
static func _collar(t: float, col: Color, mod: Color) -> void:
	var ink := Color("1a1024")
	var cord := PackedVector2Array()
	for i in 9:
		var f := i / 8.0
		cord.append(Vector2(lerpf(86.0, 114.0, f), 160.0 + sin(f * PI) * 9.0))
	_ci.draw_polyline(cord, ink, 4.0)
	_ci.draw_polyline(cord, Color("8a5a34") * mod, 2.0)
	# Colmillo y pluma a los lados / Fang and feather on the sides
	_ci.draw_colored_polygon(PackedVector2Array([Vector2(92, 166), Vector2(96, 166), Vector2(94, 174)]), Color("efe6d6") * mod)
	_ci.draw_colored_polygon(PackedVector2Array([Vector2(105, 166), Vector2(110, 167), Vector2(109, 177), Vector2(106, 172)]), Color("5aa86a") * mod)
	# Garra del centro, con brillo / Middle claw, glowing
	var pulse := 0.6 + 0.4 * sin(t * 3.0)
	_ci.draw_circle(Vector2(100, 172), 7.0, Color(col, 0.25 * pulse))
	_ci.draw_colored_polygon(PackedVector2Array([Vector2(97, 167), Vector2(103, 167), Vector2(101, 177), Vector2(99, 179)]), ink)
	_ci.draw_colored_polygon(PackedVector2Array([Vector2(98, 168), Vector2(102, 168), Vector2(100.5, 176), Vector2(99.3, 177)]), col.lightened(0.3) * mod)


## Mano libre del druida: un brillo del color de la forma, más fuerte al atacar
## The druid's free hand: a glow in the form's colour, stronger when attacking
static func _druid_hand(t: float, a: float, hand: Vector2) -> void:
	_use(Transform2D.IDENTITY)
	var r := 6.0 + 4.0 * a + sin(t * 4.0)
	_ci.draw_circle(hand, r, Color("b8d870", 0.25 + 0.3 * a))
	for k in 3:
		var ang := t * 3.0 + k * TAU / 3.0
		_ci.draw_rect(Rect2(hand + Vector2(cos(ang), sin(ang)) * (r + 2.0) - Vector2(1.5, 1.5), Vector2(3, 3)), Color("7fc46a", 0.8))


## Mano con la que se lleva cada arma: almohada y oso en la izquierda, el resto en la derecha
## Hand each weapon is held in: pillow and teddy in the left, the rest in the right
const MIRROR_LEFT := ["book", "finger", "laptop", "boots"]


static func hand_of(weapon: String) -> String:
	return "l" if weapon in ["shield", "teddy"] else "r"


## Reparte las dos armas entre las manos: cada una en la suya y, si las dos quieren la derecha
## (el bate con el libro, la aspiradora o la pistola de dedos), el bate pasa a la izquierda.
## Splits the two weapons between the hands: each in its own and, if both want the right one
## (the bat with the book, the vacuum or the finger gun), the bat moves to the left.
static func hands(main: String, second: String) -> Dictionary:
	if main == "":
		# Sin arma principal (la ha soltado), la segunda va en su mano de siempre
		# With no main weapon (dropped), the second one goes in its usual hand
		return {"main": "", "second": hand_of(second)}
	var hm := hand_of(main)
	if second == "":
		return {"main": hm, "second": ""}
	var hs := hand_of(second)
	if hm == hs:
		if main == "bat":
			hm = "l" if hs == "r" else "r"
		elif second == "bat":
			hs = "l" if hm == "r" else "r"
		else:
			hs = "l" if hm == "r" else "r"
	return {"main": hm, "second": hs}


## Ángulo del brazo según lo que lleve en la mano y cómo esté atacando
## Arm angle depending on what the hand holds and how it's attacking
static func _arm_pose(w: String, base: float, a: float, swing: float) -> float:
	match w:
		"bat": return (base - 0.9 * a) * 0.5        # el bate pesa / the bat is heavy
		"vacuum": return base * 0.5
		"book": return base - 1.2 * a
		"laptop": return base - 0.9 - 0.3 * a
		"shield", "teddy": return base - 1.25 * a
		"ball": return base - 0.8 * a
		"boots": return base - 0.7 - 0.2 * a        # el mando, hacia delante / the remote, held forward
		"yoyo": return base - 0.3 - 0.9 * a         # lanza hacia delante / throws forwards
		# Apunta con el dedo hacia delante y da un respingo al disparar / Points forward and kicks up when firing
		"finger": return lerpf(-1.3 + swing * 0.15 - 0.35 * a, -2.6, _reload_pose())
	return base


## Cuánto tiene la mano levantada junto a la cara al recargar (0..1)
## How far the hand is raised by his face while reloading (0..1)
static func _reload_pose() -> float:
	if _reload <= 0.0:
		return 0.0
	var u := 1.0 - _reload
	return smoothstep(0.0, 0.16, u) * (1.0 - smoothstep(0.82, 1.0, u))


## Dibuja un arma en una mano / Draws a weapon in a hand
static func _weapon(ci: CanvasItem, w: String, t: float, hand: Vector2, arm: float, arm_dir: Vector2, a: float, aim: Vector2, sucking: bool, mod: Color, left := false) -> void:
	match w:
		"bat": _bat(t, a, hand, arm, mod, left)
		"shield": _pillow(t, a, hand, mod)
		"book": _book(t, a, hand, mod, left)
		"vacuum": _vacuum_nozzle(t, aim, sucking, hand, mod)
		"finger":
			_use(Transform2D.IDENTITY)
			if _reload > 0.0:
				_finger_reload(ci, t, hand, arm_dir)
			else:
				finger_gun(ci, _xf, hand + arm_dir * 3.0, arm_dir, a, "weapon_finger", 1.0)
		"teddy": _teddy(t, a, hand, mod)
		"ball": _ball(t, a, hand, mod)
		"laptop": _laptop(t, a, hand, mod)
		"boots": _remote(t, a, hand, mod)
		"druid": _druid_hand(t, a, hand)
		"yoyo": _yoyo(t, a, hand, mod)


## Dibuja solo un arma, como si la llevara en la mano "hand" del lienzo de Kroker (para el druida
## convertido en animal, que lleva la segunda arma flotando) / Draws just a weapon, as if held in
## hand "hand" of Kroker's canvas (for the druid turned animal, whose second weapon floats)
static func draw_held(ci: CanvasItem, xf: Transform2D, w: String, t: float, hand: Vector2, a: float, aim: Vector2, sucking: bool, mod := Color.WHITE) -> void:
	_ci = ci
	_xf = xf
	_reload = 0.0
	_use(Transform2D.IDENTITY)
	_weapon(ci, w, t, hand, 0.0, Vector2(1, 0), a, aim, sucking, mod, true)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)


## Gira una extremidad alrededor de su articulación / Rotates a limb around its joint
static func _limb(rot: float, pivot: Vector2, lift := 0.0) -> void:
	_use(Transform2D(rot, pivot + Vector2(0, -lift)) * Transform2D(0.0, -pivot))


# --- Cabeza / Head -----------------------------------------------------------

static func _head(t: float, glasses: bool, yawn: float, mod: Color, asleep := false) -> void:
	# La cara va pintada en el sprite: ojos, boca y gafas / The face is painted on the sprite: eyes, mouth and glasses
	# Dormido: ojos cerrados (y de vez en cuando un bostezo) / Asleep: eyes closed (and a yawn now and then)
	var face := ""
	if asleep:
		face = "_yawn" if fposmod(t, 9.0) < 1.2 else "_blink"
	elif yawn > 0.3:
		face = "_yawn"
	elif fposmod(t, 3.7) < 0.13 or yawn > 0.5:
		face = "_blink"   # parpadea de vez en cuando / blinks now and then
	Sprites.draw(_ci, _sp("kroker_head" + face + ("_g" if glasses else "")), mod)


## Gafas de sol de Lil Key encima de las suyas: cristales negros con un brillo rosa y cian
## Lil Key's sunglasses over his own: black lenses with a pink and cyan shine
static func _shades(t: float) -> void:
	var ink := Color("15131f")
	for cx in [90.0, 110.0]:
		_ci.draw_rect(Rect2(cx - 9.0, 139.0, 18.0, 12.0), ink)
		_ci.draw_rect(Rect2(cx - 7.0, 151.0, 14.0, 2.0), ink)
		_ci.draw_rect(Rect2(cx - 6.0, 141.0, 5.0, 2.0), Color("ff8fb0") if cx < 100.0 else Color("8fe0ff"))
	_ci.draw_rect(Rect2(99.0, 141.0, 2.0, 3.0), ink)
	_ci.draw_rect(Rect2(76.0, 141.0, 5.0, 2.0), ink)
	_ci.draw_rect(Rect2(119.0, 141.0, 5.0, 2.0), ink)
	# Destello que cruza de vez en cuando / A glint that sweeps across now and then
	var g := fposmod(t, 3.0)
	if g < 0.25:
		_ci.draw_rect(Rect2(82.0 + g * 120.0, 141.0, 3.0, 8.0), Color(1, 1, 1, 0.7))


## Sombrero de detective del último sueño: fieltro oscuro con cinta roja
## The last dream's detective hat: dark felt with a red band
static func _fedora() -> void:
	var felt := Color("2a2830")
	var dark := Color("17161c")
	var ink := Color("0c0b10")
	# Copa con la hendidura arriba / Crown with the dent on top
	_ci.draw_colored_polygon(PackedVector2Array([Vector2(78, 116), Vector2(80, 92), Vector2(90, 86), Vector2(100, 90), Vector2(110, 86), Vector2(120, 92), Vector2(122, 116)]), ink)
	_ci.draw_colored_polygon(PackedVector2Array([Vector2(80, 114), Vector2(82, 94), Vector2(90, 89), Vector2(100, 93), Vector2(110, 89), Vector2(118, 94), Vector2(120, 114)]), felt)
	_ci.draw_rect(Rect2(84, 94, 4, 18), Color(1, 1, 1, 0.08))
	_ci.draw_rect(Rect2(80, 104, 40, 8), Color("c8283a"))
	_ci.draw_rect(Rect2(80, 104, 40, 2), Color("e85a68"))
	# Ala ancha, un poco ladeada / Wide brim, slightly tilted
	_ci.draw_colored_polygon(PackedVector2Array([Vector2(62, 118), Vector2(78, 111), Vector2(122, 109), Vector2(140, 114), Vector2(136, 121), Vector2(100, 120), Vector2(66, 124)]), ink)
	_ci.draw_colored_polygon(PackedVector2Array([Vector2(65, 118), Vector2(79, 113), Vector2(121, 111), Vector2(137, 115), Vector2(134, 119), Vector2(100, 118), Vector2(68, 121)]), dark)


## Cabeza dormida sobre la almohada (vista desde arriba) / Sleeping head on the pillow (top view)
static func draw_sleeping(ci: CanvasItem, center: Vector2, scale: float, _t: float, turn := 0.0) -> void:
	ci.draw_set_transform(center, -0.25 + turn, Vector2(scale, scale))
	ci.draw_colored_polygon(_ellipse(Vector2(0, 2), Vector2(22, 25)), SKIN)
	ci.draw_colored_polygon(PackedVector2Array([
		Vector2(-24, 4), Vector2(-22, -14), Vector2(-12, -26), Vector2(4, -29), Vector2(18, -22), Vector2(25, -6),
		Vector2(18, -10), Vector2(10, -6), Vector2(2, -12), Vector2(-6, -6), Vector2(-14, -10),
	]), HAIR)
	ci.draw_arc(Vector2(-8, 6), 4, 0.2, PI - 0.2, 8, Color("5a4258"), 1.5, true)
	ci.draw_arc(Vector2(8, 6), 4, 0.2, PI - 0.2, 8, Color("5a4258"), 1.5, true)
	ci.draw_circle(Vector2(-11, 13), 4, Color("f2a0ad", 0.3))
	ci.draw_circle(Vector2(11, 13), 4, Color("f2a0ad", 0.3))
	ci.draw_set_transform(Vector2.ZERO)


# --- Armas / Weapons --------------------------------------------------------

static func _bat(t: float, attack: float, hand: Vector2, arm: float, mod: Color, left := false) -> void:
	# En la izquierda descansa inclinado hacia atrás y golpea hacia delante / In the left hand it rests tilted back and swings forward
	var rot := (-0.5 + attack * 1.4 + arm * 0.3) if left else (0.55 - attack * 2.2 + arm * 0.5)
	_use(Transform2D(rot + sin(t * 1.6) * 0.03, hand + Vector2(2, 2)))
	Sprites.draw(_ci, _sp("weapon_bat"), mod)
	_use(Transform2D.IDENTITY)


static func _pillow(t: float, attack: float, hand: Vector2, mod: Color) -> void:
	# La sujeta con la mano izquierda y la empuja al atacar / Held in the left hand, shoved forward on attack
	_use(Transform2D(-0.12 + sin(t * 1.2) * 0.03 + attack * 0.25, hand + Vector2(-8 + attack * 18.0, -26)))
	Sprites.draw(_ci, _sp("weapon_pillow"), mod)
	_use(Transform2D.IDENTITY)


static func _book(t: float, cast: float, hand: Vector2, mod: Color, left := false) -> void:
	var y := sin(t * 1.8) * 4.0
	# En la mano izquierda flota hacia fuera, no encima del cuerpo / In the left hand it floats outwards, not over the body
	_use(Transform2D((0.12 + cast * 0.3) if left else (-0.12 - cast * 0.3), hand + Vector2(-20 if left else 20, -26 + y)))
	var glow := 50.0 + cast * 40.0
	_ci.draw_texture_rect(DreamBackground.soft_texture(), Rect2(-glow, -glow - 6, glow * 2, glow * 2), false, Color(UITheme.GOLD, 0.35 + cast * 0.4))
	Sprites.draw(_ci, _sp("weapon_book"), mod)
	# Chispas eléctricas / Electric sparks
	var rng := RandomNumberGenerator.new()
	rng.seed = int(t * 8.0)
	for s in 2:
		var p := Vector2(rng.randf_range(-8, 8), -12)
		var pts := PackedVector2Array([p])
		for i in 4:
			p += Vector2(rng.randf_range(-8, 8), -rng.randf_range(5, 9))
			pts.append(p)
		_ci.draw_polyline(pts, Color(ACCENT["book"], 0.85), 1.4, true)
	_use(Transform2D.IDENTITY)


## Mano haciendo la pistola (sprite con la forma que pidió el autor: puño redondeado, pulgar
## recto hacia arriba e índice apuntando) y un fogonazo en la punta al disparar.
## "base" es la transformación del lienzo donde se dibuja.
## Hand making a finger gun (sprite shaped as the author asked: rounded fist, thumb straight up
## and index finger pointing) and a flash at the tip when firing. "base" is the canvas transform.
const FINGER_TIP := Vector2(18.5, -3.0)


static func finger_gun(ci: CanvasItem, base: Transform2D, hand: Vector2, dir: Vector2, cast: float, sprite := "weapon_finger", scale := 1.0) -> void:
	var flip := -1.0 if dir.x < 0.0 else 1.0
	var local := Transform2D(dir.angle(), Vector2(scale, scale * flip), 0.0, hand)
	ci.draw_set_transform_matrix(base * local)
	Sprites.draw(ci, _sp(sprite))
	if cast > 0.4:
		var k := (cast - 0.4) / 0.6
		ci.draw_circle(FINGER_TIP + Vector2(4, 0), 7.0 * k, Color(ACCENT["finger"], 0.8 * k))
		ci.draw_circle(FINGER_TIP + Vector2(4, 0), 3.5 * k, Color(1, 1, 1, 0.9 * k))
	ci.draw_set_transform_matrix(base)


## Recarga de la pistola de dedos: el dedo da dos vueltas como un revólver, hace "clic" con un
## fogonazo pequeño y Kroker sopla el humo de la punta
## Finger-gun reload: the finger spins twice like a revolver, goes "click" with a small flash
## and Kroker blows the smoke off the tip
static func _finger_reload(ci: CanvasItem, t: float, hand: Vector2, arm_dir: Vector2) -> void:
	var u := 1.0 - _reload
	var k := clampf((u - 0.18) / 0.34, 0.0, 1.0)
	var spin := TAU * 2.0 * (k * k * (3.0 - 2.0 * k))
	var dir := arm_dir.rotated(spin)
	var click := clampf(1.0 - absf(u - 0.58) / 0.06, 0.0, 1.0)
	finger_gun(ci, _xf, hand + dir * 3.0, dir, click, "weapon_finger", 1.0)
	# Humo que sale de la punta y se va al soplar / Smoke from the tip, blown away
	if u > 0.58 and u < 0.95:
		var tip := hand + arm_dir * 24.0 + arm_dir.orthogonal() * -3.0
		var blow := clampf((u - 0.7) / 0.2, 0.0, 1.0)
		for i in 3:
			var ph := fposmod(t * 1.6 + i * 0.33, 1.0)
			var p := tip + Vector2(sin(t * 5.0 + i * 2.0) * 3.0 + blow * 30.0 * ph, -ph * 26.0)
			ci.draw_circle(p, 3.0 + ph * 5.0, Color(0.92, 0.9, 1.0, 0.5 * (1.0 - ph) * (1.0 - blow * 0.8)))


## El portátil abierto en la mano; al poner una torreta, la pantalla brilla
## The open laptop in the hand; when placing a turret, the screen glows
static func _laptop(t: float, cast: float, hand: Vector2, mod: Color) -> void:
	_use(Transform2D(-0.08 - cast * 0.15, hand + Vector2(14, -4)))
	var glow := 26.0 + cast * 30.0
	_ci.draw_texture_rect(DreamBackground.soft_texture(), Rect2(-glow, -16 - glow, glow * 2, glow * 2), false, Color(ACCENT["laptop"], 0.18 + cast * 0.4))
	Sprites.draw(_ci, _sp("weapon_laptop"), mod)
	# Líneas de código que van subiendo / Lines of code scrolling up
	for i in 4:
		var y := -8.0 - fposmod(t * 18.0 + i * 6.0, 24.0)
		var w := 8.0 + float((i * 7 + int(t * 3.0)) % 5) * 4.0
		_ci.draw_rect(Rect2(-14, y, w, 2), Color(ACCENT["laptop"], 0.85))


## Bota steampunk sobre el pie (en el giro de la pierna); el motor del talón echa llamas al patear
## Steampunk boot on the foot (in the leg's rotation); the heel engine blows flames when kicking
static func _boot(side: String, t: float, thrust: float, mod: Color) -> void:
	Sprites.draw(_ci, _sp("weapon_boot_" + side), mod)
	var cx := 87.5 if side == "l" else 112.5
	var heel := Vector2(cx - 23, 286)
	var puff := 0.25 + 0.15 * sin(t * 9.0 + cx)
	var k := maxf(thrust, 0.0)
	if k > 0.02:
		var ray_len := 10.0 + 22.0 * k * (1.0 + 0.2 * sin(t * 40.0))
		_ci.draw_texture_rect(DreamBackground.soft_texture(), Rect2(heel - Vector2(ray_len + 10, 14), Vector2(ray_len + 20, 28)), false, Color("ff9a3a", 0.4 * k))
		_ci.draw_colored_polygon(PackedVector2Array([heel + Vector2(0, -5), heel + Vector2(-ray_len, 0), heel + Vector2(0, 5)]), Color("ff9a3a", 0.9))
		_ci.draw_colored_polygon(PackedVector2Array([heel + Vector2(0, -2.5), heel + Vector2(-ray_len * 0.55, 0), heel + Vector2(0, 2.5)]), Color("ffe8a0"))
	else:
		# Un hilillo de vapor / A little wisp of steam
		var ph := fposmod(t * 0.9 + cx * 0.01, 1.0)
		_ci.draw_circle(heel + Vector2(-4 - ph * 6.0, -ph * 26.0), 3.0 + ph * 4.0, Color(1, 1, 1, puff * (1.0 - ph)))


## El mando de las botas en la mano, con su antena y la luz que parpadea
## The boots' remote in the hand, with its antenna and blinking light
static func _remote(t: float, a: float, hand: Vector2, mod: Color) -> void:
	_use(Transform2D(-0.15 - a * 0.2, hand + Vector2(4, -2)))
	Sprites.draw(_ci, _sp("weapon_remote"), mod)
	if fmod(t, 0.8) < 0.4 or a > 0.3:
		_ci.draw_rect(Rect2(-2, -30, 4, 4), Color("ff5a3a"))
	_use(Transform2D.IDENTITY)


## La pelota en la mano, botando un poco; al chutar sale de la mano / The ball in the hand, bobbing a little; when kicked it leaves the hand
static func _ball(t: float, attack: float, hand: Vector2, mod: Color) -> void:
	var y := absf(sin(t * 3.0)) * -5.0
	_use(Transform2D(t * 0.6 + attack, hand + Vector2(16 + attack * 14.0, 10 + y)))
	Sprites.draw(_ci, _sp("weapon_ball"), mod)
	_use(Transform2D.IDENTITY)


## El yoyó cuelga de la mano y sube y baja solo (el «dormilón»); cuando está fuera, solo la cuerda
## The yo-yo hangs from the hand, bobbing up and down by itself (the "sleeper"); when it's out, just the string
static func _yoyo(t: float, attack: float, hand: Vector2, mod: Color) -> void:
	if yoyo_out:
		return
	var drop := 6.0 + 8.0 * (0.5 + 0.5 * sin(t * 3.4)) - attack * 14.0
	var at := hand + Vector2(4, drop)
	# Sin enemigos a tiro y quieto, hace «la vuelta al mundo»: el yoyó gira alrededor de la mano
	# With no enemies in reach and standing still, he does "around the world": the yo-yo circles the hand
	if yoyo_idle > 0.0:
		var ang := t * 7.0
		var loop := hand + Vector2(sin(ang) * 26.0, -cos(ang) * 26.0 + 4.0)
		at = at.lerp(loop, yoyo_idle)
	_use(Transform2D.IDENTITY)
	_ci.draw_line(hand + Vector2(2, 2), at, Color(0.98, 0.95, 0.9, mod.a * 0.9), 1.5)
	_use(Transform2D(0.0, Vector2(0.6 + 0.4 * absf(cos(t * 9.0)), 1.0), 0.0, at))
	Sprites.draw(_ci, _sp("weapon_yoyo"), mod)
	_use(Transform2D.IDENTITY)


## El osito en la mano izquierda; al atacar lo estira hacia delante / The teddy in the left hand; pushed forward to attack
static func _teddy(t: float, attack: float, hand: Vector2, mod: Color) -> void:
	_use(Transform2D(-0.1 + sin(t * 1.3) * 0.05 + attack * 0.3, hand + Vector2(-4 + attack * 14.0, -14)))
	Sprites.draw(_ci, _sp("weapon_teddy"), mod)
	_use(Transform2D.IDENTITY)


static func _vacuum_tank(t: float, mod: Color) -> void:
	Sprites.draw(_ci, _sp("weapon_tank"), mod)
	# La ventanita brilla con lo que ha tragado / The little window glows with what it swallowed
	_ci.draw_texture_rect(DreamBackground.soft_texture(), Rect2(Vector2(148, 244) - Vector2(16, 18), Vector2(32, 36)), false,
		Color(ACCENT["vacuum"], 0.3 + 0.2 * sin(t * 4.0)))


static func _vacuum_nozzle(t: float, aim: Vector2, sucking: bool, hand: Vector2, mod: Color) -> void:
	var dir := aim.normalized() if aim.length() > 0.01 else Vector2(1, 0.5).normalized()
	var tip := hand + dir * 52.0
	# Manguera de la cisterna a la mano / Hose from the tank to the hand
	var a := BODY_SQ * Vector2(150, 226)
	var mid := Vector2(168, 246)
	var pts := PackedVector2Array()
	for i in 17:
		var s := i / 16.0
		pts.append(a.lerp(mid, s).lerp(mid.lerp(hand, s), s))
	_ci.draw_polyline(pts, Color("2f3361"), 7.0, true)
	_ci.draw_polyline(pts, Color("4a4f86"), 5.0, true)
	_ci.draw_polyline(pts, Color("7a80bd", 0.6), 1.5, true)
	_ci.draw_line(hand, tip, Color("8f8ab3"), 6.0, true)
	_ci.draw_line(hand, tip, Color("cfcaea"), 3.5, true)
	_use(Transform2D(dir.angle(), tip))
	Sprites.draw(_ci, _sp("weapon_nozzle"), mod)
	if sucking:
		for i in 3:
			var r := fposmod(t * 40.0 + i * 10.0, 30.0)
			_ci.draw_arc(Vector2(14 + 30 - r, 0), 3.0 + (30.0 - r) * 0.4, PI - 0.8, PI + 0.8, 10,
				Color(ACCENT["vacuum"], 0.8 * r / 30.0), 1.4, true)
	_use(Transform2D.IDENTITY)


# --- Utilidades / Helpers ---------------------------------------------------

static func _use(local: Transform2D) -> void:
	_local = local
	_ci.draw_set_transform_matrix(_xf * _sq * local)


static func _ellipse(c: Vector2, r: Vector2, n := 28) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in n:
		var a := TAU * i / n
		pts.append(c + Vector2(cos(a) * r.x, sin(a) * r.y))
	return pts
