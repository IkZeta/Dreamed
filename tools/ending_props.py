"""Arte del final solitario: Kroker a lo largo de su vida (cuerpos y caras tristes) y los decorados
del travelling, cada uno en una pieza de 360 px de alto (la escena se ve a 640 x 360).
Art for the lonely ending: Kroker throughout his life (bodies and sad faces) and the sets of the
tracking shot, each in one 360 px tall piece (the scene is shown at 640 x 360).

Lo llama tools/make_sprites.py / Called by tools/make_sprites.py
"""

OUTFITS = {
    # base, patrón, ribete, zapatos / base, pattern, piping, shoes
    "life_kid": ("#4a5f8f", "#4a5f8f", "#c8ccd8", "#4a3a34"),
    "life_teen": ("#5a5a66", "#4a4a56", "#8a8a98", "#d8d4cc"),
    "life_suit": ("#3a3f52", "#3a3f52", "#d8d4cc", "#1e1a20"),
    "life_home": ("#6a5a4e", "#5a4a40", "#8a7a68", "#4a3a34"),
    "life_old": ("#4e4a46", "#4e4a46", "#7a746a", "#2a2422"),
}
FLOOR = 288      # donde acaba la pared / where the wall ends
FEET = 308       # línea de los pies / the feet line


def build(ms):
    mix, light, dark, rect_d, ellipse_d = ms.mix, ms.light, ms.dark, ms.rect_d, ms.ellipse_d
    INK = "#17141f"

    # --- Cuerpos / Bodies ---
    before = set(ms.SPRITES)
    for name, (b, p, pi, s) in OUTFITS.items():
        ms.PAJAMAS[name] = {"base": b, "pattern": p, "piping": pi, "slippers": s, "print": "plaid" if name in ("life_home", "life_teen") else "dots"}
        for side in (0, 1):
            ms.kroker_arm(name, side)
        ms.kroker_torso(name)
        # Los bajos del pantalón, del color de la tela / Trouser hems in the fabric's colour
        ms.PAJAMAS[name]["piping"] = dark(b, 0.15)
        for side in (0, 1):
            ms.kroker_leg(name, side)
        del ms.PAJAMAS[name]
    for n in [k for k in ms.SPRITES if k not in before]:
        sp = ms.SPRITES.pop(n)
        ms.add(n[len("kroker_"):], sp["x"], sp["y"], sp["w"], sp["h"], sp["body"], xf=sp["xf"], px=0.5, colors=sp["colors"], flat=True, outline=sp["outline"])

    # --- Caras: mirando al suelo, cejas caídas y boca hacia abajo / Faces: looking down, sloping brows and a downturned mouth ---
    def sad_face(brow, closed, wrinkles, stubble):
        def paint(img, to_px):
            pix = img.load()

            def put(x, y, c):
                for ox in range(2):
                    for oy in range(2):
                        if 0 <= x + ox < img.size[0] and 0 <= y + oy < img.size[1]:
                            pix[x + ox, y + oy] = c

            def dot(x, y, c):
                if 0 <= x < img.size[0] and 0 <= y < img.size[1] and pix[x, y][3]:
                    pix[x, y] = c
            eye, frame, shade = (42, 34, 56, 255), (43, 41, 69, 255), (196, 160, 158, 255)
            for cx in (90, 110):
                ex, ey = to_px(cx, 68)
                ex, ey = int(round(ex - 1)), int(round(ey - 1))
                for gx in range(-2, 3):
                    for gy in range(-2, 2):
                        if (gx in (-2, 2)) != (gy in (-2, 1)):
                            put(ex + gx * 2, ey + gy * 2, frame)
                if closed:
                    for d in (-1, 0, 1):
                        dot(ex + d * 2, ey + 1, eye), dot(ex + d * 2 + 1, ey + 1, eye)
                else:
                    # Párpado a media asta y la pupila abajo / Lid half down and the pupil low
                    for d in range(-2, 4):
                        dot(ex + d, ey - 1, shade)
                    put(ex, ey, eye)
                # Ceja: más alta por dentro / Brow: higher on the inside
                s = 1 if cx < 100 else -1
                for d in range(-4, 5):
                    by = ey - 7 - (d * s + 4) // 3
                    dot(ex + 1 + d, by, brow), dot(ex + 1 + d, by + 1, brow)
                if wrinkles:
                    for d in range(0, 4):
                        dot(ex + 1 - s * 1 + d - 2, ey + 6, shade)
            mx, my = to_px(100, 83)
            mx, my = int(round(mx)), int(round(my))
            for d in range(-4, 5):
                dot(mx + d, my + (1 if abs(d) > 2 else 0), (132, 78, 92, 255))
            if wrinkles:
                for d in range(3):
                    dot(mx - 8 - d // 2, my - 3 + d, shade), dot(mx + 8 + d // 2, my - 3 + d, shade)
                for d in range(-7, 8):
                    dot(mx + d, ey - 13, shade)
            if stubble:
                for d in range(-9, 10):
                    for r in range(3, 7):
                        if (d + r) % 2 == 0 and abs(d) < 11 - r:
                            dot(mx + d, my + r, (168, 138, 138, 255))
        return paint

    def rgba(h):
        return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

    SK, SK1 = "#e8c8b4", "#cba4a0"
    HEADS = {
        # pelo, brillo, sombra, forma, arrugas, barba, mejillas / hair, highlight, shade, shape, wrinkles, stubble, cheeks
        "kid": ("#16141f", "#3b4475", "#0c0b14", "kid", False, False, True),
        "teen": ("#1a1824", "#3b4475", "#100e18", "long", False, False, False),
        "adult": ("#1e1c28", "#3a3f5e", "#12101a", "neat", False, False, False),
        "mid": ("#4a4852", "#6e6c78", "#34323c", "neat", True, True, False),
        "old": ("#c8c8d0", "#ececf2", "#9a9aa8", "bald", True, False, False),
    }
    for name, (h, hi, sh, shape, wr, st, blush) in HEADS.items():
        body = ""
        for cx, col in ((76, SK), (124, SK1)):
            body += ms.flat(ellipse_d(cx, 68, 6, 8), col)
        face = "M76,62 C76,44 88,37 100,37 C112,37 124,44 124,62 C124,80 113,91 100,91 C87,91 76,80 76,62 Z"
        body += ms.flat(face, SK) + ms.clipped(face, ms.flat("M112,40 C122,48 126,60 124,72 C121,84 112,91 100,92 L100,96 L130,96 L130,40 Z", SK1))
        if blush:
            body += ms.flat(ellipse_d(86, 79, 4, 2.6), "#e0a4a8") + ms.flat(ellipse_d(114, 79, 4, 2.6), "#cf949c")
        if shape == "kid":
            hair = ("M75,70 C70,55 73,42 83,35 C91,29 108,27 117,32 C126,37 130,51 126,70 C124,62 121,57 117,55 "
                    "C114,60 110,60 107,53 C103,59 97,60 94,52 C90,58 85,58 81,54 C78,58 76,63 75,70 Z")
            body += ms.flat("M99,34 C98,27 103,24 110,26 C106,28 105,31 107,34 Z", h)
        elif shape == "long":
            hair = ("M74,80 C68,58 71,40 83,33 C92,28 109,27 118,31 C129,37 132,56 127,80 C124,72 123,64 120,58 "
                    "C114,64 104,63 98,56 C93,62 84,62 80,57 C77,64 76,72 74,80 Z")
        elif shape == "neat":
            hair = "M75,64 C71,48 77,36 88,33 C98,29 112,30 119,35 C127,41 128,52 125,64 C124,56 121,50 116,48 C106,46 94,46 86,49 C80,51 77,57 75,64 Z"
        else:
            hair = "M74,72 C69,62 71,50 77,47 C76,56 77,62 77,72 Z M126,72 C131,62 129,50 123,47 C124,56 123,62 123,72 Z"
        body += ms.flat(hair, h)
        if shape != "bald":
            body += ms.clipped(hair, ms.flat("M116,26 C128,36 134,52 130,84 L142,84 L142,20 Z", sh))
            body += "<path d='M82,46 C86,40 92,37 100,35' fill='none' stroke='%s' stroke-width='3.4'/>" % hi
        for suffix, closed in (("", False), ("_blink", True)):
            ms.add("life_head_" + name + suffix, 64, 18, 72, 78, body, ms.XF_HEAD, 0.5, 14, post=sad_face(rgba(h), closed, wr, st), flat=True)

    # --- Decorados / Sets ---
    def hs(d, base, sh=0.4, rim=0.35, rim_c="#e8e4ff"):
        i = ms.uid()
        out = ["<defs><clipPath id='c%s'><path d='%s'/></clipPath></defs><path d='%s' fill='%s'/>" % (i, d, d, base), "<g clip-path='url(#c%s)'>" % i,
               "<path d='%s%s' transform='translate(-2.2,-1.8)' fill-rule='evenodd' fill='%s'/>" % (ms.BIG, d, mix(base, dark(base, 0.6), sh))]
        if rim > 0:
            out.append("<path d='%s%s' transform='translate(1.1,1.1)' fill-rule='evenodd' fill='%s'/>" % (ms.BIG, d, mix(base, rim_c, rim * 0.5)))
        out.append("</g><path d='%s' fill='none' stroke='%s' stroke-width='1.2' stroke-linejoin='round'/>" % (d, INK))
        return "".join(out)

    def R(x, y, w, h, c, **k):
        return hs(rect_d(x, y, w, h), c, **k)

    def F(x, y, w, h, c):
        return "<rect x='%g' y='%g' width='%g' height='%g' fill='%s'/>" % (x, y, w, h, c)

    def E(cx, cy, rx, ry, c, **k):
        return hs(ellipse_d(cx, cy, rx, ry), c, **k)

    def P(pts, c, **k):
        return hs("M" + " L".join("%g,%g" % p for p in pts) + " Z", c, **k)

    def L(pts, c, w=1.5):
        return "<path d='M%s' fill='none' stroke='%s' stroke-width='%g'/>" % (" L".join("%g,%g" % p for p in pts), c, w)

    def put(name, x, y, w, h, body, tile=False):
        ms.add("life_" + name, x, y, w, h, body, px=1.0, flat=True, outline=None if tile else INK)
        if tile:
            ms.SPRITES["life_" + name]["tile"] = True

    def room(w, wall, floor, stripe=0, skirting=None):
        b = F(0, 0, w, FLOOR, wall) + F(0, FLOOR, w, 360 - FLOOR, floor)
        if stripe:
            for x in range(0, w, stripe):
                b += F(x, 0, stripe // 2, FLOOR, mix(wall, "#000000", 0.07))
        b += F(0, FLOOR - 8, w, 8, skirting or light(wall, 0.18)) + F(0, FLOOR - 1, w, 2, INK)
        for i, y in enumerate((300, 314, 332)):
            b += F(0, y, w, 1, dark(floor, 0.2))
            for x in range(20 + i * 37, w, 110):
                b += F(x, y, 1, 14, dark(floor, 0.2))
        b += F(0, 0, w, 40, mix(wall, "#000000", 0.16))
        return b

    def window(x, y, w, h, sky, frame="#8a8698", bits=""):
        b = R(x - 5, y - 5, w + 10, h + 10, frame) + F(x, y, w, h, sky) + F(x, y + h * 0.6, w, h * 0.4, light(sky, 0.12)) + bits
        b += F(x + w / 2 - 1.5, y, 3, h, frame) + F(x, y + h / 2 - 1.5, w, 3, frame) + R(x - 8, y + h + 4, w + 16, 5, frame)
        return b

    # Dormitorio en tres épocas: niño, adolescente y mayor / Bedroom in three eras: child, teenager and elderly
    ERA = {
        "a": dict(wall="#39406a", floor="#4a4260", quilt="#4a5aa0", sky="#6a7a9c", wood="#6a5a78"),
        "b": dict(wall="#3a3a4e", floor="#443e4c", quilt="#5a4a5e", sky="#5c6478", wood="#5a5062"),
        "c": dict(wall="#4a4844", floor="#4a4440", quilt="#6a6a66", sky="#7a7e84", wood="#5e5048"),
    }
    for era, c in ERA.items():
        w = 440
        b = room(w, c["wall"], c["floor"], 26 if era != "b" else 0)
        b += window(196, 92, 72, 84, c["sky"])
        b += P([(182, 80), (206, 80), (198, 196), (182, 196)], dark(c["quilt"], 0.1)) + P([(282, 80), (258, 80), (266, 196), (282, 196)], dark(c["quilt"], 0.1)) + R(176, 76, 112, 5, c["wood"])
        # Cabecero y colchón / Headboard and mattress
        b += R(26, 212, 10, 90, c["wood"]) + E(31, 210, 7, 7, c["wood"]) + R(34, 256, 126, 22, "#b8b4c4") + R(36, 276, 124, 16, c["wood"])
        b += R(40, 240, 40, 18, "#d8d4e0")
        if era == "a":
            b += R(300, 236, 92, 8, c["wood"]) + R(306, 244, 6, 58, c["wood"]) + R(380, 244, 6, 58, c["wood"]) + R(318, 222, 24, 14, "#8a5a6a") + R(346, 228, 30, 8, "#5a7a8a")
            b += R(310, 112, 60, 44, "#2a3058") + E(330, 134, 9, 9, "#c8a860") + E(354, 128, 5, 5, "#8a5a6a")
            for (x, y) in ((60, 110), (96, 84), (128, 128), (152, 96)):
                b += F(x, y, 3, 3, "#a89c78") + F(x - 2, y + 1, 7, 1, "#a89c78") + F(x + 1, y - 2, 1, 7, "#a89c78")
        elif era == "b":
            b += R(60, 96, 46, 62, "#24222e") + E(83, 122, 13, 13, "#6a4a5a") + F(68, 146, 30, 4, "#8a8a98") + R(118, 112, 36, 46, "#4a4a5e") + F(124, 118, 24, 26, "#6a6a80")
            b += R(300, 236, 92, 8, c["wood"]) + R(306, 244, 6, 58, c["wood"]) + R(380, 244, 6, 58, c["wood"]) + R(322, 200, 42, 30, "#24222e") + F(326, 204, 34, 22, "#5a7a8a") + R(338, 230, 10, 6, "#24222e")
        else:
            b += R(300, 220, 60, 82, c["wood"]) + F(328, 224, 2, 74, INK) + F(322, 256, 3, 6, "#a89c78") + F(334, 256, 3, 6, "#a89c78")
            b += R(310, 200, 20, 20, "#8a8478") + F(313, 203, 14, 14, "#3a3a3a") + E(346, 212, 5, 8, "#8a5a3a")
            b += R(84, 120, 34, 26, "#7a6a50") + F(88, 124, 26, 18, "#5a5a56")
        put("bed_" + era, 0, 0, w, 360, b, True)
        # Edredón, por delante / Quilt, in front
        b = hs("M76,250 Q82,244 100,246 L150,248 Q160,250 160,262 L160,290 L76,290 Z", c["quilt"])
        b += L([(92, 252), (90, 288)], dark(c["quilt"], 0.25)) + L([(118, 252), (120, 288)], dark(c["quilt"], 0.25)) + R(76, 246, 12, 44, "#c8c4d4")
        b += R(158, 236, 8, 66, c["wood"]) + R(36, 288, 124, 8, c["wood"])
        put("quilt_" + era, 26, 230, 146, 80, b)

    # Baño / Bathroom
    w = 330
    b = F(0, 0, w, FLOOR, "#5a7076") + F(0, FLOOR, w, 72, "#44525a")
    for y in range(0, FLOOR, 16):
        b += F(0, y, w, 1, "#4c6066")
        for x in range(8 if (y // 16) % 2 else 0, w, 16):
            b += F(x, y, 1, 16, "#4c6066")
    b += F(0, FLOOR - 1, w, 2, INK) + F(0, 0, w, 40, "#4a5c62")
    b += R(40, 116, 52, 62, "#8a98a0") + F(45, 121, 42, 52, "#9ab0b8") + L([(50, 160), (72, 128)], "#c8d8dc") + L([(58, 164), (80, 134)], "#c8d8dc")
    b += R(38, 214, 56, 14, "#c8ccd0") + R(58, 228, 16, 68, "#b0b4ba") + R(62, 200, 6, 14, "#8a90a0")
    b += R(150, 92, 118, 4, "#8a90a0") + R(248, 100, 4, 60, "#8a90a0") + R(232, 98, 20, 4, "#8a90a0") + E(230, 104, 9, 4, "#a8b0b8") + R(146, 290, 126, 12, "#b0b4ba")
    b += R(294, 150, 18, 60, "#8a6a70")
    put("bath", 0, 0, w, 360, b, True)
    b = hs("M152,96 L230,96 L226,296 Q219,300 213,296 Q206,300 199,296 Q192,300 186,296 Q178,300 172,296 Q165,300 158,296 L152,296 Z", "#9aa8b4")
    for x in (164, 178, 192, 206, 219):
        b += L([(x, 100), (x - 1, 294)], "#7c8a98")
    b += R(142, 288, 134, 14, "#c8ccd0")
    put("curtain", 140, 92, 140, 212, b)

    # Clase / Classroom
    w = 460
    b = room(w, "#5a6a5e", "#6a5a4a")
    b += F(0, 200, w, 80, "#4e5c52") + F(0, 198, w, 3, "#3e4a42")
    b += R(130, 92, 190, 84, "#7a6048") + F(136, 98, 178, 72, "#2e4a40")
    b += L([(150, 116), (190, 116), (196, 112)], "#a8b8a8") + L([(150, 130), (220, 130)], "#7a9080") + L([(150, 144), (206, 144)], "#7a9080") + E(270, 134, 18, 18, "#2e4a40") + L([(252, 134), (288, 134)], "#a8b8a8") + L([(270, 116), (270, 152)], "#a8b8a8")
    b += E(364, 112, 15, 15, "#c8c4b8") + L([(364, 112), (364, 102)], INK) + L([(364, 112), (371, 115)], INK)
    b += R(26, 104, 62, 70, "#7a6a50") + F(31, 109, 24, 18, "#8a7a8a") + F(60, 112, 20, 24, "#a89c78") + F(34, 134, 20, 26, "#6a8a8a") + F(60, 144, 22, 20, "#8a5a5a")
    put("class", 0, 0, w, 360, b, True)
    b = R(-27, -36, 54, 6, "#9a7a58") + R(-24, -30, 4, 30, "#6a6a78") + R(20, -30, 4, 30, "#6a6a78") + F(-20, -30, 40, 8, "#7a6048")
    put("desk", -30, -40, 60, 42, b)

    # Patio / Schoolyard
    w = 480
    b = F(0, 0, w, 200, "#7a8494") + F(0, 150, w, 60, "#8a929e") + F(0, FLOOR - 84, w, 90, "#6a6468") + F(0, FLOOR, w, 72, "#5a5660")
    for x in range(0, w, 14):
        b += F(x, FLOOR - 84, 1, 84, "#5e585c")
    for y in range(FLOOR - 84, FLOOR, 9):
        b += F(0, y, w, 1, "#5e585c")
    b += F(0, FLOOR - 88, w, 5, "#7e7880") + F(0, FLOOR - 1, w, 2, INK)
    for x in range(-20, w, 11):
        b += L([(x, FLOOR - 88), (x + 40, 96)], "#6e7684", 0.8) + L([(x + 40, FLOOR - 88), (x, 96)], "#6e7684", 0.8)
    for x in range(20, w, 110):
        b += R(x, 92, 4, 112, "#5a6070")
    b += R(396, 130, 6, 172, "#5a6070") + R(352, 116, 48, 36, "#a8a4a8") + F(362, 128, 20, 16, "#8a5a5a") + F(365, 131, 14, 10, "#a8a4a8") + R(346, 152, 24, 3, "#b0603e")
    b += L([(348, 155), (352, 172), (364, 172), (368, 155)], "#c8c4c8", 1) + L([(354, 155), (360, 172)], "#c8c4c8", 1) + L([(362, 155), (355, 172)], "#c8c4c8", 1)
    b += "<path d='M0,322 L%d,322' stroke='#9a96a0' stroke-width='2'/>" % w
    put("yard", 0, 0, w, 360, b, True)
    b = R(-34, -20, 68, 5, "#7a5a44") + R(-28, -15, 5, 15, "#4a4a56") + R(23, -15, 5, 15, "#4a4a56")
    put("bench", -37, -23, 74, 25, b)

    # Parada de autobús bajo la lluvia / Bus stop in the rain
    w = 420
    b = F(0, 0, w, FLOOR, "#4a5262") + F(0, FLOOR, w, 72, "#3e424e")
    for (x, ww, h) in ((0, 60, 150), (64, 44, 190), (112, 70, 132), (186, 50, 176), (240, 66, 146), (310, 40, 200), (354, 66, 158)):
        b += F(x, FLOOR - h, ww, h, "#3e4656")
        for wy in range(FLOOR - h + 10, FLOOR - 20, 16):
            for wx in range(x + 6, x + ww - 6, 12):
                b += F(wx, wy, 5, 7, "#7a7a6a" if (wx * 3 + wy) % 7 == 0 else "#353c4a")
    b += F(0, FLOOR - 1, w, 2, INK) + F(0, 330, w, 3, "#5a5e6a")
    b += R(140, 176, 150, 8, "#6a7488") + R(146, 184, 5, 118, "#5a6478") + R(280, 184, 5, 118, "#5a6478") + F(151, 190, 129, 78, "#56627a") + L([(166, 256), (206, 196)], "#6a768e") + L([(216, 260), (256, 198)], "#6a768e")
    b += R(170, 278, 90, 5, "#7a5a44") + R(178, 283, 4, 18, "#4a4a56") + R(248, 283, 4, 18, "#4a4a56")
    b += R(320, 190, 4, 112, "#5a6478") + R(308, 168, 28, 28, "#8a6a4a") + F(313, 176, 18, 10, "#d8d4c8")
    put("bus", 0, 0, w, 360, b, True)

    # Oficina / Office
    w = 480
    b = room(w, "#5e6068", "#4a4c54")
    for x in (40, 180, 320):
        b += R(x, 58, 100, 8, "#c8ccc8") + F(x + 4, 66, 92, 3, "#e0e4dc")
    b += window(36, 100, 92, 64, "#6a7488") + window(150, 100, 92, 64, "#6a7488")
    b += E(290, 128, 19, 19, "#c8c4b8") + E(290, 128, 15, 15, "#dcd8cc", rim=0)
    b += R(336, 110, 60, 46, "#7a6a50") + F(341, 115, 14, 18, "#c8c4b8") + F(359, 118, 14, 18, "#a89c78") + F(377, 114, 13, 20, "#c8c4b8") + F(345, 137, 18, 12, "#8a9aa0")
    for x in (20, 160, 420):
        b += R(x, 212, 8, 90, "#6e7078")
    b += R(28, 216, 132, 64, "#747680") + R(168, 216, 140, 64, "#747680")
    b += R(438, 196, 22, 106, "#a8acb4") + E(449, 184, 10, 14, "#8aa8c0") + F(444, 222, 10, 8, "#5a5e6a")
    put("office", 0, 0, w, 360, b, True)
    b = R(-40, -44, 84, 6, "#8a7a68") + R(-36, -38, 5, 38, "#5a5a64") + R(36, -38, 5, 38, "#5a5a64") + R(12, -34, 24, 30, "#6e6a70") + F(20, -28, 8, 2, "#a8a4a8") + F(20, -16, 8, 2, "#a8a4a8")
    b += R(-39, -70, 22, 22, "#24222e") + F(-19, -68, 2, 18, "#8ab0c0") + R(-32, -48, 10, 4, "#24222e") + R(20, -56, 18, 12, "#c8c4b8") + R(22, -60, 16, 4, "#b8b4a8")
    put("workdesk", -43, -75, 90, 77, b)

    # Cocina, un cumpleaños / Kitchen, a birthday
    w = 420
    b = room(w, "#6a6258", "#54483e", 20)
    b += R(20, 96, 96, 56, "#7a6a58") + F(67, 100, 2, 48, INK) + R(20, 214, 110, 88, "#7a6a58") + R(16, 206, 118, 8, "#a8a094") + F(74, 218, 2, 80, INK)
    b += R(36, 190, 26, 16, "#9aa0a8") + E(94, 200, 9, 6, "#8a5a4a")
    b += window(300, 100, 66, 70, "#23263a", "#7a6a58", "".join(F(300 + (i * 37) % 64, 104 + (i * 23) % 60, 1.6, 1.6, "#a8a898") for i in range(9)))
    b += L([(214, 0), (214, 112)], INK, 1.5) + P([(196, 128), (204, 110), (224, 110), (232, 128)], "#a88a4a") + F(200, 128, 28, 2, "#f0dca0")
    b += R(388, 130, 22, 172, "#8a9098") + F(391, 200, 3, 14, "#5a5e6a")
    put("kitchen", 0, 0, w, 360, b, True)
    b = R(-7, -52, 14, 28, "#6a4e3a") + R(-10, -26, 20, 4, "#7a5a44") + R(-9, -22, 3, 22, "#5a4232") + R(6, -22, 3, 22, "#5a4232") + F(-4, -46, 8, 16, "#5a4232")
    put("chair", -12, -54, 24, 56, b)
    b = R(-56, -42, 112, 6, "#8a6a4e") + R(-50, -36, 5, 36, "#5a4232") + R(45, -36, 5, 36, "#5a4232")
    b += E(0, -44, 14, 3, "#c8c4b8") + R(-10, -56, 20, 12, "#e0d4c4") + F(-10, -51, 20, 3, "#a86a70") + R(-1, -64, 2.4, 8, "#8aa8c0", rim=0)
    put("table", -58, -68, 116, 70, b)

    # Parque en otoño / Park in autumn
    w = 460
    b = F(0, 0, w, FLOOR, "#8a8a8e") + F(0, 190, w, 98, "#94928e") + F(0, FLOOR, w, 72, "#6e685e")
    for (x, y, r) in ((30, 236, 40), (110, 244, 34), (200, 238, 44), (300, 242, 38), (390, 236, 46), (450, 244, 30)):
        b += E(x, y, r, r * 0.8, "#7c7870", rim=0.1, sh=0.15)
    b += F(0, 262, w, 26, "#7a7668") + F(0, FLOOR - 1, w, 2, INK) + F(0, 318, w, 2, "#5e584e")
    b += hs("M84,300 Q92,240 86,190 L70,160 L78,158 L92,180 L98,140 L105,142 L102,186 L122,160 L128,164 L108,200 Q104,250 114,300 Z", "#4e443e")
    for (x, y, r) in ((60, 146, 24), (98, 122, 30), (134, 148, 24), (84, 160, 16)):
        b += E(x, y, r, r * 0.78, "#9a6e48", rim=0.25)
    b += R(330, 190, 4, 112, "#3e3e48") + R(324, 180, 16, 14, "#c8b888") + R(322, 176, 20, 4, "#3e3e48")
    put("park", 0, 0, w, 360, b, True)
    b = R(-36, -42, 72, 5, "#6e5442") + R(-36, -34, 72, 5, "#6e5442") + R(-38, -22, 76, 5, "#7e604a") + R(-32, -44, 4, 44, "#3e3e48") + R(28, -44, 4, 44, "#3e3e48")
    put("parkbench", -41, -47, 82, 49, b)

    # Cementerio / Cemetery
    w = 900
    b = F(0, 0, w, FLOOR, "#5e6068") + F(0, 150, w, 138, "#686a72") + F(0, FLOOR, w, 72, "#3e4442")
    for i in range(9):
        x = i * 110 - 10
        b += E(x + 40, 270, 80, 34, "#4e5458", rim=0, sh=0.1)
    b += F(0, 268, w, 20, "#464c4c") + F(0, FLOOR - 1, w, 2, INK)
    # Verja / Railings
    for x in range(0, w, 13):
        b += F(x, 214, 2, 66, "#2e2e38") + F(x - 1, 210, 4, 4, "#2e2e38")
    b += F(0, 226, w, 2, "#2e2e38") + F(0, 268, w, 2, "#2e2e38")
    # Lápidas al fondo / Headstones in the back
    def stone(x, y, s, c="#7e8288", cross=False):
        if cross:
            return R(x - 3 * s, y - 34 * s, 6 * s, 34 * s, c) + R(x - 11 * s, y - 26 * s, 22 * s, 6 * s, c)
        d = "M%g,%g L%g,%g Q%g,%g %g,%g Q%g,%g %g,%g L%g,%g Z" % (x - 12 * s, y, x - 12 * s, y - 24 * s, x - 12 * s, y - 36 * s, x, y - 36 * s, x + 12 * s, y - 36 * s, x + 12 * s, y - 24 * s, x + 12 * s, y)
        return hs(d, c) + F(x - 6 * s, y - 24 * s, 12 * s, 1.5, dark(c, 0.3)) + F(x - 5 * s, y - 19 * s, 10 * s, 1.5, dark(c, 0.3))
    for (x, s, cr) in ((150, 0.9, 0), (196, 0.8, 1), (246, 0.95, 0), (330, 0.8, 0), (388, 0.9, 1), (450, 0.8, 0), (520, 0.95, 0), (760, 0.85, 1), (820, 0.9, 0), (868, 0.8, 0)):
        b += stone(x, 292, s, "#72767e", bool(cr))
    # Árbol seco / Bare tree
    b += hs("M596,292 Q604,220 600,170 L574,134 L580,131 L602,156 L606,104 L611,105 L611,154 L640,122 L645,126 L614,176 Q610,236 622,292 Z", "#3a363e")
    b += L([(577, 133), (560, 126)], "#3a363e", 2) + L([(590, 146), (578, 116)], "#3a363e", 2) + L([(608, 124), (622, 96)], "#3a363e", 2) + L([(641, 124), (660, 120)], "#3a363e", 2) + L([(630, 134), (636, 108)], "#3a363e", 2)
    # Puerta / Gate
    b += R(34, 170, 16, 122, "#5a5c64") + R(104, 170, 16, 122, "#5a5c64") + E(42, 166, 9, 7, "#6a6c74") + E(112, 166, 9, 7, "#6a6c74")
    b += "<path d='M50,184 Q77,150 104,184' fill='none' stroke='#2e2e38' stroke-width='4'/>"
    for x in range(0, w, 23):
        b += F(x, 296 + (x * 7) % 40, 5, 1, "#525a56") + F(x + 9, 304 + (x * 5) % 36, 3, 1, "#333836")
    put("cemetery", 0, 0, w, 360, b, True)
    b = R(-9, -34, 18, 14, "#c8c8cc") + R(-10, -18, 20, 4, "#c8c8cc") + R(-9, -14, 2, 14, "#8a8a92") + R(7, -14, 2, 14, "#8a8a92")
    put("foldchair", -12, -36, 24, 38, b)
    # Retrato en su caballete, con crespón y velas / Portrait on its easel, with a mourning ribbon and candles
    b = L([(-10, 0), (-2, -48)], "#4a3a34", 2.4) + L([(10, 0), (2, -48)], "#4a3a34", 2.4) + R(-16, -58, 32, 38, "#6a5238") + F(-12, -54, 24, 30, "#8a929e")
    b += F(-7, -34, 14, 10, "#4e4a46") + E(0, -41, 6.5, 7, "#d8bca8", rim=0, sh=0.15) + F(-7, -44, 2, 6, "#c8c8d0") + F(5, -44, 2, 6, "#c8c8d0") + F(-5, -42, 4, 3, "#2b2945") + F(1, -42, 4, 3, "#2b2945") + F(-2, -36, 4, 1, "#844e5c")
    b += P([(5, -59), (17, -47), (17, -41), (-1, -59)], "#1e1a22", rim=0)
    put("portrait", -20, -62, 40, 64, b)
    # Corona de flores marchitas / Wreath of wilted flowers
    b = L([(0, -14), (-8, 0)], "#4a3a34", 2) + L([(0, -14), (8, 0)], "#4a3a34", 2)
    b += "<circle cx='0' cy='-24' r='12' fill='none' stroke='#46543e' stroke-width='7'/>"
    for (x, y, c) in ((-11, -28, "#9a6a70"), (-4, -35, "#a8a08a"), (7, -34, "#9a6a70"), (12, -24, "#a8a08a"), (6, -14, "#9a6a70"), (-7, -15, "#a8a08a")):
        b += E(x, y, 3.4, 3.2, c, rim=0.2)
    put("wreath", -20, -42, 40, 44, b)
    # La lápida y la fosa: el hueco por detrás y el borde por delante / The headstone and the grave: the pit behind and the rim in front
    b = hs("M-24,0 L-24,-46 Q-24,-70 0,-70 Q24,-70 24,-46 L24,0 Z", "#8a8e96") + R(-29, -6, 58, 7, "#72767e")
    put("headstone", -32, -74, 64, 78, b)
    b = hs("M-62,-6 Q-40,-16 0,-15 Q42,-16 62,-6 L56,10 L-56,10 Z", "#5a4c3e") + hs("M-52,-3 Q0,-13 52,-3 L48,12 L-48,12 Z", "#120e14", rim=0)
    put("pit", -66, -20, 132, 34, b)
    b = F(-62, 12, 124, 40, "#3e4442")
    b += hs("M-58,6 Q-52,2 -47,6 Q0,14 47,6 Q53,2 58,6 Q30,20 0,19 Q-30,20 -58,6 Z", "#5e5042")
    put("pitfront", -66, 0, 132, 50, b, True)
    b = hs("M-34,0 Q-26,-18 -8,-22 Q8,-26 20,-14 Q32,-8 36,0 Z", "#5a4c3e") + R(8, -48, 2.4, 40, "#7a5a44") + P([(4, -12), (14, -12), (13, 0), (9, 4), (5, 0)], "#8a8e96")
    put("dirt", -38, -52, 78, 56, b)

    # --- Los demás: siluetas sin cara / Everyone else: faceless silhouettes ---
    def person(name, h, c, kind):
        k = h / 100.0
        d = dark(c, 0.25)
        b = ""
        if kind == "kid":
            b += R(-7, -30, 6, 30, d, rim=0.1) + R(1, -30, 6, 30, d, rim=0.1)
            b += hs("M-12,-28 L-11,-58 Q0,-64 11,-58 L12,-28 Z", c) + R(-16, -56, 6, 26, c) + R(10, -56, 6, 26, c)
            b += E(0, -76, 14, 15, light(c, 0.08))
        else:
            b += R(-9, -46, 8, 46, d, rim=0.1) + R(1, -46, 8, 46, d, rim=0.1)
            b += hs("M-14,-42 L-14,-78 Q0,-86 14,-78 L14,-42 Z", c) + R(-19, -77, 6, 36, c) + R(13, -77, 6, 36, c)
            b += E(0, -94, 10, 12, light(c, 0.08))
            if kind == "woman":
                b += hs("M-12,-88 Q-12,-108 0,-108 Q12,-108 12,-88 L10,-78 L6,-96 L-6,-96 L-10,-78 Z", d)
            if kind == "umbrella":
                b += R(17, -132, 2, 84, d, rim=0) + hs("M-14,-126 Q18,-160 50,-126 Q42,-131 34,-126 Q26,-131 18,-126 Q10,-131 2,-126 Q-6,-131 -14,-126 Z", d)
        g = "<g transform='scale(%g)'>%s</g>" % (k, b)
        put(name, -26 * k - 2, -165 * k if kind == "umbrella" else -114 * k, (84 if kind == "umbrella" else 52) * k + 4, (167 if kind == "umbrella" else 116) * k, g)
    person("kid_a", 84, "#56607e", "kid")
    person("kid_b", 84, "#6a5a6e", "kid")
    person("man", 100, "#4e5466", "man")
    person("woman", 96, "#665a6c", "woman")
    person("umbrella", 100, "#3e4456", "umbrella")
    b = E(0, -5, 6, 4.4, "#8a8e9a") + E(5, -10, 3, 3, "#6a7080", rim=0) + F(8, -10, 2, 1.4, "#c8a860") + F(-9, -6, 4, 2, "#6a6e7a") + F(-1, -1, 1, 2, "#a86a5a") + F(2, -1, 1, 2, "#a86a5a")
    put("pigeon", -11, -15, 23, 17, b)
