"""Muebles y objetos del plano astral (el lobby), en pixel art plano a escala 1:1 con la pantalla
pequeña (960 x 540). Cada pieza se dibuja con su punto de apoyo en el suelo en (0, 0), así en el
juego se coloca en su sitio y se ordena por profundidad con Kroker.
Furniture and props for the astral plane (the lobby), in flat pixel art at 1:1 with the small
screen (960 x 540). Each piece is drawn with its footing on the ground at (0, 0), so in game it
is placed at its spot and depth-sorted with Kroker.

Lo llama tools/make_sprites.py / Called by tools/make_sprites.py
"""

NIGHT = "#221e54"


def build(ms):
    mix, light, dark, rect_d, ellipse_d, star_d = ms.mix, ms.light, ms.dark, ms.rect_d, ms.ellipse_d, ms.star_d

    def ng(c, k=0.28):
        """El mismo filtro nocturno que el terreno / The same night filter as the terrain"""
        return mix(c, NIGHT, k)

    def hs(d, base, sh=0.42, rim=0.45, stroke=True, rim_c="#e8e4ff"):
        """Forma con sombra dura abajo a la derecha y filo de luz arriba a la izquierda
        Shape with a hard shadow bottom-right and a light edge top-left"""
        i = ms.uid()
        out = ["<defs><clipPath id='c%s'><path d='%s'/></clipPath></defs><path d='%s' fill='%s'/>" % (i, d, d, base),
               "<g clip-path='url(#c%s)'>" % i,
               "<path d='%s%s' transform='translate(-2.2,-1.8)' fill-rule='evenodd' fill='%s'/>" % (ms.BIG, d, mix(base, dark(base, 0.6), sh))]
        if rim > 0:
            out.append("<path d='%s%s' transform='translate(1.1,1.1)' fill-rule='evenodd' fill='%s'/>" % (ms.BIG, d, mix(base, rim_c, rim * 0.5)))
        out.append("</g>")
        if stroke:
            out.append("<path d='%s' fill='none' stroke='%s' stroke-width='1' stroke-linejoin='round'/>" % (d, dark(base, 0.5)))
        return "".join(out)

    def R(x, y, w, h, c, **k):
        return hs(rect_d(x, y, w, h), c, **k)

    def F(x, y, w, h, c):
        return "<rect x='%g' y='%g' width='%g' height='%g' fill='%s'/>" % (x, y, w, h, c)

    def E(cx, cy, rx, ry, c, **k):
        return hs(ellipse_d(cx, cy, rx, ry), c, **k)

    def P(pts, c, **k):
        d = "M" + " L".join("%g,%g" % p for p in pts) + " Z"
        return hs(d, c, **k)

    def put(name, x, y, w, h, body):
        ms.add(name, x, y, w, h, body, px=1.0, flat=True, outline="#140e26")

    # --- Plaza central / Central plaza ---
    STONE, STONE_L, STONE_D = "#6e66b8", "#8f86d6", "#4a4292"
    GOLD = "#f6d993"
    b = E(0, -4, 34, 12, STONE_D)
    b += E(0, -9, 34, 12, STONE)
    b += E(0, -10, 28, 9, "#1e2a6a", stroke=False, rim=0)
    b += E(0, -10, 22, 6, "#2a3c8a", stroke=False, rim=0)
    b += R(-4, -38, 8, 30, STONE)
    b += E(0, -38, 14, 5, STONE_L)
    b += E(0, -39, 10, 3, "#2a3c8a", stroke=False, rim=0)
    b += R(-2, -50, 4, 12, STONE)
    b += hs(star_d(0, -56, 7, 0.45), GOLD, rim=0.6)
    put("hub_fountain", -36, -66, 72, 70, b)

    b = R(-5, -3, 10, 3, STONE_D)
    b += R(-2, -34, 4, 31, STONE)
    b += R(-5, -46, 10, 12, "#3a3480")
    b += F(-3, -44, 6, 8, "#9be3ff")
    b += P([(-6, -46), (0, -51), (6, -46)], STONE_L)
    put("hub_lantern", -8, -54, 16, 56, b)

    # Atril del álbum de pegatinas: peana de piedra, columna de madera torneada con aros dorados,
    # pupitre inclinado y el álbum abierto con pegatinas y una cinta marcapáginas
    # Sticker album lectern: stone plinth, turned wooden column with gold rings, slanted desk and
    # the open album with stickers and a ribbon bookmark
    WOOD, WOOD_L, WOOD_D = ng("#9a6440"), ng("#c08a5a"), ng("#5e3a26")
    PAPER, PAPER_S = ng("#f6eed8", 0.12), ng("#e2d4b2", 0.15)
    b = E(0, -3, 15, 4.5, STONE_D)
    b += E(0, -6, 12, 3.6, STONE)
    b += R(-6, -11, 12, 5, WOOD_D)                      # pie / foot
    b += P([(-3.5, -31), (3.5, -31), (4.5, -11), (-4.5, -11)], WOOD)   # columna / column
    b += F(-1.8, -30, 1.2, 18, WOOD_L)                   # brillo de la madera / wood sheen
    b += R(-5.5, -16, 11, 2.6, GOLD, rim=0.7)            # aros / rings
    b += R(-5, -27, 10, 2.4, GOLD, rim=0.7)
    b += R(-8, -35, 16, 5, WOOD_D)                       # capitel / capital
    b += P([(-17, -49), (17, -49), (20, -37), (-20, -37)], WOOD)       # pupitre / desk
    b += R(-21, -38, 42, 3.4, WOOD_D)                    # reborde / lip
    b += P([(-16, -50), (16, -50), (18.5, -39), (-18.5, -39)], ng("#8a2e52"), rim=0.3)   # tapas / covers
    b += P([(-15, -50), (-0.6, -47.6), (-0.6, -38.6), (-17, -40.4)], PAPER, rim=0.2)    # hoja izq. / left page
    b += P([(15, -50), (0.6, -47.6), (0.6, -38.6), (17, -40.4)], PAPER_S, rim=0.2)      # hoja der. / right page
    b += F(-0.7, -48, 1.4, 9.6, ng("#c9b890", 0.15))     # lomo / spine
    for y in (-46.0, -43.6):                              # renglones / ruled lines
        b += F(-13, y, 4, 0.7, PAPER_S) + F(9.5, y + 0.4, 4.5, 0.7, ng("#cbbd98", 0.15))
    b += hs(star_d(-8.5, -44.2, 4.2, 0.5), ng("#ffa0d4", 0.05), sh=0.15, rim=0.8)   # pegatina estrella / star sticker
    b += E(7.5, -44.5, 2.8, 2.8, GOLD, rim=0.7)          # medalla / medal
    b += F(6.9, -45.1, 1.2, 1.2, ng("#b27a1e", 0.1))
    b += E(12.2, -41.2, 1.8, 1.8, ng("#8fd8ff", 0.12), rim=0.5)            # pegatina azul / blue sticker
    b += F(-14, -41.4, 3, 2, ng("#9be3a4", 0.12))        # pegatina cuadrada / square sticker
    b += P([(2.2, -39), (4.2, -39), (4.2, -30), (3.2, -31.5), (2.2, -30)], ng("#e04a6a", 0.1), rim=0.3)  # cinta / ribbon
    put("hub_album_lectern", -22, -54, 44, 56, b)

    # --- Svinho: campo de fútbol / football pitch ---
    WH = ng("#f4f1e6", 0.15)
    NET = ng("#c8c4d8", 0.2)
    b = ""
    # Portería de frente, en dos piezas: el fondo (sombra y marco de atrás) y el marco de delante.
    # La red se pinta en el juego entre las dos, para que se hinche cuando entra el balón.
    # Goal face-on, in two pieces: the back (shade and rear frame) and the front frame. The net
    # is painted in game between them, so it bulges when the ball goes in.
    b = P([(-22, -10), (22, -10), (22, -34), (-22, -34)], ng("#1e3a26"), stroke=False, rim=0)   # fondo / back
    b += P([(-27, -27), (27, -27), (22, -34), (-22, -34)], ng("#28452e"), stroke=False, rim=0)    # techo / roof
    b += P([(-27, 0), (-22, -10), (-22, -34), (-27, -27)], ng("#24402a"), stroke=False, rim=0)    # lado / side
    b += P([(27, 0), (22, -10), (22, -34), (27, -27)], ng("#24402a"), stroke=False, rim=0)
    b += "<path d='M-22,-34 L22,-34 M-22,-10 L22,-10 M-22,-10 L-27,0 M22,-10 L27,0' stroke='%s' stroke-width='1.2'/>" % NET
    b += F(-23, -34, 1.6, 24, ng("#d8d4e4", 0.3)) + F(21.4, -34, 1.6, 24, ng("#d8d4e4", 0.3))
    put("hub_goal_back", -31, -38, 62, 40, b)
    b = R(-28.5, -28, 3, 28, WH)      # postes / posts
    b += R(25.5, -28, 3, 28, WH)
    b += R(-28.5, -29, 57, 3, WH)      # larguero / crossbar
    put("hub_goal_front", -31, -38, 62, 40, b)
    b = R(-0.8, -18, 1.6, 18, ng("#e8e4f0"))
    b += P([(0.8, -18), (9, -15), (0.8, -12)], ng("#ffd23a"))
    put("hub_flag", -3, -20, 14, 22, b)
    # Carro de balones: una cesta de alambre llena de balones de verdad (blancos con parches negros)
    # Ball cart: a wire basket full of proper footballs (white with black patches)
    BK = ng("#1e1f2e", 0.1)
    MT, MT_D = ng("#9aa0c0"), ng("#4a4f72")

    def ball(x, y, r=5.5):
        out = E(x, y, r, r, WH, sh=0.5)
        out += F(x - 1.5, y - 1.5, 3, 3, BK) + F(x + r - 2.2, y - 3, 1.4, 2.2, BK)
        return out
    b = ball(-6, -17) + ball(6, -17) + ball(0, -20)
    b += P([(-13, -14), (13, -14), (11, -3), (-11, -3)], ng("#1c2040", 0.1), stroke=False, rim=0)
    b += ball(-5, -9, 4.5) + ball(5, -8, 4.5)
    for x in (-10, -5, 0, 5, 10):
        b += F(x - 0.5, -14, 1.2, 11, MT)
    b += R(-14, -16, 28, 2.5, MT) + R(-12, -5, 24, 2.5, MT_D)
    for x in (-11, 11):
        b += E(x, -1.5, 2, 2, MT_D)
    put("hub_ballbag", -16, -28, 32, 30, b)
    ORG = ng("#ff8a2a")
    b = P([(-5, 0), (5, 0), (5, -1.5), (-5, -1.5)], ng("#c85a1a"), rim=0)
    b += P([(-3.5, -1.5), (3.5, -1.5), (0.8, -10), (-0.8, -10)], ORG)
    b += F(-2.3, -6, 4.6, 1.4, ng("#f4f1e6", 0.2))
    put("hub_cone", -7, -12, 14, 14, b)

    # --- Stolk: gimnasio / gym ---
    MET, MET_D = ng("#9aa0c0"), ng("#4a4f72")
    RED = ng("#d8434f")
    b = R(-16, -6, 3, 6, MET_D) + R(13, -6, 3, 6, MET_D)
    b += R(-18, -11, 36, 6, RED)
    b += R(10, -26, 3, 20, MET_D) + R(-13, -26, 3, 20, MET_D)
    b += R(-15, -27, 30, 2, MET)
    put("hub_bench", -20, -30, 40, 32, b)
    b = R(-22, -4, 44, 4, MET_D)
    b += R(-20, -20, 3, 16, MET_D) + R(17, -20, 3, 16, MET_D)
    b += R(-20, -21, 40, 3, MET)
    b += R(-20, -11, 40, 3, MET)
    for k in range(4):
        x = -16 + k * 9
        b += R(x, -26, 2, 5, "#2b2945") + R(x + 5, -26, 2, 5, "#2b2945") + R(x + 1, -24.5, 5, 1.5, MET)
        b += R(x, -16, 2, 5, "#2b2945") + R(x + 5, -16, 2, 5, "#2b2945") + R(x + 1, -14.5, 5, 1.5, MET)
    put("hub_rack", -24, -30, 48, 32, b)
    b = E(0, -2, 10, 3, MET_D)
    b += R(-1.5, -48, 3, 46, MET_D)
    b += R(-1.5, -48, 12, 3, MET_D)
    b += R(9, -45, 1, 6, MET)
    b += hs("M4,-39 L16,-39 L16,-16 Q10,-12 4,-16 Z", RED)
    b += R(4, -36, 12, 2, ng("#2b2945"), stroke=False, rim=0)
    put("hub_bag", -12, -52, 32, 54, b)

    # --- Silly: cuarto oscuro con pantallas / dark room with screens ---
    DK, DK2 = "#1e1f2e", "#2b2c40"
    b = R(-34, -16, 68, 5, DK2)
    b += R(-32, -11, 3, 11, DK) + R(29, -11, 3, 11, DK)
    for (x, y, w, h) in ((-33, -40, 20, 16), (-10, -46, 20, 18), (13, -40, 20, 16)):
        b += R(x, y, w, h, DK)
        b += F(x + 2, y + 2, w - 4, h - 4, "#06140c")
        b += R(x + w / 2 - 1.5, y + h, 3, -y - h - 16, DK)
    b += R(-12, -19, 24, 3, "#3a3c58")
    put("hub_monitors", -38, -50, 76, 52, b)
    b = R(-7, -36, 14, 36, DK)
    for y in range(-32, -4, 4):
        b += F(-5, y, 10, 1.5, "#2b2c40")
    put("hub_server", -10, -40, 20, 42, b)
    b = E(0, -3, 9, 3, DK)
    b += R(-1, -14, 2, 11, DK)
    b += R(-8, -18, 16, 4, "#3a2a5a")
    b += R(-7, -34, 14, 16, "#3a2a5a")
    put("hub_gamerchair", -11, -38, 22, 40, b)
    b = ""
    for ang in (-1, 1):
        b += "<path d='M0,-4 L%g,-1' stroke='%s' stroke-width='2'/>" % (ang * 11, DK)
        b += E(ang * 11, -1, 2, 1.5, "#141226", stroke=False, rim=0)
    b += R(-1.5, -12, 3, 8, DK)
    b += R(-13, -14, 26, 4, "#2a1f48")
    b += hs("M-13,-12 L-14,-36 Q-14,-42 -8,-42 L8,-42 Q14,-42 14,-36 L13,-12 Z", "#3a2a5a")
    b += F(-6, -40, 3, 27, ng("#2fbf7a", 0.1)) + F(3, -40, 3, 27, ng("#2fbf7a", 0.1))
    b += R(-8, -48, 16, 7, "#3a2a5a")
    put("hub_gamerchair_back", -16, -50, 32, 52, b)

    # --- Doc: clínica podológica / podiatry clinic ---
    CH = ng("#c9cce0", 0.2)
    b = R(-26, -10, 3, 10, CH) + R(23, -10, 3, 10, CH)
    b += R(-28, -16, 56, 7, ng("#5b9ad6"))
    b += R(-30, -18, 10, 4, ng("#f4f4fa", 0.15))
    # El pie gigante, de perfil y de pie sobre la camilla, con su calcetín de rayas
    # The giant foot, side-on and standing on the couch, with its striped sock
    SK = ng("#f2c9a8", 0.15)
    SKD = dark(SK, 0.22)
    b += hs("M-16,-16 L26,-16 C29,-16 30,-22 25,-23 L16,-24 C11,-26 6,-30 1,-35 L-2,-44 L-16,-44 L-17,-36 C-20,-32 -22,-26 -21,-21 C-21,-17 -19,-16 -16,-16 Z", SK)
    for (x, y, rx, ry) in ((23, -20, 5, 4), (17, -22.5, 3.2, 3), (12.6, -24.6, 2.7, 2.6), (9, -26.8, 2.3, 2.2)):
        b += E(x, y, rx, ry, SK, rim=0.35)
    b += E(26, -21, 1.6, 1.3, ng("#ffe0e0", 0.1), stroke=False, rim=0)
    b += E(-9, -34, 2, 2, SKD, stroke=False, rim=0)
    b += "<path d='M-12,-17 C-6,-19 2,-19 8,-17' fill='none' stroke='%s' stroke-width='1'/>" % SKD
    # Calcetín / Sock
    SO = ng("#ece8f4", 0.2)
    b += R(-18, -50, 17, 10, SO)
    b += F(-18, -47, 17, 2, ng("#e2434f")) + F(-18, -43, 17, 2, ng("#5b9ad6"))
    b += R(-19, -52, 19, 3, ng("#ffffff", 0.2))
    put("hub_couch", -34, -54, 66, 56, b)
    b = R(-11, -30, 22, 30, ng("#e8eaf4", 0.2))
    b += R(-9, -28, 9, 26, ng("#d8dcec", 0.2)) + R(0, -28, 9, 26, ng("#d8dcec", 0.2))
    b += F(-3, -42, 6, 10, ng("#e2434f")) + F(-6, -39, 12, 4, ng("#e2434f"))
    b += R(-11, -44, 22, 14, ng("#e8eaf4", 0.2))
    b += F(-2, -41, 4, 8, ng("#e2434f")) + F(-5, -39, 10, 4, ng("#e2434f"))
    put("hub_cabinet", -13, -46, 26, 48, b)
    # Lámina de reflexología: la planta del pie por zonas de colores, con sus etiquetas, enrollable
    # y colgada de un pie metálico con ruedas
    # Reflexology chart: the sole of the foot in coloured zones, with its labels, a roll-up sheet
    # hanging from a metal stand on wheels
    STEEL = ng("#9aa0c0")
    b = R(-1, -10, 2, 10, STEEL) + R(-11, -3, 22, 2, STEEL)
    b += F(-11, -1, 2, 2, "#1a1430") + F(9, -1, 2, 2, "#1a1430")
    b += R(-17, -60, 34, 50, ng("#f7f3e8", 0.12), sh=0.15)
    b += R(-19, -62, 38, 4, ng("#8a5a3e")) + R(-19, -12, 38, 3, ng("#8a5a3e"))
    b += F(-13, -56, 26, 4, ng("#4a9ac0", 0.12)) + F(-9, -55, 5, 2, ng("#f7f3e8", 0.12)) + F(-2, -55, 10, 2, ng("#f7f3e8", 0.12))
    sole = "M-5,-15 Q-8,-17 -7,-23 Q-6,-29 -8,-35 Q-10,-42 -4,-44 Q4,-46 7,-42 Q9,-37 6,-30 Q4,-25 5,-20 Q5,-15 0,-14 Q-3,-14 -5,-15 Z"
    i = ms.uid()
    b += "<defs><clipPath id='s%s'><path d='%s'/></clipPath></defs><path d='%s' fill='%s'/>" % (i, sole, sole, ng("#f0c4a4", 0.1))
    b += "<g clip-path='url(#s%s)'>" % i
    b += F(-12, -48, 24, 9, ng("#ff8f9e", 0.1)) + F(-12, -39, 24, 6, ng("#f6d06a", 0.1)) + F(-12, -33, 11, 8, ng("#7fd49a", 0.1))
    b += F(-1, -33, 12, 8, ng("#f0c4a4", 0.1)) + F(-12, -21, 24, 9, ng("#8fb8ff", 0.1)) + "</g>"
    b += "<path d='%s' fill='none' stroke='%s' stroke-width='1.1'/>" % (sole, ng("#8a4a3a", 0.1))
    for (x, y, r) in ((-6, -48, 2.5), (-1, -49, 1.7), (2.5, -48.5, 1.5), (5.5, -47, 1.4), (8, -44.5, 1.2)):
        b += E(x, y, r, r, ng("#ff8f9e", 0.1), rim=0, sh=0)
    # Líneas a las etiquetas / Leader lines to the labels
    for (y, c) in ((-42, "#c84a5e"), (-36, "#b8861e"), (-18, "#3f62b8")):
        b += F(8, y, 4, 1, ng(c, 0.1)) + F(12, y - 1, 3, 3, ng(c, 0.1))
    b += F(-14, -30, 6, 1, ng("#3f9a5e", 0.1)) + F(-15, -31, 3, 3, ng("#3f9a5e", 0.1))
    put("hub_poster", -21, -64, 42, 66, b)
    # Maqueta anatómica: un pie de perfil con media piel levantada que deja ver los huesos, en una
    # peana de madera con plaquita
    # Anatomical model: a foot in profile with half the skin lifted to show the bones, on a wooden
    # plinth with a little plaque
    b = R(-18, -7, 36, 7, ng("#7a4a30")) + R(-16, -10, 32, 3, ng("#9a6240")) + R(-6, -6, 12, 4, ng("#e0b04a", 0.1), rim=0.2)
    foot = "M-13,-10 Q-16,-13 -14,-18 L-12,-36 L-1,-36 L0,-25 Q6,-21 13,-17 Q18,-14 16,-10 Z"
    b += hs(foot, ng("#f0c09c", 0.12))
    cut = "M-10,-36 L-2,-36 L-1,-24 Q5,-20 12,-16 Q14,-14 12,-13 L-9,-13 Q-12,-15 -11,-20 Z"
    b += hs(cut, ng("#b84a52", 0.12), rim=0, sh=0.2)
    BONE_ = ng("#fbf4e0", 0.06)
    b += R(-9, -36, 3, 13, BONE_, rim=0, sh=0.15) + R(-5, -36, 2, 13, BONE_, rim=0, sh=0.15)       # tibia y peroné / tibia and fibula
    b += E(-6, -21, 4, 2.6, BONE_, rim=0, sh=0.15) + E(-8, -16, 3.4, 2.6, BONE_, rim=0, sh=0.15)   # astrágalo y calcáneo / talus and heel
    b += "<path d='M-2,-20 L5,-16.5 M-2,-17.5 L5,-14.5' stroke='%s' stroke-width='1.8'/>" % BONE_
    b += F(6, -17, 3, 2, BONE_) + F(6, -14, 3, 1.5, BONE_) + F(10, -15, 2, 1.5, BONE_)
    put("hub_footmodel", -20, -40, 40, 42, b)

    # --- Mr. Ad: escaparate de teles / TV shop window ---
    WALL, WALL_D = ng("#6a4a6a"), ng("#4a3450")
    b = R(-100, -96, 200, 96, WALL)
    for y in range(-90, -10, 8):
        off = 0 if (y // 8) % 2 else 10
        for x in range(-100 + off, 100, 20):
            b += F(x, y, 1, 7, WALL_D)
        b += F(-100, y + 7, 200, 1, WALL_D)
    # Toldo de rayas / Striped awning
    for k in range(10):
        c = ng("#ffb04a") if k % 2 == 0 else ng("#f4f1e6", 0.2)
        b += P([(-104 + k * 20.8, -96), (-104 + (k + 1) * 20.8, -96), (-104 + (k + 1) * 20.8, -84), (-104 + k * 20.8, -84)], c, stroke=False, rim=0.3)
    for k in range(10):
        b += "<path d='M%g,-84 Q%g,-79 %g,-84' fill='%s'/>" % (-104 + k * 20.8, -104 + k * 20.8 + 10.4, -104 + (k + 1) * 20.8, ng("#ffb04a") if k % 2 == 0 else ng("#f4f1e6", 0.2))
    b += R(-104, -97, 208, 3, ng("#c9a27a"))
    # Escaparate con 6 teles / Window with 6 TVs
    b += R(-90, -76, 180, 64, ng("#c9a27a"))
    b += F(-86, -72, 172, 56, "#120e2a")
    for k in range(3):
        x = -84 + k * 57
        b += R(x, -71, 54, 52, ng("#9aa0c0"))
        b += F(x + 4, -67, 46, 38, "#1e3a50")
        b += F(x + 4, -27, 46, 6, ng("#7a80a0"))
        b += E(x + 40, -24, 2, 2, "#2b2945", stroke=False, rim=0) + E(x + 46, -24, 2, 2, "#2b2945", stroke=False, rim=0)
        b += F(x + 6, -26, 20, 3, "#2b2945")
    b += R(-92, -14, 184, 6, ng("#c9a27a"))
    b += F(-92, -8, 184, 8, WALL_D)
    put("hub_shopfront", -106, -100, 212, 102, b)
    # Tele pequeña en su carrito / Small TV on its trolley
    b = R(-9, -12, 18, 3, ng("#4a4f72"))
    b += R(-8, -9, 2, 9, ng("#4a4f72")) + R(6, -9, 2, 9, ng("#4a4f72"))
    b += R(-12, -32, 24, 20, ng("#8a6440"))
    b += F(-9, -29, 16, 13, "#1e3a50")
    b += E(10, -26, 1.2, 1.2, "#2b2945", stroke=False, rim=0) + E(10, -21, 1.2, 1.2, "#2b2945", stroke=False, rim=0)
    b += "<path d='M-4,-32 L-8,-38 M2,-32 L6,-39' stroke='%s' stroke-width='1'/>" % ng("#c9cce0")
    put("hub_tv", -14, -42, 28, 44, b)

    # --- El Pinche: cocina en llamas / kitchen on fire ---
    TILE, TILE_D = ng("#e8e2d4", 0.3), ng("#c8c0b0", 0.3)
    STEEL, STEEL_D = ng("#a8aec8"), ng("#6a7090")
    b = R(-60, -70, 120, 40, TILE)
    for y in range(-66, -30, 6):
        b += F(-60, y, 120, 1, TILE_D)
    for x in range(-56, 60, 8):
        b += F(x, -70, 1, 40, TILE_D)
    b += P([(-30, -70), (30, -70), (22, -84), (-22, -84)], STEEL)
    b += R(-60, -32, 120, 6, STEEL)
    b += R(-58, -26, 116, 26, STEEL_D)
    for x in (-54, -16, 22):
        b += R(x, -22, 32, 18, STEEL)
        b += F(x + 4, -16, 24, 1.5, STEEL_D)
    for x in (-38, 0, 38):
        b += E(x, -30, 9, 2.5, "#2b2945", stroke=False, rim=0)
    # Sartenes colgadas / Hanging pans
    for x in (-50, 46):
        b += "<path d='M%g,-70 L%g,-62' stroke='%s' stroke-width='1'/>" % (x, x, STEEL_D)
        b += E(x, -56, 6, 6, "#2b2945")
    put("hub_stove", -64, -88, 128, 90, b)
    b = R(-12, -46, 24, 46, ng("#e8eaf4", 0.25))
    b += F(-12, -30, 24, 1, ng("#9aa0c0"))
    b += R(7, -42, 2, 9, ng("#9aa0c0")) + R(7, -26, 2, 12, ng("#9aa0c0"))
    b += R(-6, -40, 6, 5, ng("#ff8fb0")) + R(1, -38, 4, 5, ng("#8fe0ff"))
    put("hub_fridge", -14, -48, 28, 50, b)
    b = P([(-6, 0), (-7, -18), (-4, -22), (4, -22), (7, -18), (6, 0)], ng("#e2434f"))
    b += R(-3, -27, 6, 5, "#2b2945")
    b += R(2, -27, 7, 2, "#2b2945")
    put("hub_extinguisher", -9, -30, 20, 32, b)
    # El soplete tirado en el suelo, todavía encendido (la llamita azul se pinta en el juego)
    # The blowtorch dropped on the floor, still lit (the little blue flame is painted in game)
    b = P([(-10, -2), (4, -2), (4, -10), (-10, -10)], ng("#e2434f"))
    b += R(4, -8, 4, 5, "#3a3a52")
    b += P([(8, -7), (17, -6), (17, -4), (8, -4)], ng("#8f8fb8"))
    b += E(-3, 0, 9, 1.6, "#000000", stroke=False, rim=0)
    put("hub_torch", -12, -13, 32, 16, b)

    # --- SuperK: azotea / rooftop ---
    MET, MET_D, MET_L = ng("#9aa0c0"), ng("#5a5f82"), ng("#c8cce0")
    # Depósito de agua sobre patas / Water tank on legs
    b = R(-16, -10, 3, 10, MET_D) + R(13, -10, 3, 10, MET_D) + R(-2, -10, 3, 10, MET_D)
    b += R(-18, -36, 36, 26, ng("#7a6a9a")) + E(0, -36, 18, 5, ng("#9a8ab8"))
    b += F(-18, -26, 36, 2, ng("#5a4a7a")) + F(-18, -18, 36, 2, ng("#5a4a7a"))
    put("hub_tank", -20, -44, 40, 46, b)
    # Antena con luz roja / Antenna with a red light
    b = R(-1, -50, 2, 50, MET) + R(-6, -2, 12, 3, MET_D)
    b += "<path d='M-8,-30 L8,-30 M-6,-40 L6,-40 M-4,-48 L4,-48' stroke='%s' stroke-width='1.4'/>" % MET_L
    put("hub_antenna", -10, -56, 20, 58, b)
    # Salida de aire / Air vent
    b = R(-10, -14, 20, 14, MET) + F(-8, -12, 16, 2, MET_D) + F(-8, -8, 16, 2, MET_D) + F(-8, -4, 16, 2, MET_D)
    put("hub_vent", -12, -16, 24, 18, b)

    # --- Lil Key: escenario / stage ---
    BK, BK1 = ng("#1e1f2e", 0.1), ng("#34364e", 0.1)
    # Altavoz grande / Big speaker
    b = R(-12, -40, 24, 40, BK) + E(0, -27, 8, 8, BK1) + E(0, -27, 3, 3, ng("#ff6a8a", 0.1)) + E(0, -9, 5, 5, BK1)
    put("hub_speaker", -14, -44, 28, 46, b)
    # Pie de micro / Mic stand
    b = R(-6, -2, 12, 2, BK1) + R(-0.8, -30, 1.6, 28, ng("#8a8fa8")) + E(0, -32, 3, 3, ng("#c8cce0"))
    put("hub_micstand", -8, -38, 16, 40, b)
    # Torre de luces / Lighting truss
    b = R(-2, -70, 4, 70, MET_D) + R(-14, -72, 28, 4, MET_D)
    for x, c in ((-10, "#ff6a8a"), (0, "#8fe0ff"), (10, "#f6d993")):
        b += R(x - 3, -68, 6, 6, BK) + E(x, -62, 2.4, 1.6, ng(c, 0.05), stroke=False, rim=0)
    put("hub_truss", -16, -76, 32, 78, b)

    # --- D. Lyps: plató de cine / film set ---
    RED, RED_D = ng("#b8283a"), ng("#8a1828")
    # Telón rojo con pliegues / Red curtain with folds
    b = R(-30, -80, 60, 80, RED)
    for x in range(-26, 28, 8):
        b += F(x, -78, 2, 76, RED_D)
    b += R(-32, -84, 64, 6, ng("#c9961e"))
    put("hub_curtain", -34, -88, 68, 90, b)
    # Silla de director con el respaldo de lona / Director's chair with a canvas back
    WOOD = ng("#8a5a36")
    b = R(-9, -14, 2, 14, WOOD) + R(7, -14, 2, 14, WOOD) + R(-10, -16, 20, 3, ng("#2a2830"))
    b += R(-9, -30, 2, 15, WOOD) + R(7, -30, 2, 15, WOOD) + R(-9, -28, 18, 7, ng("#2a2830"))
    b += F(-6, -26, 12, 2, ng("#f4f1ea"))
    put("hub_dirchair", -12, -34, 24, 36, b)
    # Cámara de cine antigua en su trípode / Old film camera on its tripod
    MET = ng("#3a3948")
    b = "<path d='M0,-22 L-9,0 M0,-22 L9,0 M0,-22 L0,0' stroke='%s' stroke-width='2'/>" % ng("#2a2830")
    b += R(-9, -34, 18, 12, MET) + R(9, -31, 6, 6, ng("#5a5866"))
    b += E(-5, -39, 5, 5, MET) + E(5, -39, 5, 5, MET) + E(-5, -39, 2, 2, ng("#7a7888")) + E(5, -39, 2, 2, ng("#7a7888"))
    put("hub_filmcam", -16, -46, 34, 48, b)
    # Foco de plató / Studio spotlight
    b = "<path d='M0,-30 L-7,0 M0,-30 L7,0' stroke='%s' stroke-width='2'/>" % ng("#2a2830")
    b += R(-7, -40, 14, 11, ng("#24232e")) + E(0, -35, 4, 4, ng("#fff0c0", 0.05), stroke=False, rim=0)
    put("hub_spotlight", -10, -44, 20, 46, b)
    # Claqueta / Clapperboard
    b = R(-8, -10, 16, 10, ng("#16151c")) + F(-6, -7, 12, 1, ng("#f4f1ea")) + F(-6, -4, 8, 1, ng("#f4f1ea"))
    b += R(-8, -14, 16, 4, ng("#f4f1ea"))
    for x in (-6, -1, 4):
        b += F(x, -14, 2, 4, ng("#16151c"))
    put("hub_clapper", -10, -16, 20, 18, b)

    # --- Charo: sillón de tejer / knitting armchair ---
    TEAL, TEAL_D = ng("#4fa89a"), ng("#3f8a7e")
    b = hs("M-20,-12 L-20,-44 Q-20,-50 -12,-50 L12,-50 Q20,-50 20,-44 L20,-12 Z", TEAL)
    b += R(-17, -18, 34, 8, TEAL)
    b += R(-18, -10, 3, 10, ng("#6a4430")) + R(15, -10, 3, 10, ng("#6a4430"))
    put("hub_chair_back", -24, -54, 48, 56, b)
    b = hs("M-25,-6 L-25,-26 Q-25,-30 -20,-30 Q-15,-30 -15,-26 L-15,-6 Z", TEAL_D)
    b += hs("M15,-6 L15,-26 Q15,-30 20,-30 Q25,-30 25,-26 L25,-6 Z", TEAL_D)
    b += R(-25, -6, 50, 4, TEAL_D)
    b += F(-24, -2, 3, 2, ng("#6a4430")) + F(21, -2, 3, 2, ng("#6a4430"))
    put("hub_chair_front", -28, -34, 56, 36, b)
    b = E(0, -2, 7, 2.5, ng("#6a4430"))
    b += R(-1, -40, 2, 38, ng("#6a4430"))
    b += P([(-10, -38), (-6, -52), (6, -52), (10, -38)], ng("#f2c2a0", 0.2))
    for x in range(-9, 10, 3):
        b += F(x, -38, 1, 2, ng("#c8506a"))
    put("hub_floorlamp", -12, -56, 24, 58, b)
    b = R(-9, -14, 18, 14, ng("#c9a27a"))
    for y in (-11, -7, -3):
        b += F(-9, y, 18, 1, ng("#a8804a"))
    b += E(-3, -16, 4, 4, ng("#e85d75")) + E(4, -16, 4, 4, ng("#7fbfe0")) + E(0, -19, 3.5, 3.5, ng("#f6d993"))
    b += "<path d='M-1,-21 L-1,-28' stroke='#dfe6ff' stroke-width='1'/><path d='M2,-21 L4,-28' stroke='#dfe6ff' stroke-width='1'/>"
    put("hub_basket", -12, -30, 24, 32, b)

    # --- Magnus: despacho / office ---
    WOOD, WOOD_D, WOOD_L = ng("#6a3424"), ng("#4a2418"), ng("#8a4a32")
    GOLD2 = ng("#c9961e", 0.15)
    GREEN, GREEN_D = ng("#1f5a48"), ng("#174236")
    CREAM = ng("#f4f1e6", 0.15)
    # Pared del despacho: paneles de caoba, dos librerías y un ventanal con la ciudad de noche
    # Office wall: mahogany panels, two bookcases and a picture window over the city at night
    b = R(-92, -92, 184, 92, WOOD)
    for x in (-34, 28):
        b += R(x, -84, 6, 80, WOOD_D)
    b += R(-95, -98, 190, 7, WOOD_L) + F(-95, -91, 190, 1, GOLD2)
    b += R(-95, -7, 190, 7, WOOD_D) + F(-95, -8, 190, 1, GOLD2)
    # Ventanal / Picture window
    b += R(-27, -80, 54, 64, GOLD2)
    b += F(-25, -78, 50, 60, "#1c2a5e") + F(-25, -58, 50, 16, "#2c3a78") + F(-25, -44, 50, 26, "#4a4a92")
    b += E(14, -68, 5, 5, "#f6e6b8", stroke=False, rim=0, sh=0) + E(11.5, -69.5, 4, 4, "#1c2a5e", stroke=False, rim=0, sh=0)
    for (x, h, w) in ((-25, 26, 8), (-17, 38, 7), (-10, 22, 9), (-1, 44, 8), (7, 30, 7), (14, 36, 6), (20, 24, 5)):
        b += F(x, -18 - h, w, h, "#141c44")
        for wy in range(int(-18 - h + 3), -20, 4):
            for wx in range(int(x + 1), int(x + w - 1), 3):
                if (wx * 7 + wy * 5) % 4 != 0:
                    b += F(wx, wy, 1.4, 1.6, "#f2c94c" if (wx + wy) % 3 else "#8fd8ff")
    b += F(-1, -78, 2, 60, GOLD2) + F(-25, -56, 50, 2, GOLD2)
    # Librerías con libros, un trofeo y una carpeta / Bookcases with books, a trophy and folders
    BOOKS = ["#a8384a", "#2f6e8a", "#c9961e", "#3f7a52", "#6a4a9a", "#d8d0bc", "#8a4a32"]
    for side, x0 in enumerate((-88, 38)):
        b += R(x0, -84, 50, 76, WOOD_D) + F(x0 + 2, -82, 46, 72, "#1c1018")
        for row in range(3):
            base = -60 + row * 24
            b += F(x0 + 2, base, 46, 3, WOOD_L)
            x = x0 + 4
            n = row * 5 + side * 3
            while x < x0 + 43:
                if (row, side) in ((0, 1), (1, 0)) and x0 + 18 <= x < x0 + 32:
                    x += 1
                    continue
                w = 3 + (n * 5) % 3
                h = 13 + (n * 7) % 6
                b += R(x, base - h, w, h, ng(BOOKS[n % 7], 0.15), rim=0.2) + F(x + 1, base - h + 3, w - 2, 1, GOLD2)
                x += w + 1
                n += 1
        # Trofeo / Trophy
        if side == 1:
            b += E(x0 + 26, -73, 5, 5, GOLD2) + R(x0 + 25, -69, 2, 5, GOLD2) + R(x0 + 21, -64, 10, 4, WOOD_L)
        else:
            b += R(x0 + 19, -50, 14, 14, GOLD2) + F(x0 + 21, -48, 10, 10, CREAM) + E(x0 + 26, -44, 3, 3, ng("#e8b89a"), stroke=False, rim=0) + F(x0 + 23, -41, 6, 3, ng("#2b3a78"))
    put("hub_mg_wall", -98, -102, 196, 104, b)
    # Caja fuerte abierta, llena de lingotes / Open safe, full of gold bars
    IRON, IRON_D, IRON_L = ng("#5a6088"), ng("#3a3f62"), ng("#8a90b4")
    b = R(-16, -38, 30, 36, IRON) + F(-13, -35, 24, 30, "#15122a")
    b += F(-13, -20, 24, 2, IRON_L)
    for (x, y) in ((-12, -9), (-4, -9), (4, -9), (-8, -13), (0, -13), (-4, -17)):
        b += R(x, y, 7, 4, GOLD2, rim=0.6)
    for (x, y) in ((-11, -23), (-5, -23), (2, -23)):
        b += R(x, y, 5, 3, ng("#5fae7a", 0.1), rim=0.3)
    b += R(-14, -2, 5, 2, IRON_D) + R(8, -2, 5, 2, IRON_D)
    b += P([(14, -38), (27, -33), (27, 2), (14, -2)], IRON_L)      # la puerta / the door
    b += E(20.5, -17, 4, 5, IRON_D) + E(20.5, -17, 1.5, 2, GOLD2, stroke=False, rim=0)
    b += F(16, -30, 2, 3, IRON_D) + F(16, -7, 2, 3, IRON_D)
    put("hub_safe", -19, -41, 49, 46, b)
    # Teletipo de bolsa bajo su campana de cristal; la cinta la pinta el juego
    # Stock ticker under its glass dome; the game paints the tape
    b = R(-9, -18, 18, 18, WOOD) + R(-11, -21, 22, 4, WOOD_L) + R(-11, -2, 22, 2, WOOD_D) + F(-6, -14, 12, 8, WOOD_D)
    b += R(-7, -25, 14, 4, GOLD2)
    b += hs("M-8,-25 L-8,-36 Q-8,-43 0,-43 Q8,-43 8,-36 L8,-25 Z", ng("#8fb8d8", 0.35), rim=0.8)
    b += R(-4, -33, 8, 8, GOLD2) + E(0, -35, 3, 3, ng("#a86a1e")) + F(-5, -40, 2, 9, "#dff0ff") + E(0, -44, 1.5, 1.5, GOLD2)
    put("hub_mg_ticker", -14, -48, 28, 50, b)
    # Bola del mundo en su pie de latón / Globe on its brass stand
    b = E(0, -2, 9, 3, WOOD_D) + R(-1.5, -12, 3, 10, GOLD2)
    b += "<path d='M-9,-32 A13,13 0 1 0 9,-32' fill='none' stroke='%s' stroke-width='2'/>" % GOLD2
    b += E(0, -23, 10, 10, ng("#3f7ab8", 0.2))
    b += P([(-7, -28), (-2, -31), (1, -28), (-1, -24), (-4, -22), (-7, -24)], ng("#6fb87a", 0.2), rim=0, sh=0.2)
    b += P([(2, -24), (7, -26), (8, -21), (5, -16), (2, -18)], ng("#6fb87a", 0.2), rim=0, sh=0.2)
    put("hub_mg_globe", -15, -37, 30, 40, b)
    # Butacón de cuero para las visitas, de espaldas / Leather visitor's armchair, seen from behind
    b = R(-13, -4, 3, 4, WOOD_D) + R(10, -4, 3, 4, WOOD_D)
    b += hs("M-16,-4 L-16,-17 Q-16,-21 -12,-21 L12,-21 Q16,-21 16,-17 L16,-4 Z", GREEN_D)
    b += hs("M-12,-5 L-12,-26 Q-12,-31 -6,-31 L6,-31 Q12,-31 12,-26 L12,-5 Z", GREEN)
    for y in (-25, -18, -11):
        for x in ((-6, 0, 6) if y != -18 else (-3, 3)):
            b += F(x - 0.5, y, 1.4, 1.4, GOLD2)
    put("hub_mg_chair", -19, -34, 38, 36, b)
    # La hucha: un cerdo de oro en su pedestal de mármol / The piggy bank: a golden pig on its marble pedestal
    MRB, MRB_D = ng("#dcd6ea", 0.2), ng("#a49cc4", 0.2)
    b = R(-12, -4, 24, 4, MRB_D) + R(-9, -16, 18, 12, MRB) + R(-12, -19, 24, 4, MRB) + R(-5, -13, 10, 5, GOLD2)
    G1 = ng("#eab83a", 0.08)
    b += R(-8, -23, 3, 5, G1) + R(4, -23, 3, 5, G1)
    b += E(-1, -29, 11, 8, G1, rim=0.8) + E(9, -30, 5, 5, G1) + R(12, -31, 3, 4, ng("#f6d272", 0.08), rim=0)
    b += P([(4, -35), (8, -39), (9, -34)], G1) + F(9, -32, 1.5, 1.5, "#2a1810") + F(-4, -37, 6, 1.4, "#5a3a10")
    b += F(-13, -31, 2, 2, G1)
    put("hub_mg_pig", -16, -42, 34, 44, b)
    # Lámpara art déco / Art deco lamp
    b = R(-6, -2, 12, 2, GOLD2) + R(-1, -44, 2, 42, GOLD2) + R(-3, -24, 6, 2, GOLD2)
    b += P([(-9, -44), (-6, -56), (6, -56), (9, -44)], ng("#ffe6a8", 0.05)) + F(-9, -45, 18, 1.4, GOLD2) + F(-3, -55, 1, 10, GOLD2) + F(2, -55, 1, 10, GOLD2)
    put("hub_mg_lamp", -12, -59, 24, 61, b)
    # Palmera de interior en maceta de latón / Indoor palm in a brass pot
    b = R(-7, -10, 14, 10, GOLD2) + F(-7, -8, 14, 1.4, ng("#8a5a10")) + R(-1, -22, 2, 12, ng("#6a4a2a"))
    for (x1, y1, x2, y2, c) in ((-7, -36, -16, -24, 0), (7, -36, 16, -24, 1), (-4, -42, -10, -38, 1), (5, -42, 11, -37, 0), (0, -38, 1, -44, 0)):
        b += "<path d='M0,-22 Q%g,%g %g,%g' fill='none' stroke='%s' stroke-width='3.4'/>" % (x1, y1, x2, y2, ng(("#3f8a4a", "#2f6e3e")[c]))
        b += "<path d='M0,-22 Q%g,%g %g,%g' fill='none' stroke='%s' stroke-width='1'/>" % (x1, y1, x2, y2, ng("#7fc46a"))
    put("hub_plant", -19, -46, 38, 48, b)
    # Pizarra de Stolk: blanca, con marco, bandeja de rotuladores y ruedas. Los números los pinta el juego
    # Stolk's board: white, framed, with a marker tray and wheels. The game paints the figures
    b = R(-20, -52, 2, 50, ng("#6a6484")) + R(18, -52, 2, 50, ng("#6a6484"))
    b += R(-24, -3, 10, 2, ng("#6a6484")) + R(14, -3, 10, 2, ng("#6a6484"))
    b += F(-24, -1, 2, 2, "#1a1430") + F(-16, -1, 2, 2, "#1a1430") + F(14, -1, 2, 2, "#1a1430") + F(22, -1, 2, 2, "#1a1430")
    b += R(-24, -54, 48, 38, ng("#8a86a8")) + R(-22, -52, 44, 34, ng("#fbfaff", 0.06), rim=0, sh=0.12)
    b += R(-18, -17, 36, 3, ng("#6a6484")) + F(-14, -18, 7, 2, "#e85d75") + F(-5, -18, 7, 2, "#3f7ae0") + F(7, -19, 7, 3, "#2b2945")
    put("hub_repboard", -26, -56, 52, 58, b)

    # --- Armario / Wardrobe ---
    WD, WD_D, WD_L = ng("#7a5236", 0.2), ng("#5a3a2a", 0.2), ng("#9a6a46", 0.2)
    b = R(-46, -86, 92, 86, WD)
    b += R(-44, -82, 88, 76, "#1e1630")
    b += F(-42, -74, 84, 2, ng("#c9a27a"))
    # Perchas y alguna prenda / Hangers and a few clothes
    for k, c in enumerate(("#ff8fb0", "#8fe0ff", "#f6d993", "#b46e8f", "#62a9a1")):
        x = -34 + k * 16
        b += "<path d='M%g,-72 L%g,-68 M%g,-68 L%g,-68' stroke='#c9cce0' stroke-width='1'/>" % (x, x, x - 5, x + 5)
        if k % 2 == 0:
            b += P([(x - 6, -68), (x + 6, -68), (x + 5, -44), (x - 5, -44)], ng(c), rim=0.3)
    b += R(-44, -24, 88, 16, WD_D)
    b += F(-4, -18, 8, 2, ng("#c9a27a"))
    b += R(-48, -90, 96, 6, WD_L)
    # Puertas abiertas / Open doors
    b += P([(-46, -86), (-62, -80), (-62, -4), (-46, 0)], WD_L)
    b += P([(46, -86), (62, -80), (62, -4), (46, 0)], WD_L)
    b += F(-58, -46, 2, 6, ng("#c9a27a")) + F(56, -46, 2, 6, ng("#c9a27a"))
    put("hub_wardrobe", -64, -92, 128, 94, b)
    b = E(0, -1.5, 8, 2.5, ng("#8a8fb0"))
    b += R(-1, -50, 2, 48, ng("#8a8fb0"))
    b += R(-9, -52, 18, 2, ng("#8a8fb0"))
    put("hub_stand", -10, -54, 20, 56, b)
    b = R(-10, -42, 20, 40, WD)
    b += F(-8, -40, 16, 36, ng("#8fb8e0", 0.35))
    b += "<path d='M-6,-34 L-2,-38 M-6,-28 L2,-36' stroke='#e8f4ff' stroke-width='1'/>"
    b += R(-6, -2, 3, 2, WD) + R(3, -2, 3, 2, WD)
    put("hub_mirror", -12, -44, 24, 46, b)

    # --- Museo / Museum ---
    MB, MB_L, MB_D = ng("#d4cde6", 0.3), ng("#ece8f6", 0.3), ng("#a8a0c8", 0.3)
    b = R(-9, -6, 18, 6, MB_D)
    b += R(-6, -62, 12, 56, MB)
    for x in (-3, 0, 3):
        b += F(x, -60, 1, 52, MB_D)
    b += R(-9, -68, 18, 6, MB_L)
    put("hub_column", -11, -70, 22, 72, b)
    b = R(-12, -16, 24, 16, MB)
    b += R(-14, -19, 28, 4, MB_L)
    b += R(-14, -2, 28, 2, MB_D)
    b += R(-5, -11, 10, 5, GOLD2)
    put("hub_pedestal", -16, -22, 32, 24, b)
    b = E(0, -1, 3, 1.5, GOLD2) + R(-1, -13, 2, 12, GOLD2) + E(0, -14, 2, 2, GOLD2)
    put("hub_post", -4, -17, 8, 19, b)


def dummy(ms):
    """Muñeco de pruebas: saco de arpillera relleno, clavado en un poste con travesaño, cabeza
    con ojos de botón cosidos y una diana en el pecho. En coordenadas del mundo de la partida
    (pies en 0, 0); en el plano astral se dibuja a la mitad.
    Practice dummy: a stuffed burlap sack on a post with a crossbar, a head with sewn button eyes
    and a target on its chest. In run-world coordinates (feet at 0, 0); in the astral plane it's
    drawn at half size."""
    mix, dark, rect_d, ellipse_d = ms.mix, ms.dark, ms.rect_d, ms.ellipse_d

    def ng(c, k=0.2):
        return mix(c, NIGHT, k)

    def hs(d, base, sh=0.42, rim=0.45):
        i = ms.uid()
        return ("<defs><clipPath id='c%s'><path d='%s'/></clipPath></defs><path d='%s' fill='%s'/>"
                "<g clip-path='url(#c%s)'><path d='%s%s' transform='translate(-5,-4)' fill-rule='evenodd' fill='%s'/>"
                "<path d='%s%s' transform='translate(2.5,2.5)' fill-rule='evenodd' fill='%s'/></g>"
                "<path d='%s' fill='none' stroke='%s' stroke-width='2.2' stroke-linejoin='round'/>") % (
            i, d, d, base, i, ms.BIG, d, mix(base, dark(base, 0.6), sh), ms.BIG, d, mix(base, "#e8e4ff", rim * 0.5), d, dark(base, 0.5))

    WOOD, WOOD_D = ng("#8a5a3e"), ng("#5a3a2a")
    SACK, SACK_D = ng("#c8a46a"), ng("#9a7a4a")
    ROPE = ng("#e0c890")
    b = hs(rect_d(-34, -10, 68, 10), WOOD_D)
    b += hs(rect_d(-7, -156, 14, 150), WOOD)
    b += hs(rect_d(-62, -118, 124, 12), WOOD)
    # Brazos de trapo atados al travesaño / Rag arms tied to the crossbar
    for s in (-1, 1):
        b += hs("M%g,-122 L%g,-122 L%g,-100 L%g,-100 Z" % (s * 26, s * 62, s * 62, s * 26), SACK)
        b += "<path d='M%g,-124 L%g,-98' stroke='%s' stroke-width='4'/>" % (s * 54, s * 54, ROPE)
    # Cuerpo / Body
    b += hs("M-30,-112 Q-34,-60 -24,-44 L24,-44 Q34,-60 30,-112 Q0,-120 -30,-112 Z", SACK)
    for y in (-100, -86, -72, -58):
        b += "<path d='M-26,%g L-20,%g M18,%g L24,%g' stroke='%s' stroke-width='2'/>" % (y, y - 3, y - 3, y, SACK_D)
    b += "<path d='M-28,-62 Q0,-56 28,-62' fill='none' stroke='%s' stroke-width='5'/>" % ROPE
    # Diana en el pecho / Target on the chest
    b += "<path d='%s' fill='%s'/>" % (ellipse_d(0, -86, 14, 14), ng("#e8e4d8"))
    b += "<path d='%s' fill='%s'/>" % (ellipse_d(0, -86, 10, 10), ng("#c8464f"))
    b += "<path d='%s' fill='%s'/>" % (ellipse_d(0, -86, 5, 5), ng("#e8e4d8"))
    # Cabeza de saco con ojos de botón y boca cosida / Sack head with button eyes and a stitched mouth
    b += hs(ellipse_d(0, -140, 24, 22), SACK)
    b += "<path d='M-14,-160 Q0,-170 14,-160' fill='none' stroke='%s' stroke-width='5'/>" % ROPE
    for x in (-9, 9):
        b += "<path d='%s' fill='#2b2945'/>" % ellipse_d(x, -142, 4.5, 4.5)
        b += "<path d='M%g,-144 L%g,-140' stroke='%s' stroke-width='1.6'/>" % (x - 2, x + 2, SACK)
    b += "<path d='M-10,-130 L10,-130 M-7,-133 L-7,-127 M0,-133 L0,-127 M7,-133 L7,-127' stroke='#2b2945' stroke-width='2'/>"
    ms.add("dummy", -66, -172, 132, 176, b, px=0.5, flat=True, outline="#140e26")
