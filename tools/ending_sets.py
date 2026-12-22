"""Decorados del final solitario, en capas. Los llama tools/ending_art.py.
Sets for the lonely ending, in layers. Called by tools/ending_art.py.

Suelo en y = 286, pies en y = 304; el plano solo enseña de medio torso para arriba, así que las capas
se recortan entre y = 20 e y = 270 (menos el cementerio, que acaba en plano general).
 Cada escena tiene un fondo lejano (_far), el decorado por el que
anda (_mid) y a veces un primer término (_near). Las piezas sueltas van con su origen en el suelo.
Floor at y = 286, feet at y = 304; the shot only shows from mid torso up, so the layers are cropped
between y = 20 and y = 270 (except the cemetery, which ends in a wide shot).
 Each scene has a distant backdrop (_far), the set he walks through
(_mid) and sometimes a foreground (_near). Loose props have their origin on the ground.
"""
import math
import random

FL = 286


def build(A):
    F, P, S, E, V, GR, GLOW, clip = A.F, A.P, A.S, A.E, A.V, A.GR, A.GLOW, A.clip
    mix, dk, lt, INK = A.mix, A.dk, A.lt, A.INK

    def B(x, y, w, h, c, dx=3, dy=2, inner="", o=True):
        d = "M%g,%g h%g v%g h%g Z" % (x, y, w, h, -w)
        return V(d, c, dx, dy, 0.3, 0.2, inner) + (S(d, INK, 1.2) if o else "")

    def boards(w, c, rng, y0=FL, gloss=0.0):
        """Tarima en perspectiva, con vetas, nudos y brillo / Floorboards in perspective, with grain, knots and gloss"""
        b = GR(0, y0, w, 360 - y0, [(0, dk(c, 0.42), 1), (0.3, c, 1), (1, dk(c, 0.3), 1)])
        y = y0
        k = 0
        while y < 360:
            h = 5 + k * 3.2
            b += F(0, y, w, 1, dk(c, 0.5)) + F(0, y + 1, w, 1, lt(c, 0.12), 0.7)
            x = rng.uniform(-80, 0)
            while x < w:
                ln = rng.uniform(70, 170) * (1 + k * 0.12)
                b += F(x, y, 1, h, dk(c, 0.5)) + F(x + 1, y + 1, ln - 1, h - 1, rng.choice([lt(c, 0.1), dk(c, 0.14), c]), 0.35)
                for _ in range(3):
                    gx = x + rng.uniform(4, ln * 0.7)
                    b += F(gx, y + rng.uniform(1, max(1.5, h - 1)), rng.uniform(10, 40), 1, dk(c, 0.25), 0.7)
                if rng.random() < 0.25:
                    b += E(x + ln * 0.5, y + h * 0.5, 3, 1.4, dk(c, 0.4))
                x += ln
            y += h
            k += 1
        return b

    def skirting(w, c, y=FL, h=14):
        return F(0, y - h, w, h, c) + F(0, y - h, w, 1, lt(c, 0.35)) + F(0, y - h + 3, w, 1, dk(c, 0.25)) + F(0, y - 2, w, 3, INK)

    def paper(w, c, motif, rng, h=FL):
        b = GR(0, 0, w, h, [(0, dk(c, 0.5), 1), (0.35, dk(c, 0.1), 1), (0.8, c, 1), (1, dk(c, 0.25), 1)])
        c2 = lt(c, 0.12)
        for i, x in enumerate(range(0, w, 26)):
            if motif == "stars":
                for j, y in enumerate(range(10 + (i % 2) * 20, h, 40)):
                    b += (P("M%g,%g l2,4 l4,2 l-4,2 l-2,4 l-2,-4 l-4,-2 l4,-2 Z" % (x, y), c2) if (i + j) % 3 else E(x, y + 5, 4, 4, c2) + E(x + 2, y + 4, 4, 4, dk(c, 0.03)))
            elif motif == "damask":
                b += F(x, 0, 13, h, lt(c, 0.05))
                for j, y in enumerate(range(8 + (i % 2) * 24, h, 48)):
                    b += P("M%g,%g q8,8 0,20 q-8,-12 0,-20 Z" % (x + 6, y), c2, 0.8) + S("M%g,%g q-7,3 -8,10 M%g,%g q7,3 8,10" % (x + 6, y + 14, x + 6, y + 14), c2, 1, 0.8)
            elif motif == "stripes":
                b += F(x, 0, 12, h, lt(c, 0.06)) + F(x + 12, 0, 1, h, dk(c, 0.18))
        for _ in range(w // 60):       # desconchones y manchas / scuffs and stains
            x, y = rng.uniform(0, w), rng.uniform(40, h - 30)
            b += E(x, y, rng.uniform(8, 26), rng.uniform(4, 12), dk(c, 0.2), 0.25)
        return b

    def window(x, y, w, h, sky, frame="#c8c4cc", bits="", panes=(2, 2)):
        b = B(x - 7, y - 7, w + 14, h + 14, frame) + GR(x, y, w, h, sky) + clip("M%g,%g h%g v%g h%g Z" % (x, y, w, h, -w), bits)
        for i in range(1, panes[0]):
            b += F(x + w * i / panes[0] - 2, y, 4, h, frame) + F(x + w * i / panes[0] + 1, y, 1, h, dk(frame, 0.35))
        for i in range(1, panes[1]):
            b += F(x, y + h * i / panes[1] - 2, w, 4, frame) + F(x, y + h * i / panes[1] + 1, w, 1, dk(frame, 0.35))
        b += S("M%g,%g l%g,%g M%g,%g l%g,%g" % (x + 8, y + h * 0.42, w * 0.16, -h * 0.26, x + 16, y + h * 0.44, w * 0.13, -h * 0.2), "#ffffff", 1.4, 0.35)
        return b + S("M%g,%g h%g v%g h%g Z" % (x, y, w, h, -w), INK, 1.2) + B(x - 12, y + h + 6, w + 24, 8, frame)

    def curtain(x, y, w, h, c, left=True):
        d = ("M%g,%g h%g q%g,%g %g,%g h%g Z" if left else "M%g,%g h%g v%g h%g q%g,%g %g,%g Z")
        d = "M%g,%g L%g,%g Q%g,%g %g,%g L%g,%g Z" % ((x, y, x + w, y, x + w * 0.95, y + h * 0.6, x + w * 0.55, y + h, x, y + h) if left else (x, y, x + w, y, x + w, y + h * 0.5, x + w, y + h, x + w * 0.45, y + h))
        f = "".join(S("M%g,%g Q%g,%g %g,%g" % (x + w * k, y, x + w * k + 2, y + h * 0.6, x + w * k * (0.6 if left else 1.0) + (0 if left else 4), y + h), dk(c, 0.32), 2) + S("M%g,%g L%g,%g" % (x + w * k + 3, y, x + w * k + 3, y + h), lt(c, 0.12), 1) for k in (0.18, 0.36, 0.54, 0.72, 0.9))
        return V(d, c, 3, 2, 0.3, 0.15, f) + S(d, INK, 1.2)

    def door(x, w, h, c, glass=False, knob=1):
        y = FL - h
        b = B(x - 10, y - 10, w + 20, h + 10, dk(c, 0.18)) + B(x, y, w, h, c)
        if glass:
            b += B(x + 14, y + 24, w - 28, h * 0.36, "#8a9a9e") + S("M%g,%g l24,-40" % (x + 24, y + h * 0.3), "#c8d8da", 2, 0.6) + S("M%g,%g h%g M%g,%g h%g" % (x + 14, y + h * 0.22, w - 28, x + 14, y + h * 0.32, w - 28), "#6a787c", 1)
        else:
            b += B(x + 12, y + 16, w - 24, h * 0.38, dk(c, 0.08), -2, -2)
        b += B(x + 12, y + h * 0.54, w - 24, h * 0.38, dk(c, 0.08), -2, -2)
        kx = x + (w - 12 if knob > 0 else 12)
        return b + E(kx, y + h * 0.52, 4, 4, "#c8a050") + E(kx - 1, y + h * 0.515, 1.4, 1.4, "#fff0c0") + F(kx - 1, y + h * 0.55, 2, 4, INK)

    def frame(x, y, w, h, c, inner, cord=True):
        b = S("M%g,%g L%g,%g L%g,%g" % (x + 6, y, x + w / 2, y - 12, x + w - 6, y), dk(c, 0.4), 1) if cord else ""
        return b + B(x, y, w, h, c) + clip("M%g,%g h%g v%g h%g Z" % (x + 5, y + 5, w - 10, h - 10, -(w - 10)), F(x, y, w, h, "#b8b0a8") + inner) + S("M%g,%g h%g v%g h%g Z" % (x + 5, y + 5, w - 10, h - 10, -(w - 10)), INK, 1)

    def portrait(x, y, w, h, c, hair, coat):
        """Una foto de familia sin cara / A faceless family photo"""
        return frame(x, y, w, h, c, F(x, y, w, h * 0.6, "#a8b0b4") + E(x + w / 2, y + h * 0.42, w * 0.17, h * 0.19, "#d0b4a4") + P("M%g,%g q%g,%g %g,0 q0,%g %g,%g q%g,%g %g,%g Z" % (x + w * 0.31, y + h * 0.42, w * 0.19, -h * 0.36, w * 0.38, -h * 0.02, -w * 0.06, -h * 0.02, -w * 0.13, -h * 0.12, -w * 0.26, 0), hair) + P("M%g,%g q%g,%g %g,0 v%g h%g Z" % (x + w * 0.18, y + h * 0.86, w * 0.32, -h * 0.4, w * 0.64, h, -w * 0.64), coat))

    def books(x, y, w, rng, hmax=26):
        b, e = "", x + w
        cols = ["#7a3a44", "#3a5a6e", "#8a7440", "#46603e", "#5a4a70", "#a89a80", "#6a4a34"]
        while x < e - 5:
            bw, bh, c = rng.randint(4, 8), rng.randint(int(hmax * 0.65), hmax), rng.choice(cols)
            if rng.random() < 0.12:
                x += bw + 4
                continue
            b += F(x, y - bh, bw, bh, c) + F(x, y - bh, 1, bh, lt(c, 0.25)) + F(x + bw - 1, y - bh, 1, bh, INK) + F(x + 1, y - bh + 4, bw - 2, 1, lt(c, 0.4)) + F(x + 1, y - 6, bw - 2, 1, lt(c, 0.4))
            x += bw
        return b

    def lamp(x, y, c="#c8a860", r=20):
        return S("M%g,-10 V%g" % (x, y), INK, 2) + V("M%g,%g L%g,%g h%g L%g,%g Z" % (x - r, y + 18, x - r * 0.45, y, r * 0.9, x + r, y + 18), c, 2, 2) + E(x, y + 19, r * 0.4, 3, "#fff2c8") + GLOW(x, y + 24, 120, 80, "#ffe0a0", 0.3) + GR(x - r * 3.2, y + 18, r * 6.4, FL - y, [(0, "#ffe0a0", 0.0), (1, "#ffe0a0", 0.0)])

    def shaft(x, y, w, h, dx, c, a):
        d, u = A.grad([(0, c, a), (1, c, 0.0)])
        return d + P("M%g,%g h%g l%g,%g h%g Z" % (x, y, w, dx, h, -w * 1.35), u)

    def tree(x, y, h, c, rng, leaves=None, w=16, spread=1.0):
        out = ""

        def limb(x0, y0, a, ln, wd, lv):
            nonlocal out
            x1, y1 = x0 + math.cos(a) * ln, y0 + math.sin(a) * ln
            mx, my = (x0 + x1) / 2 + rng.uniform(-ln, ln) * 0.09, (y0 + y1) / 2
            out += S("M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % (x0, y0, mx, my, x1, y1), c, wd)
            if wd > 3:
                out += S("M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" % (x0 + wd * 0.25, y0, mx + wd * 0.25, my, x1 + wd * 0.2, y1), lt(c, 0.16), max(1, wd * 0.18))
            if lv > 0:
                for s in ([-1, 1] if rng.random() < 0.75 else [-1, 0.2, 1]):
                    limb(x1, y1, a + s * rng.uniform(0.28, 0.6) * spread, ln * rng.uniform(0.62, 0.8), wd * 0.62, lv - 1)
            elif leaves:
                for _ in range(9):
                    out += E(x1 + rng.uniform(-15, 15), y1 + rng.uniform(-12, 12), rng.uniform(3, 7), rng.uniform(2, 5), rng.choice(leaves))
        out += P("M%g,%g q%g,-10 %g,-26 h%g q0,16 %g,26 Z" % (x - w * 1.1, y, w * 0.6, w * 0.6, w, w * 0.6), c)
        limb(x, y - 18, -math.pi / 2 + rng.uniform(-0.08, 0.08), h * 0.34, w, 5)
        return out

    def prop(name, x, y, w, h, b):
        A.ART[name] = (x, y, w, h, b, "part")

    # ================================================================ 0 · Dormitorio y pasillo / Bedroom and hallway
    rng = random.Random(1)
    W = 1400
    c = "#3c4a80"
    b = paper(760, c, "stars", rng) + GR(0, FL - 90, 760, 90, [(0, "#5a6496", 1), (1, "#424a78", 1)]) + F(0, FL - 92, 760, 4, "#8a90b8") + F(0, FL - 88, 760, 1, INK)
    for x in range(0, 760, 38):
        b += F(x, FL - 86, 1, 74, "#363e68") + F(x + 1, FL - 86, 1, 74, "#6a74a4")
    # Ventanal del amanecer, con la luz que entra / Dawn window, with the light coming in
    dawn = [(0, "#5a6a96", 1), (0.6, "#a08aa4", 1), (1, "#d8a898", 1)]
    sky = "".join(E(330 + i * 34, 128 - (i % 2) * 7, 30, 7, "#c8a0a8", 0.7) for i in range(6)) + P("M320,170 l24,-22 24,18 20,-26 30,28 26,-14 26,16 v40 h-160 Z", "#4a4a72")
    b += window(334, 48, 140, 122, dawn, "#aeb2cc", sky) + curtain(306, 30, 46, 172, "#6a4a78") + curtain(456, 30, 46, 172, "#6a4a78", False) + B(296, 24, 216, 8, "#5a4a60") + E(294, 28, 6, 6, "#c8a050") + E(514, 28, 6, 6, "#c8a050")
    # Cabecera de la cama a la izquierda / The bed's headboard on the left
    b += B(66, 168, 12, 126, "#5e4a68") + E(72, 164, 9, 9, "#7a6286") + S("M64,164 a9,9 0 0 1 14,-5", "#a890b4", 1.4)
    b += B(100, 66, 92, 8, "#7a6286") + books(104, 66, 50, rng) + V("M162,66 v-14 q0,-8 9,-8 q9,0 9,8 v14 Z", "#a87a58", 2, 1) + E(166, 48, 3.4, 3.4, "#a87a58") + E(177, 48, 3.4, 3.4, "#a87a58") + F(168, 53, 1.6, 1.6, INK) + F(173, 53, 1.6, 1.6, INK)
    b += frame(210, 92, 60, 48, "#7a6a50", GR(210, 92, 60, 48, [(0, "#20264e", 1), (1, "#3a3a6e", 1)]) + E(240, 116, 9, 9, "#e8c070") + E(224, 106, 3, 3, "#c86a6a") + E(256, 124, 4, 4, "#6aa0c8") + "".join(F(x, y, 1, 1, "#fff") for x, y in ((220, 122), (232, 102), (250, 104), (262, 112))))
    b += S("M560,-5 V46", "#c8c4d8", 1) + S("M536,46 h48 M536,46 v22 M560,46 v32 M584,46 v18", "#c8c4d8", 1) + P("M536,68 l3,6 7,1 -5,5 1,7 -6,-3 -6,3 1,-7 -5,-5 7,-1 Z", "#e8d08a") + E(560, 86, 8, 8, "#e8e0c8") + E(564, 84, 8, 8, dk(c, 0.03)) + P("M584,64 l3,6 7,1 -5,5 1,7 -6,-3 -6,3 1,-7 -5,-5 7,-1 Z", "#8ab0d8")
    # Escritorio con el flexo / Desk with the lamp
    b += B(588, 206, 120, 9, "#8a6a54") + B(596, 215, 8, 80, "#6e5242") + B(692, 215, 8, 80, "#6e5242") + B(648, 215, 44, 46, "#7c5e4a") + B(652, 220, 36, 16, "#8a6a54") + B(652, 240, 36, 16, "#8a6a54") + E(670, 228, 2, 2, "#e0c070") + E(670, 248, 2, 2, "#e0c070")
    b += books(596, 206, 36, rng, 20) + B(640, 201, 34, 5, "#d8d4c8") + S("M684,206 v-26 l-14,-16", "#4a4a5e", 2.4) + V("M660,166 l16,-10 8,14 -14,8 Z", "#b85a5a", 2, 1) + F(604, 172, 0, 0, INK)
    for i, (x, y) in enumerate(((604, 92), (640, 84), (680, 100))):
        b += "<g transform='rotate(%d %d %d)'>%s</g>" % ((-6, 4, -3)[i], x, y, F(x, y, 28, 34, "#e8e2d4") + (P("M%d,%d l8,-10 8,10 v10 h-16 Z" % (x + 6, y + 18), "#c87a6a") if i == 0 else E(x + 14, y + 16, 7, 7, "#e8b858") if i == 1 else S("M%d,%d q6,-14 12,0 t10,0" % (x + 4, y + 20), "#5a7ab0", 2)) + F(x + 11, y - 2, 6, 4, "#a8b8c8"))
    # Marco de la puerta y pasillo / Doorway and hallway
    b2 = "<g transform='translate(760 0)'>" + paper(640, "#6a5a5e", "damask", rng) + GR(0, FL - 96, 640, 96, [(0, "#5e4a48", 1), (1, "#46363a", 1)]) + F(0, FL - 98, 640, 5, "#8a7068") + F(0, FL - 93, 640, 1, INK)
    for x in range(10, 640, 74):
        b2 += B(x, FL - 84, 60, 58, "#584442", -2, -2)
    b2 += portrait(70, 66, 62, 78, "#8a6a40", "#2a2430", "#4a5a7a") + portrait(160, 82, 48, 60, "#5a4438", "#6a4a34", "#7a5a5a") + frame(236, 60, 86, 64, "#8a6a40", F(236, 60, 86, 64, "#8a9aa8") + P("M236,112 q24,-26 44,-6 q20,-20 42,-2 v30 h-90 Z", "#5a7a5e") + E(300, 78, 6, 6, "#f0dca0")) + portrait(352, 78, 50, 62, "#5a4438", "#8a7a6a", "#5a5a4a")
    b2 += B(100, FL - 74, 92, 6, "#7a5a44") + B(108, FL - 68, 5, 70, "#5e4434") + B(178, FL - 68, 5, 70, "#5e4434") + V("M134,%d q-10,-14 -3,-26 h24 q7,12 -3,26 Z" % (FL - 74), "#5a7a8a", 3, 1) + "".join(S("M146,%d q%d,-18 %d,-34" % (FL - 100, dx * 0.4, dx), "#5e6a44", 1.4) + E(146 + dx, FL - 136 + abs(dx) * 0.3, 4, 4, "#9a7a6a") for dx in (-18, -6, 8, 20))
    b2 += B(440, 96, 80, 8, "#6e5040") + "".join(S("M%d,104 q0,10 7,10" % x, "#c8a050", 2) for x in (452, 476, 500)) + V("M446,112 q-6,50 -2,92 h26 q2,-50 -6,-92 Z", "#4a4a58", 3, 1) + V("M492,112 q-4,30 0,60 q10,4 18,0 q4,-30 -4,-60 Z", "#8a5a4a", 3, 1)
    b2 += lamp(290, 14) + "</g>"
    b += b2 + B(744, -10, 24, FL + 12, "#7a5e52") + B(752, -10, 8, FL + 12, "#5e463e")
    b += skirting(W, "#4a4668") + F(768, FL - 14, W, 14, "#54403c") + F(768, FL - 14, W, 1, "#8a7068") + F(768, FL - 2, W, 3, INK) + boards(W, "#6a4e4a", rng)
    b += shaft(338, 50, 60, 300, 130, "#ffd0b0", 0.34) + shaft(408, 50, 60, 300, 130, "#ffd0b0", 0.34) + GLOW(560, 326, 130, 24, "#ffcfa8", 0.3)
    A.layer("s0_mid", W, b)
    # Colchón y edredón, por delante / Mattress and quilt, in front
    b = B(-60, -58, 258, 20, "#c8c4d8", 4, 3) + B(-62, -40, 264, 30, "#5e4a68", 4, 4, F(-62, -26, 264, 2, "#3e3048"))
    b += B(-54, -12, 10, 12, "#4a3a54") + B(184, -12, 10, 12, "#4a3a54") + B(196, -92, 10, 94, "#5e4a68") + E(201, -95, 7, 7, "#7a6286")
    b += V("M-56,-58 q-6,-22 12,-24 h64 q14,2 10,24 Z", "#e4e0ee", 4, 3) + S("M-36,-70 q22,6 50,0", "#a8a4bc", 1)
    prop("bed_front", -66, -104, 276, 108, b)
    def quilt(c, m):
        d = "M4,-60 Q14,-84 46,-80 Q100,-86 160,-72 Q172,-70 172,-52 L172,-16 Q150,-10 120,-15 Q80,-8 40,-15 Q18,-10 4,-16 Z"
        pat = "".join(P("M%d,%d l2,4 4,2 -4,2 -2,4 -2,-4 -4,-2 4,-2 Z" % (x, y), m) for x in range(18, 172, 26) for y in range(-74 + (x // 26 % 2) * 12, -12, 24))
        return V(d, c, 5, 4, 0.34, 0.2, pat + S("M50,-80 Q44,-46 54,-14 M104,-80 Q112,-50 100,-14 M144,-74 Q150,-44 146,-14", dk(c, 0.35), 2)) + V("M4,-60 Q14,-84 46,-80 L40,-66 Q22,-70 18,-16 Q8,-12 4,-16 Z", "#d8d4e4", 3, 2)
    prop("quilt_kid", 0, -92, 178, 86, quilt("#4a60b0", "#8a9ad8"))
    prop("quilt_teen", 0, -92, 178, 86, quilt("#54505e", "#625e6e"))

    # ================================================================ 1 · Baño / Bathroom
    rng = random.Random(2)
    W = 900
    b = GR(0, 0, W, FL, [(0, "#3e565e", 1), (0.5, "#6e8e94", 1), (1, "#56747c", 1)])
    for j, y in enumerate(range(0, FL, 18)):
        for x in range(-(j % 2) * 14, W, 28):
            t = rng.random()
            b += F(x + 1, y + 1, 26, 16, "#ffffff" if t < 0.35 else "#1a3a48", 0.05 + 0.05 * rng.random()) + F(x + 1, y + 1, 26, 1, "#d8eef0", 0.35) + F(x, y, 1, 18, "#3a525a") + (S("M%d,%d l6,7 -3,8" % (x + 9, y + 1), "#3a525a", 1) if t > 0.97 else "")
        b += F(0, y, W, 1, "#3a525a")
    b += F(0, 164, W, 12, "#3e6a74") + "".join(P("M%d,164 l8,6 -8,6 -8,-6 Z" % x, "#8ab8bc") for x in range(0, W, 24))
    for k, x in enumerate((60, 190, 320)):
        b += B(x, 58, 92, 92, "#a8b8bc") + GR(x + 5, 63, 82, 82, [(0, "#8aa6ae", 1), (1, "#b4ccd0", 1)]) + S("M%d,132 l40,-60 M%d,138 l40,-60" % (x + 14, x + 26), "#e4f4f4", 2, 0.6) + GLOW(x + 60, 140, 40, 26, "#e8f4f4", 0.5)
        b += V("M%d,210 h100 q-2,22 -26,24 h-48 q-24,-2 -26,-24 Z" % (x - 4), "#dce0e4", 4, 4) + B(x + 34, 234, 24, 54, "#c4c8d0") + S("M%d,210 v-16 q0,-8 12,-8 v5" % (x + 44), "#8a929e", 4) + S("M%d,210 v-16 q0,-8 12,-8" % (x + 43), "#e4ecf0", 1) + (V("M%d,210 v-14 h9 v14 Z" % (x + 76), "#c88a7a", 1, 1) + S("M%d,196 l-3,-13 M%d,196 l3,-10" % (x + 80, x + 82), "#e8e4dc", 2) if k == 0 else "")
        b += F(x + 10, 40, 72, 6, "#c8c4b4") + GLOW(x + 46, 52, 80, 40, "#fff4d8", 0.35)
    b += S("M450,34 H800", "#8a96a0", 4) + S("M450,33 H800", "#dce8ec", 1)
    b += "".join(S("M%d,34 a5,5 0 1 0 0.1,0" % x, "#8a96a0", 1.6) for x in range(462, 560, 14))
    cd = "M452,40 H556 Q548,160 560,292 H452 Z"
    b += V(cd, "#8aa8b8", 5, 2, 0.28, 0.2, "".join(S("M%d,40 Q%d,160 %d,292" % (x, x - 5, x + 3), "#66869a", 3) + S("M%d,40 Q%d,160 %d,292" % (x + 5, x, x + 8), "#b4ccd8", 1.4) for x in range(464, 560, 16)) + "".join(E(x, y, 4, 4, "#c8dce4", 0.7) for x in range(470, 560, 22) for y in range(60 + x % 3 * 12, 290, 40))) + S(cd, INK, 1.2)
    b += B(828, 90, 8, 60, "#8a7a6a") + V("M812,96 h42 v92 q-21,6 -42,0 Z", "#a8606a", 4, 2, 0.3, 0.2, F(812, 168, 60, 4, "#d8a8a8") + F(812, 176, 60, 2, "#d8a8a8")) + S("M812,96 h42 v92 q-21,6 -42,0 Z", INK, 1.2)
    b += GR(0, FL, W, 74, [(0, "#2e444c", 1), (0.4, "#5a7680", 1), (1, "#3e565e", 1)])
    for i, y in enumerate((286, 294, 306, 322, 342)):
        b += F(0, y, W, 1, "#2e444c")
        for x in range(-400, W + 400, 44):
            b += S("M%d,286 L%d,360" % (x, x + (x - 450) * 0.5), "#2e444c", 1, 0.4) if i == 0 else ""
    b += F(0, FL - 2, W, 3, INK) + GLOW(660, 322, 130, 16, "#c8e4ec", 0.4) + GLOW(250, 320, 200, 14, "#e8f4f0", 0.25)
    A.layer("s1_mid", W, b)
    # Mampara de la ducha, por delante de él: cristal claro arriba y esmerilado hasta el cuello
    # The shower screen, in front of him: clear glass at the top and frosted up to his neck
    b = GR(-88, 0, 172, 78, [(0, "#b4ccd4", 1), (0.5, "#9ab8c2", 1), (1, "#86a6b2", 1)])
    for _ in range(70):
        x, y = rng.uniform(-84, 80), rng.uniform(6, 70)
        b += E(x, y, rng.uniform(0.8, 1.6), rng.uniform(1.2, 2.6), rng.choice(["#dceef4", "#c8dee6", "#7c9caa"])) + (F(x - 0.4, y - 16, 0.9, 15, "#c4dae2", 0.8) if rng.random() < 0.3 else "")
    b += "".join(P("M%g,2 h12 l-26,76 h-12 Z" % x, "#d4e6ec", 0.45) for x in (-50, 20, 38))
    b += B(-92, -3, 180, 6, "#aab8c0", 2, 2) + F(-90, -2, 176, 1, "#eef6f8")
    for x in (-94, 84):
        b += B(x, -160, 8, 240, "#aab8c0", 3, 1) + F(x + 1.6, -158, 1.4, 236, "#eef6f8")
    b += B(-94, -152, 186, 7, "#aab8c0", 2, 2) + B(68, 14, 5, 34, "#d4dee2", 2, 1)
    prop("shower_glass", -98, -162, 196, 242, b)
    # Alcachofa grande, con su brazo / A big shower head, with its arm
    b = S("M44,-30 H10 q-10,0 -10,10 v8", "#6a7680", 6) + S("M44,-31 H10 q-9,0 -10,9", "#dce8ec", 1.4) + V("M-8,-14 h16 l16,12 v4 h-48 v-4 Z", "#aebac2", 4, 3, 0.35, 0.4) + F(-23, 0, 46, 3, "#5a6670") + "".join(F(x, 1, 2, 2, "#dceaf0") for x in range(-20, 21, 5)) + B(40, -40, 7, 20, "#aebac2", 2, 1)
    prop("shower_head", -28, -44, 78, 52, b)
    # Espuma del champú / Shampoo foam
    b = ""
    fr = random.Random(8)
    pts = [(-30, 0), (-24, -9), (-14, -16), (-3, -20), (9, -19), (19, -13), (26, -5), (-18, -4), (-6, -8), (6, -8), (15, -3), (-28, 9), (-10, 3), (3, 2)]
    for x, y in pts:
        q = fr.uniform(6.5, 9.5)
        b += E(x, y, q, q * 0.9, "#c4d6e4") + E(x - 0.8, y - 1.4, q * 0.86, q * 0.74, "#f4f9fc") + E(x - q * 0.35, y - q * 0.4, q * 0.24, q * 0.2, "#ffffff")
    b += "".join(E(x, y, 2, 2, "#dcebf4") + E(x - 0.5, y - 0.6, 0.8, 0.8, "#ffffff") for x, y in ((-36, -14), (32, -18), (-20, -27), (14, -30)))
    prop("foam", -44, -36, 84, 58, b)

    # ================================================================ 2 · Pasillo del colegio / School corridor
    rng = random.Random(3)
    W = 1300
    b = GR(0, 0, W, FL, [(0, "#5a6456", 1), (0.4, "#a8ac94", 1), (1, "#8a9080", 1)]) + F(0, 176, W, 110, "#5a7a70") + GR(0, 176, W, 110, [(0, "#6a8a80", 1), (1, "#486058", 1)]) + F(0, 172, W, 5, "#c8c4a8") + F(0, 177, W, 1, INK)
    cols = ["#4a6a96", "#4a6a96", "#567aa6", "#4a6a96", "#a08040"]
    for g, x0 in enumerate((0, 470, 940)):
        for i in range(7):
            x, c = x0 + i * 37, cols[(i + g) % 5]
            b += B(x, 66, 36, FL - 74, c, 3, 3) + "".join(F(x + 8, y, 20, 2, dk(c, 0.45)) + F(x + 8, y + 2, 20, 1, lt(c, 0.3)) for y in (78, 84, 90, 240, 246, 252)) + F(x + 28, 156, 3, 14, "#c8ccd4") + E(x + 29, 176, 3, 3, "#8a8a94") + F(x + 12, 104, 12, 8, "#d8d4c8") + F(x + 14, 107, 8, 1, INK)
            if rng.random() < 0.5:
                sx, sy, sc = x + rng.randint(6, 16), rng.randint(122, 220), rng.choice(["#d8785a", "#e8c860", "#7ab88a", "#d890b0"])
                b += rng.choice([E(sx + 5, sy + 5, 6, 6, sc) + F(sx + 3, sy + 3, 1.6, 1.6, INK) + F(sx + 7, sy + 3, 1.6, 1.6, INK) + S("M%d,%d q3,3 6,0" % (sx + 2, sy + 7), INK, 1), P("M%d,%d l3,6 7,1 -5,5 1,7 -6,-3 -6,3 1,-7 -5,-5 7,-1 Z" % (sx + 6, sy), sc), F(sx, sy, 14, 9, sc) + F(sx + 2, sy + 3, 10, 1, INK) + F(sx + 2, sy + 6, 7, 1, INK)])
        b += B(x0 - 2, 56, 264, 12, "#8a9080")
    for x, gl in ((290, True), (760, True)):
        b += door(x, 108, 232, "#8a5e44", gl) + B(x + 34, 40, 40, 13, "#e8e4d4") + F(x + 42, 45, 24, 3, INK)
    b += B(424, 84, 0.1, 0.1, INK, o=False) + E(434, 110, 17, 17, INK) + E(434, 110, 15, 15, "#ece6d4") + "".join(F(434 + math.cos(a) * 12 - 0.7, 110 + math.sin(a) * 12 - 0.7, 1.6, 1.6, INK) for a in [i * math.pi / 6 for i in range(12)]) + S("M434,110 v-10 M434,110 l7,4", INK, 1.6)
    b += B(888, 78, 0.1, 0.1, INK, o=False) + B(1210, 72, 84, 96, "#8a6a48") + F(1216, 78, 72, 84, "#b08e60") + "".join("<g transform='rotate(%d %d %d)'>%s</g>" % (rng.randint(-8, 8), x, y, F(x, y, 20, 24, cc) + "".join(F(x + 3, y + k, 13, 1, dk(cc, 0.4)) for k in (6, 10, 14)) + E(x + 10, y + 1, 2, 2, "#c84a4a")) for x, y, cc in ((1220, 84, "#e8e2d0"), (1244, 82, "#d8c080"), (1266, 90, "#a8c0c8"), (1222, 122, "#d8a090"), (1250, 124, "#e8e2d0")))
    for x in range(60, W, 210):
        b += B(x, 4, 110, 10, "#c8ccc0") + F(x + 4, 13, 102, 4, "#fffbe8") + GLOW(x + 55, 22, 130, 60, "#fff8dc", 0.35)
    # Suelo de terrazo encerado, que refleja / Waxed terrazzo floor, reflecting
    b += GR(0, FL, W, 74, [(0, "#4a4e4a", 1), (0.25, "#8a8a7c", 1), (1, "#5e6058", 1)]) + "".join(F(rng.uniform(0, W), rng.uniform(290, 360), rng.choice([1, 2]), 1, rng.choice(["#c8c4b0", "#4a4a44", "#a8786a"])) for _ in range(900))
    for y in (300, 318, 342):
        b += F(0, y, W, 1, "#54564e")
    for x in range(60, W, 210):
        b += GLOW(x + 55, 312, 70, 12, "#fff8dc", 0.45)
    b += "".join(F(x0 + i * 37 + 3, 288, 30, 22, "#5a7aa8", 0.13) for x0 in (0, 470, 940) for i in range(7)) + F(0, FL - 10, W, 10, "#3e4a46") + F(0, FL - 10, W, 1, "#8a9a90") + F(0, FL - 2, W, 3, INK)
    A.layer("s2_mid", W, b)

    # ================================================================ 3 · Pista de atletismo / Running track
    rng = random.Random(4)
    W = 900
    b = GR(0, 0, W, 360, [(0, "#6e7c94", 1), (0.5, "#b0b4bc", 1), (0.75, "#c8c0b8", 1), (1, "#a8a49c", 1)])
    for _ in range(26):
        x, y = rng.uniform(0, W), rng.uniform(34, 130)
        for k in range(5):
            b += E(x + k * 22 - 40, y + (k % 2) * 5, 30, 9, "#d8d8dc", 0.22) + E(x + k * 22 - 40, y + 6 + (k % 2) * 5, 28, 6, "#7e889c", 0.2)
    b += "".join(E(x, 214 + (x * 7) % 9, 40, 26, "#7e8a84") + E(x - 8, 206 + (x * 7) % 9, 22, 14, "#8e9a92") for x in range(0, W + 40, 34))
    # Gradas casi llenas al otro lado / Half-full stands on the far side
    b += P("M120,226 L160,150 H640 L680,226 Z", "#6a6e7a") + "".join(F(160 - k * 5, 152 + k * 9, 480 + k * 10, 3, "#8a8e9a") + "".join(E(168 - k * 5 + i * 13 + rng.uniform(-2, 2), 149 + k * 9, 3, 3.6, rng.choice(["#4e525e", "#5a4e58", "#4a5a5e", "#c8b0a0"])) for i in range(36 + k) if rng.random() < 0.7) for k in range(8)) + P("M140,146 L170,120 H650 L664,146 Z", "#54586a") + "".join(F(x, 126, 4, 100, "#4a4e5a") for x in (170, 330, 490, 632))
    A.layer("s3_far", W, b)
    W = 1200
    b = GR(0, 226, W, 62, [(0, "#6a7e58", 1), (1, "#56683e", 1)]) + "".join(F(rng.uniform(0, W), rng.uniform(228, 286), 1, 3, rng.choice(["#7e9464", "#465834"])) for _ in range(900)) + S("M0,250 H%d" % W, "#d8d8cc", 2) + S("M0,268 H%d" % W, "#d8d8cc", 1)
    for x in range(30, W, 120):
        b += B(x, 118, 5, 112, "#5a626a") + E(x + 2.5, 116, 4, 3, "#8a929a")
    b += "".join(S("M%d,228 l112,-104 M%d,228 l-112,-104" % (x, x), "#7a828a", 1, 0.55) for x in range(-100, W + 120, 14)) + F(0, 121, W, 2, "#8a929a") + F(0, 226, W, 2, "#5a626a")
    b += B(420, 60, 7, 230, "#5a626a") + B(394, 40, 62, 22, "#8a929a") + "".join(E(404 + i * 14, 51, 5, 6, "#fff8dc") for i in range(4)) + B(860, 236, 96, 7, "#8a6a4a") + B(868, 243, 5, 44, "#4a4a54") + B(942, 243, 5, 44, "#4a4a54") + V("M880,236 q-2,-18 10,-18 h20 q10,2 8,18 Z", "#a84a4a", 3, 2) + V("M926,236 v-14 h8 v14 Z", "#6aa0c0", 1, 1)
    for x in (560, 640, 720):
        b += S("M%d,288 v-34 h44 v34" % x, "#d8d4d0", 4) + F(x, 252, 44, 6, "#c85a4a") + F(x + 14, 252, 14, 6, "#e8e4e0")
    b += GR(0, FL, W, 74, [(0, "#8a4a3a", 1), (0.3, "#b0664c", 1), (1, "#8e4e3c", 1)]) + "".join(F(rng.uniform(0, W), rng.uniform(288, 360), 2, 1, rng.choice(["#c87e62", "#7a3e30"])) for _ in range(1400)) + F(0, 287, W, 2, "#e8e0d8") + F(0, 299, W, 2, "#e8e0d8") + F(0, 317, W, 3, "#e8e0d8") + F(0, 345, W, 4, "#e8e0d8")
    A.layer("s3_mid", W, b, "clear")

    # ================================================================ 4 · Dormitorio de adolescente / Teenager's bedroom
    rng = random.Random(5)
    W = 900
    b = paper(W, "#4a4a5e", "none", rng)
    # La ventana va en hueco: el cielo lo pinta el juego / The window is a hole: the game paints the sky
    b += B(162, 168, 12, 126, "#4e4654") + E(168, 164, 9, 9, "#665c6e")
    def poster(x, y, w, h, c, inner, r=0):
        return "<g transform='rotate(%d %d %d)'>%s</g>" % (r, x, y, F(x, y, w, h, c) + inner + S("M%g,%g h%g v%g h%g Z" % (x, y, w, h, -w), INK, 1.2) + F(x - 3, y - 3, 10, 5, "#c8c4a0", 0.8) + F(x + w - 7, y - 3, 10, 5, "#c8c4a0", 0.8))
    b += poster(110, 44, 70, 92, "#221c2c", E(145, 84, 24, 24, "#a83a4a") + P("M125,96 l20,-40 20,40 Z", "#221c2c") + F(122, 118, 46, 5, "#d8d0d8") + F(130, 126, 30, 2, "#8a8494")) + poster(196, 66, 52, 66, "#3a5a6a", P("M196,110 q14,-24 26,-6 q12,-22 26,-4 v32 h-52 Z", "#22343e") + E(232, 82, 7, 7, "#e8dcb8"), 3)
    b += "".join(F(x, y, 16, 18, cc) + F(x + 3, y + 5, 9, 1, INK) + F(x + 3, y + 9, 7, 1, INK) for x, y, cc in ((262, 90, "#d8c870"), (270, 114, "#d89a90"), (258, 136, "#9ac0c8")))
    b += B(300, 40, 156, 136, "#8a8696") + B(290, 180, 176, 9, "#8a8696")
    b += curtain(276, 26, 44, 176, "#4a3e54") + curtain(438, 26, 44, 176, "#4a3e54", False) + B(262, 20, 234, 7, "#3e3844")
    # Escritorio, ordenador, guitarra, ropa por el suelo / Desk, computer, guitar, clothes on the floor
    b += B(520, 206, 170, 9, "#6e5a50") + B(530, 215, 8, 80, "#56443c") + B(672, 215, 8, 80, "#56443c") + B(560, 142, 84, 56, "#26222e") + F(566, 148, 72, 44, "#6a9ab0") + "".join(F(572, 154 + i * 6, rng.randint(20, 54), 2, "#c8e4ec", 0.8) for i in range(6)) + B(594, 198, 16, 8, "#26222e") + B(556, 202, 60, 4, "#3a3444") + V("M656,206 v-20 h14 v20 Z", "#a86a4a", 2, 1) + S("M670,190 q8,4 0,12", "#a86a4a", 2) + GLOW(602, 174, 110, 80, "#8ac8e0", 0.28)
    b += books(700, 90, 90, rng) + B(696, 90, 100, 7, "#6e5a50") + V("M742,90 v-20 l14,-4 v24 Z", "#c8a050", 2, 1)
    b += S("M760,276 L790,150", "#7a5a40", 7) + V("M746,292 q-22,-16 -6,-38 q6,-10 0,-20 q16,-18 34,-4 q6,12 0,22 q14,26 -28,40 Z", "#a0603a", 4, 3) + E(760, 254, 8, 8, INK) + S("M756,280 L788,150", "#e8e0d0", 1) + B(784, 138, 14, 18, "#4a3428")
    b += skirting(W, "#3e3a4a") + boards(W, "#5a4a4a", rng) + V("M560,318 q10,-14 34,-8 q22,-8 30,6 q-6,12 -30,8 q-28,6 -34,-6 Z", "#4a5a78", 4, 3) + V("M210,326 q14,-10 32,-4 q12,8 -2,12 q-26,4 -30,-8 Z", "#7a4a50", 3, 2)
    A.layer("s4_mid", W, b, "hole:300,40,156,136,8")

    # ================================================================ 5 · Ciudad bajo la lluvia / City in the rain
    rng = random.Random(6)
    W = 1000
    b = GR(0, 0, W, 360, [(0, "#2c3446", 1), (0.5, "#4e586e", 1), (0.8, "#7a7e8a", 1), (1, "#5a5e6a", 1)])
    for lay, (c, base, hm) in enumerate((("#4a546a", 250, 150), ("#3c4458", 262, 190), ("#30364a", 276, 170))):
        x = -20
        while x < W:
            w, h = rng.randint(44, 90), rng.randint(int(hm * 0.5), hm)
            b += F(x, base - h, w, h + 60, c) + F(x, base - h, 2, h, lt(c, 0.12)) + F(x + w - 4, base - h, 4, h, dk(c, 0.2))
            if rng.random() < 0.4:
                b += F(x + w * 0.4, base - h - 16, 3, 16, c) + F(x + w * 0.2, base - h - 7, w * 0.3, 7, c)
            for wy in range(int(base - h + 8), base, 10):
                for wx in range(int(x + 6), int(x + w - 8), 9):
                    r = rng.random()
                    b += F(wx, wy, 4, 5, "#e8c880" if r < 0.12 else "#a8b8c8" if r < 0.18 else dk(c, 0.18), 0.5 + 0.18 * lay)
            x += w + rng.randint(-4, 10)
        b += GR(0, base - 90, W, 100, [(0, "#8a90a0", 0), (1, "#8a90a0", 0.35)])
    A.layer("s5_far", W, b)
    W = 1500
    b = ""
    shops = [("#5a4a4a", "#e8c080", "CAFE"), ("#44505e", "#a8c8d8", ""), ("#4e5a4e", "#e8d8a0", ""), ("#5a4a5e", "#d8a0b8", ""), ("#4a4a58", "#c8d0a0", "")]
    x = 0
    for i, (c, li, nm) in enumerate(shops):
        w = 300
        b += B(x, -10, w, FL + 14, c, 5, 3)
        for yy in range(0, 78, 11):
            for xx in range(x - (yy // 11 % 2) * 12, x + w, 24):
                b += F(max(x, xx), yy, 23, 10, rng.choice([lt(c, 0.06), dk(c, 0.08), c])) + F(max(x, xx), yy + 9, 23, 1, dk(c, 0.3))
        for k in range(3):
            lit = rng.random() < 0.45
            b += B(x + 26 + k * 92, 8, 50, 52, "#7a7478") + GR(x + 30 + k * 92, 12, 42, 44, [(0, "#e8c890" if lit else "#2a3040", 1), (1, "#c89a60" if lit else "#3a4456", 1)]) + F(x + 50 + k * 92, 12, 2, 44, "#7a7478") + (P("M%d,56 v-22 q8,-10 16,0 v22 Z" % (x + 34 + k * 92), "#6a4a3a", 0.8) if lit and k == 1 else "")
        b += B(x + 6, 80, w - 12, 26, dk(c, 0.25)) + "".join(F(x + 40 + q * 18, 88, 10, 9, lt(li, 0.2)) for q in range(rng.randint(5, 11)))
        # Toldo a rayas / Striped awning
        b += clip("M%d,106 H%d l12,30 H%d Z" % (x + 8, x + w - 8, x - 4), "".join(F(xx, 106, 14, 32, "#d8d0c8" if (xx - x) // 14 % 2 else mix(li, "#7a3a3a", 0.55)) for xx in range(x - 4, x + w + 8, 14)) + GR(x - 4, 106, w + 10, 32, [(0, "#000000", 0.35), (1, "#000000", 0.05)])) + S("M%d,136 H%d" % (x - 4, x + w + 4), INK, 1.4)
        b += B(x + 18, 142, 176, 122, "#4a4244") + GR(x + 24, 148, 164, 110, [(0, lt(li, 0.3), 1), (1, dk(li, 0.25), 1)])
        if i == 0:
            for k in range(3):
                b += E(x + 56 + k * 48, 168, 9, 11, "#4a3a3c") + P("M%d,196 q12,-22 24,0 v20 h-24 Z" % (x + 44 + k * 48), "#4a3a3c") + F(x + 34 + k * 48, 214, 40, 4, "#6a4a34") + F(x + 52 + k * 48, 218, 4, 40, "#6a4a34")
            b += E(x + 80, 170, 9, 11, "#5a4648") + P("M%d,198 q12,-22 24,0 v18 h-24 Z" % (x + 68), "#5a4648")
        elif i == 1:
            b += "".join(B(x + 34 + k * 38, 206 - (k % 2) * 12, 30, 50 + (k % 2) * 12, cc) for k, cc in enumerate(("#8a5a5a", "#5a7a8a", "#a89060", "#6a5a7a")))
        elif i == 2:
            b += "".join(E(x + 40 + k * 21, 236 - (k * 7) % 14, 11, 13, rng.choice(["#c86a6a", "#e8b050", "#a86a9a", "#6a9a5a"])) + S("M%d,250 v12" % (x + 40 + k * 21), "#4a6a3a", 2) for k in range(7))
        else:
            b += "".join(V("M%d,176 q-10,34 -6,80 h32 q4,-46 -6,-80 Z" % (x + 44 + k * 52), cc, 3, 2) + E(x + 54 + k * 52, 166, 7, 9, "#c8b8a8") for k, cc in enumerate(("#6a4a5a", "#4a5a6a", "#8a7a5a")))
        b += F(x + 104, 148, 3, 110, "#4a4244") + S("M%d,226 l34,-60 M%d,232 l34,-60" % (x + 34, x + 46), "#ffffff", 3, 0.3) + GLOW(x + 106, 210, 130, 90, li, 0.28)
        b += door(x + 214, 60, 146, dk(c, 0.2), True)
        x += w
    b += B(0, FL - 12, W, 14, "#4a4a54") + GR(0, FL, W, 74, [(0, "#2a2e3a", 1), (0.25, "#4a5060", 1), (1, "#343a48", 1)])
    for i, (c, li, nm) in enumerate(shops):       # el brillo de los escaparates en el suelo mojado / the shop windows' glow on the wet ground
        b += GLOW(i * 300 + 106, 306, 110, 34, li, 0.5) + "".join(F(i * 300 + 40 + rng.uniform(0, 140), 290 + rng.uniform(0, 50), rng.uniform(8, 30), 1, lt(li, 0.4), 0.5) for _ in range(26))
    b += "".join(S("M%d,287 L%d,360" % (xx, xx - 26), "#262a36", 1, 0.8) for xx in range(0, W, 46)) + F(0, 308, W, 1, "#262a36") + F(0, 334, W, 4, "#6a707e") + F(0, 338, W, 1, INK) + "".join(E(rng.uniform(0, W), rng.uniform(294, 330), rng.uniform(16, 44), 3, "#8a96aa", 0.3) for _ in range(26)) + F(0, FL - 1, W, 2, INK)
    A.layer("s5_mid", W, b)

    # ================================================================ 6 · Oficina / Office
    rng = random.Random(7)
    W = 1300
    b = GR(0, 0, W, FL, [(0, "#4e5660", 1), (0.5, "#8a929a", 1), (1, "#707a82", 1)])
    for x in range(0, W, 86):
        b += F(x, 0, 1, 40, "#5e666e") + F(x + 43, 0, 1, 40, "#5e666e")
    b += F(0, 40, W, 2, "#5e666e") + F(0, 20, W, 1, "#5e666e")
    for x in range(20, W, 172):
        b += B(x, 6, 112, 12, "#c8d0d0") + F(x + 5, 16, 102, 4, "#f4fff8") + GLOW(x + 56, 26, 130, 64, "#e4fff4", 0.32)
    for x in range(0, W, 260):
        sk = "".join(F(x + 20 + q * 17, 128 - (q * 31) % 50, 16, 80, "#6e7a8c") + "".join(F(x + 23 + q * 17 + (k % 3) * 4, 134 - (q * 31) % 50 + k * 5, 2, 2, "#a8b4c0") for k in range(9)) for q in range(12))
        b += window(x + 22, 52, 196, 92, [(0, "#8a98ac", 1), (1, "#b8bcc4", 1)], "#a8b0b4", sk, (4, 1)) + "".join(F(x + 22, 52 + k * 5, 196, 1, "#d8e0e0", 0.8) for k in range(7))
    for x in range(0, W, 260):           # cubículos / cubicles
        b += B(x + 4, 172, 252, 116, "#7e8a8e", 4, 3, "".join(F(x + 4, y, 252, 1, "#727e82") for y in range(174, 288, 3))) + B(x, 166, 260, 8, "#a8b2b4") + B(x - 4, 166, 9, 122, "#98a2a6")
        b += "".join("<g transform='rotate(%d %d %d)'>%s</g>" % (rng.randint(-7, 7), xx, yy, F(xx, yy, 13, 13, cc) + F(xx + 2, yy + 4, 8, 1, INK) + F(xx + 2, yy + 7, 6, 1, INK)) for xx, yy, cc in ((x + 24, 184, "#e8d870"), (x + 42, 188, "#e8a8a0"), (x + 30, 204, "#a8d0e0"), (x + 220, 186, "#e8d870")))
        b += B(x + 60, 232, 176, 8, "#c0b8a8") + B(x + 190, 240, 40, 48, "#8a8e94") + B(x + 194, 244, 32, 18, "#9a9ea4") + B(x + 194, 266, 32, 18, "#9a9ea4") + F(x + 205, 252, 10, 2, INK) + F(x + 205, 274, 10, 2, INK) + B(x + 68, 240, 6, 48, "#6a6e74")
        b += B(x + 96, 182, 62, 42, "#24222c") + GR(x + 101, 187, 52, 32, [(0, "#a8d8d8", 1), (1, "#6aa0b0", 1)]) + "".join(F(x + 105, 191 + q * 5, rng.randint(14, 42), 2, "#2a5a6a", 0.7) for q in range(5)) + B(x + 121, 224, 12, 8, "#24222c") + B(x + 98, 229, 50, 4, "#3a3844") + GLOW(x + 127, 204, 74, 54, "#b8f0f0", 0.26)
        b += V("M%d,232 v-14 h12 v14 Z" % (x + 168), rng.choice(["#a85a4a", "#5a7a9a", "#d8d4c8"]), 2, 1) + "".join(F(x + 188, 230 - q * 2, 32 - q % 3 * 2, 2, "#e8e4d8" if q % 2 else "#c8c4b8") for q in range(rng.randint(4, 12))) + S("M%d,232 q-6,-24 -14,-30 M%d,232 q0,-26 4,-36 M%d,232 q6,-20 14,-26" % (x + 78, x + 78, x + 78), "#4e6a44", 3) + V("M%d,232 l2,-10 h12 l2,10 Z" % (x + 70), "#a8705a", 1, 1)
    b += GR(0, FL, W, 74, [(0, "#3a4048", 1), (0.3, "#626a72", 1), (1, "#454c54", 1)]) + "".join(F(rng.uniform(0, W), rng.uniform(288, 360), 2, 1, rng.choice(["#747c84", "#3e444c"])) for _ in range(1600)) + F(0, FL - 1, W, 2, INK) + "".join(GLOW(x + 56, 318, 90, 12, "#e4fff4", 0.2) for x in range(20, W, 172))
    A.layer("s6_mid", W, b)

    # ================================================================ 7 · Cocina, su cumpleaños / Kitchen, his birthday
    rng = random.Random(8)
    W = 1240
    b = paper(W, "#7a6654", "stripes", rng)
    b += B(0, 34, 250, 84, "#8a6a50") + "".join(B(6 + i * 62, 40, 56, 72, "#96755a", -2, -2) + E(54 + i * 62, 80, 2.4, 2.4, "#d8b060") for i in range(4)) + F(0, 118, 250, 3, INK)
    for y in range(124, 196, 12):
        for x in range(0, 250, 12):
            b += F(x, y, 11, 11, rng.choice(["#c8c0ac", "#d0c8b6", "#beb49e"])) + (P("M%d,%d l4,4 -4,4 -4,-4 Z" % (x + 5, y + 1), "#8a9a8a") if (x // 12 + y // 12) % 5 == 0 else "")
    b += B(0, 196, 256, 10, "#a89c8a") + B(0, 206, 250, 84, "#8a6a50") + "".join(B(6 + i * 62, 212, 56, 68, "#96755a", -2, -2) + E(54 + i * 62, 224, 2.4, 2.4, "#d8b060") for i in range(4))
    b += V("M30,196 q-2,-22 8,-24 h24 q10,2 8,24 Z", "#a8504a", 3, 2) + S("M36,172 q14,-16 28,0", INK, 2) + "".join(E(110 + i * 5, 192 - i * 5, 16, 3, "#dcd8cc" if i % 2 else "#c0bcb0") for i in range(4)) + S("M196,196 v-30 q0,-10 14,-10 v8", "#9aa0a8", 4) + B(150, 176, 30, 20, "#8a8e94")
    # Nevera con un solo imán / Fridge with a single magnet
    b += B(262, 78, 84, 212, "#c4c6c2", 5, 4) + F(262, 146, 84, 2, INK) + B(334, 100, 5, 34, "#8a8e92") + B(334, 160, 5, 50, "#8a8e92") + F(284, 170, 22, 26, "#e8e2d0") + "".join(F(287, 175 + k * 4, 14, 1, "#8a8478") for k in range(5)) + E(295, 169, 3, 3, "#c84a4a")
    night = [(0, "#141a34", 1), (1, "#2e3456", 1)]
    b += window(420, 62, 120, 96, night, "#a08a70", E(506, 84, 10, 10, "#e8e4cc") + E(510, 82, 9, 9, "#1a203c") + "".join(F(rng.uniform(420, 540), rng.uniform(62, 120), 1.4, 1.4, "#d8dcf0") for _ in range(24)) + "".join(F(420 + q * 18, 136 - (q * 13) % 20, 16, 40, "#0e1228") + F(425 + q * 18, 142 - (q * 13) % 20, 3, 3, "#e8c070") for q in range(7))) + curtain(400, 46, 34, 130, "#a87a5a") + curtain(526, 46, 34, 130, "#a87a5a", False) + B(392, 40, 176, 7, "#5e4434")
    # Banderines a medio caer / Half-fallen bunting
    pts = [(590, 60), (640, 80), (690, 86), (740, 82), (790, 66), (822, 70), (836, 110), (840, 156)]
    b += S("M" + " L".join("%d,%d" % q for q in pts), "#4a3a34", 1.4) + "".join(P("M%d,%d l16,1 -8,16 Z" % (x - 8, y), cc) for (x, y), cc in zip([(604, 66), (630, 77), (656, 82), (684, 86), (712, 84), (742, 82), (770, 73), (798, 67), (832, 98), (838, 134)], ["#c86a5a", "#d8b060", "#6a9a8a", "#a87a9a"] * 3))
    b += frame(880, 74, 66, 82, "#6a4a34", F(880, 74, 66, 82, "#a8a090") + E(913, 116, 12, 14, "#d0b4a4") + P("M892,156 q20,-30 42,0 Z", "#4a4a5a"))
    b += skirting(W, "#5e4636") + F(0, FL - 14, 346, 16, "#4a3428") + boards(W, "#6e4e3a", rng)
    A.layer("s7_mid", W, b)
    b = B(-104, -78, 208, 9, "#9a6e4c", 3, 3, "".join(S("M-104,%d h208" % y, "#825a3c", 1) for y in (-75, -72))) + B(-94, -69, 9, 69, "#7a5438") + B(85, -69, 9, 69, "#7a5438") + V("M-104,-78 h208 v12 q-10,8 -20,0 q-11,8 -22,0 q-11,8 -22,0 q-11,8 -22,0 q-11,8 -22,0 q-11,8 -22,0 q-11,8 -22,0 q-11,8 -22,0 q-11,8 -22,0 q-6,4 -12,0 Z", "#d8d0c4", 4, 3, 0.25, 0.2, "".join(F(x, -80, 6, 30, "#c89a90", 0.5) for x in range(-104, 104, 18)))
    b += E(0, -80, 32, 5, "#c0bcb4") + E(0, -81, 30, 4, "#e4e0d8") + V("M-24,-82 v-24 q0,-5 6,-5 h36 q6,0 6,5 v24 Z", "#e8d8c4", 5, 3, 0.25, 0.3, F(-30, -98, 60, 5, "#a85a64")) + V("M-24,-104 q0,-8 6,-8 h36 q6,0 6,8 v5 q-4,6 -8,0 q-4,8 -9,0 q-4,6 -8,0 q-5,8 -9,0 q-4,6 -8,0 q-3,4 -6,0 Z", "#b86a74", 3, 2) + F(-2, -126, 4, 15, "#8ab0d0") + "".join(F(-2, y, 4, 2, "#e8e8f0") for y in (-124, -119, -114))
    b += "".join(E(x, -79, 13, 2.6, "#e4e0d8") + V("M%d,-80 l-2,-14 h11 l-2,14 Z" % (x + 18 * (1 if x > 0 else -1) - 3), "#a8c0c8", 1, 1) for x in (-72, 72))
    prop("table", -110, -132, 220, 136, b)
    b = V("M-20,-124 q-4,-6 2,-8 h36 q6,2 2,8 l-4,56 h-32 Z", "#7a5438", 3, 2, 0.32, 0.2, "".join(F(x, -120, 4, 50, "#54382a") for x in (-10, -1, 8))) + B(-22, -70, 44, 8, "#8a6244") + B(-20, -62, 6, 62, "#6a4630") + B(14, -62, 6, 62, "#6a4630") + F(-14, -34, 28, 3, "#54382a")
    prop("chair", -26, -136, 52, 140, b)

    # ================================================================ 8 · Parque, de otoño a invierno / Park, from autumn to winter
    for season in ("a", "w"):
        rng = random.Random(9)
        aut = season == "a"
        W = 1000
        b = GR(0, 0, W, 360, [(0, "#8a8ea0" if aut else "#a4aebc", 1), (0.55, "#d8b89a" if aut else "#ccd2da", 1), (0.8, "#c89a78" if aut else "#dce0e4", 1), (1, "#8a7058" if aut else "#c0c8d0", 1)])
        b += (GLOW(700, 170, 200, 120, "#fff0c8", 0.7) if aut else GLOW(700, 130, 180, 100, "#ffffff", 0.5))
        for lay, k in enumerate((0.75, 0.5, 0.25)):
            c = mix("#5a4a44" if aut else "#6a7280", "#d8b89a" if aut else "#d4dae2", k)
            rr = random.Random(20 + lay)
            lv = [mix(q, "#d8b89a", k * 0.8) for q in ("#b86a3a", "#d89848", "#a84a34", "#c8803a")] if aut else None
            x = rr.uniform(-20, 60)
            while x < W:
                b += tree(x, 262 + lay * 6, rr.uniform(170, 230), c, rr, lv, 8 + lay * 3)
                x += rr.uniform(70, 120)
            b += GR(0, 180 + lay * 12, W, 100, [(0, "#e8d0b4" if aut else "#e4e8ee", 0), (1, "#e8d0b4" if aut else "#e4e8ee", 0.5)])
        A.layer("s8%s_far" % season, W, b)
        rng = random.Random(10)
        W = 1500
        b = ""
        g = "#8a7a4a" if aut else "#dfe5ec"
        b += "<path d='M0,262 " + " ".join("q%d,%d 60,0" % (30, -(6 + (i * 7) % 9)) for i in range(25)) + " V300 H0 Z' fill='%s'/>" % g
        b += GR(0, 262, W, 30, [(0, g, 1), (1, dk(g, 0.22), 1)])
        for i, x in enumerate((90, 470, 860, 1240)):
            b += tree(x, 280, 300, "#4a3a36" if aut else "#4e4a54", random.Random(40 + i), ["#c8702e", "#e0a040", "#a8442c", "#d88838", "#8a3a2a"] if aut else None, 22, 0.95)
            if not aut:
                b += "".join(E(x + q * 5 - 12, 278 + (q % 2) * 2, 9, 4, "#eef2f6") for q in range(6))
        for x in (300, 1060):       # farolas / lamp posts
            b += B(x, 96, 6, 190, "#3a3a44") + B(x - 6, 276, 18, 10, "#3a3a44") + V("M%d,96 l-7,-26 h28 l-7,26 Z" % (x - 4), "#e8d8a0", 3, 2) + B(x - 12, 64, 30, 7, "#3a3a44") + GLOW(x + 3, 82, 70, 60, "#ffe8a8", 0.4) + ("" if aut else E(x + 3, 63, 15, 4, "#f4f6fa"))
        for x in (640, 1380):       # papelera y valla / bin and fence
            b += V("M%d,286 l-4,-40 h32 l-4,40 Z" % x, "#4a5a4a", 3, 2, 0.3, 0.2, "".join(F(x + q * 5, 246, 1, 40, "#2e3a2e") for q in range(6)))
        b += "".join(B(x, 236, 5, 52, "#4a4244") for x in range(140, 440, 30)) + "".join(B(x, 236, 5, 52, "#4a4244") for x in range(900, 1200, 30)) + S("M140,248 H415 M900,248 H1175 M140,270 H415 M900,270 H1175", "#4a4244", 3)
        p1 = "#a08a72" if aut else "#ccd4de"
        b += GR(0, FL, W, 74, [(0, dk(p1, 0.4), 1), (0.3, p1, 1), (1, dk(p1, 0.28), 1)])
        if aut:
            for _ in range(1500):
                y = rng.uniform(270, 356)
                b += P("M%.0f,%.0f l3,-2 3,2 -3,1 Z" % (rng.uniform(0, W), y), rng.choice(["#c8702e", "#e0a040", "#a8442c", "#8a3a2a", "#7a5a3a"]), 0.9)
        else:
            for _ in range(500):
                b += E(rng.uniform(0, W), rng.uniform(290, 356), rng.uniform(6, 26), 1.6, rng.choice(["#eef2f6", "#b4bece"]), 0.7)
        b += F(0, FL - 1, W, 1, dk(p1, 0.5), 0.6)
        A.layer("s8%s_mid" % season, W, b, "clear")
    # ================================================================ 9 · Cementerio / Cemetery
    rng = random.Random(11)
    W = 1000
    b = GR(0, 0, W, 360, [(0, "#2e323e", 1), (0.45, "#565c68", 1), (0.75, "#8a8e94", 1), (1, "#5a5e62", 1)])
    for _ in range(30):
        x, y = rng.uniform(0, W), rng.uniform(20, 150)
        b += "".join(E(x + k * 28, y + (k % 2) * 6, 40, 12, "#3e4450", 0.25) for k in range(5))
    b += "".join(E(x, 270, 130, 50 + (x * 3) % 26, "#626870") for x in range(0, W + 100, 170))
    b += P("M610,236 v-60 h18 v-26 l12,-34 12,34 v26 h52 v60 Z", "#50555f") + S("M640,116 v-14 M635,107 h10", "#50555f", 2) + "".join(P("M%d,220 v-16 q5,-8 10,0 v16 Z" % x, "#8a8a80") for x in (662, 682)) + E(640, 164, 5, 5, "#8a8a80")
    for i, x in enumerate(range(20, W, 90)):
        b += tree(x, 262, 150 + (i * 37) % 60, "#565b66", random.Random(60 + i), None, 7)
    b += GR(0, 170, W, 110, [(0, "#9a9ea4", 0), (1, "#9a9ea4", 0.55)])
    A.layer("s9_far", W, b, "opaque", 0, 360)
    W = 1900
    b = GR(0, 250, W, 42, [(0, "#4a5450", 1), (1, "#39423e", 1)])
    # Verja de hierro / Iron railings
    for x in range(0, W, 16):
        b += F(x, 176, 3, 90, "#23232c") + P("M%d,176 l4,-10 4,10 Z" % (x - 2.5), "#23232c")
    b += F(0, 190, W, 3, "#23232c") + F(0, 254, W, 3, "#23232c") + "".join(S("M%d,204 a5,5 0 1 0 0.1,0" % (x + 9), "#23232c", 1.4) for x in range(0, W, 32))
    def stone(x, y, s, kind, c):
        if kind == 1:
            d = "M%g,%g h%g v%g h%g v%g h%g v%g h%g v%g h%g v%g h%g Z" % (x - 6 * s, y, 12 * s, -44 * s, 14 * s, -11 * s, -14 * s, -20 * s, -12 * s, 20 * s, -14 * s, 11 * s, 14 * s)
        elif kind == 2:
            d = "M%g,%g v%g l%g,%g l%g,%g v%g Z" % (x - 14 * s, y, -56 * s, 14 * s, -22 * s, 14 * s, 22 * s, 56 * s)
        else:
            d = "M%g,%g v%g q0,%g %g,%g q%g,0 %g,%g v%g Z" % (x - 20 * s, y, -46 * s, -22 * s, 20 * s, -22 * s, 20 * s, 20 * s, 22 * s, 46 * s)
        moss = "".join(E(x + rng.uniform(-18, 18) * s, y - rng.uniform(0, 18) * s, 6 * s, 3 * s, "#5e6e4e", 0.8) for _ in range(6)) + S("M%g,%g l%g,%g l%g,%g" % (x + 6 * s, y - 60 * s, -5 * s, 14 * s, 4 * s, 12 * s), dk(c, 0.4), 1)
        t = "".join(F(x - 10 * s, y - (40 - q * 7) * s, (20 - q * 4) * s, 1.6, dk(c, 0.4)) for q in range(3)) if kind != 1 else ""
        return V(d, c, 4 * s, 3 * s, 0.34, 0.25, moss + t) + S(d, INK, 1.2) + "".join(S("M%g,%g l-2,-7 M%g,%g l3,-6" % (x + q, y + 2, x + q + 3, y + 2), "#5a6a52", 1) for q in range(int(-22 * s), int(24 * s), 7))
    for x, s, k in ((300, 0.8, 0), (370, 0.9, 1), (450, 0.8, 2), (548, 0.95, 0), (640, 0.8, 1), (722, 0.85, 0), (812, 0.9, 2), (900, 0.8, 0), (1180, 0.85, 1), (1262, 0.8, 0), (1700, 0.9, 0), (1780, 0.85, 1), (1850, 0.8, 2)):
        b += stone(x, 284, s, k, rng.choice(["#767c84", "#6a7078", "#82868a"]))
    # Ángel de piedra que se tapa la cara / A stone angel covering its face
    b += B(66, 246, 56, 42, "#767c84") + V("M94,246 q-26,-10 -22,-56 q4,-26 22,-28 q18,2 22,28 q4,46 -22,56 Z", "#8a9098", 4, 3) + E(94, 154, 11, 12, "#9aa0a8") + V("M84,160 q10,8 20,0 l4,14 h-28 Z", "#8a9098", 2, 2) + V("M76,176 q-34,-34 -30,-62 q22,20 36,52 Z", "#7e848c", 3, 3) + V("M112,176 q34,-34 30,-62 q-22,20 -36,52 Z", "#7e848c", 3, 3)
    b += tree(1000, 288, 330, "#2e2a30", random.Random(77), None, 26, 1.05)
    b += GR(0, FL, W, 74, [(0, "#262c2a", 1), (0.35, "#46504a", 1), (1, "#2e3633", 1)]) + "".join(S("M%.0f,%.0f l%d,-%d" % (rng.uniform(0, W), rng.uniform(290, 360), rng.randint(-2, 2), rng.randint(3, 7)), rng.choice(["#5a6a58", "#36403a", "#6a705a"]), 1) for _ in range(2400)) + P("M0,296 H%d V322 H0 Z" % W, "#4e4a46", 0.6) + "".join(E(rng.uniform(0, W), rng.uniform(298, 320), rng.uniform(12, 34), 2.4, "#7a8490", 0.4) for _ in range(40))
    A.layer("s9_mid", W, b, "clear", 0, 360)
    # Niebla con árboles: lo único que se ve hasta que cae / Fog with trees: all you see until he falls
    W = 1000
    b = GR(0, 0, W, 360, [(0, "#4a505c", 1), (0.35, "#767c86", 1), (0.7, "#9a9ea6", 1), (1, "#8a8e94", 1)])
    for lay, (c, n, w) in enumerate((("#8a8f99", 9, 7), ("#747a85", 7, 11), ("#5a606c", 4, 17))):
        rr = random.Random(130 + lay)
        for i in range(n):
            b += tree((i + 0.5) * W / n + rr.uniform(-22, 22), 280 + lay * 14, 210 + lay * 60 + rr.uniform(-20, 20), c, rr, None, w)
        b += GR(0, 60, W, 300, [(0, "#a0a5ad", 0), (1, "#a0a5ad", 0.55 - lay * 0.1)])
    A.layer("s9_fog", W, b, "opaque", 0, 360)
    b = V("M-16,-78 h32 v28 h-32 Z", "#d4d6da", 3, 2, 0.28, 0.3, F(-12, -72, 24, 1, "#a8acb4") + F(-12, -58, 24, 1, "#a8acb4")) + S("M-16,-78 h32 v28 h-32 Z", INK, 1.2) + V("M-19,-42 h38 l3,7 h-44 Z", "#d4d6da", 3, 1) + S("M-14,-50 L-17,0 M14,-50 L17,0 M-14,-35 L12,0 M14,-35 L-12,0", "#5a5e68", 2.4)
    prop("folding", -24, -82, 48, 86, b)
    b = S("M-20,0 L-3,-104 M20,0 L3,-104 M0,-100 L0,-6", "#5a4030", 4) + B(-32, -118, 64, 78, "#8a6a3c", 4, 3) + F(-26, -112, 52, 66, "#9aa2ac") + GR(-26, -112, 52, 66, [(0, "#b8c0c8", 0.7), (1, "#6a7280", 0.7)]) + S("M-26,-112 h52 v66 h-52 Z", INK, 1)
    prop("easel", -36, -122, 72, 126, b)
    b = P("M10,-120 L36,-94 V-80 L-4,-120 Z", "#1a161e") + S("M10,-120 L36,-94", "#3a3440", 1)
    prop("ribbon", -8, -124, 48, 48, b)
    b = S("M0,-40 L-16,0 M0,-40 L16,0", "#4a3a34", 3)
    rr = random.Random(5)
    for i in range(46):
        a = rr.uniform(0, math.tau)
        r = 24 + rr.uniform(-6, 6)
        b += "<g transform='rotate(%d %.1f %.1f)'>%s</g>" % (math.degrees(a), math.cos(a) * r, -54 + math.sin(a) * r, P("M%.1f,%.1f q5,-5 10,0 q-5,5 -10,0 Z" % (math.cos(a) * r - 5, -54 + math.sin(a) * r), rr.choice(["#46583c", "#5a6a48", "#364830"])))
    for i in range(11):
        a = i * math.tau / 11
        cc = ("#a86a70", "#c8b89a", "#8a5a72")[i % 3]
        x, y = math.cos(a) * 24, -54 + math.sin(a) * 24
        b += "".join(E(x + math.cos(q) * 3, y + math.sin(q) * 3, 2.8, 2.8, cc) for q in (0, 1.26, 2.5, 3.8, 5.0)) + E(x, y, 1.8, 1.8, "#d8b060")
    b += V("M-6,-30 l-10,26 6,-3 3,6 8,-28 8,28 3,-6 6,3 -10,-26 Z", "#5a3a52", 2, 2)
    prop("wreath", -40, -92, 80, 96, b)
    b = V("M-46,0 v-92 q0,-44 46,-46 q46,2 46,46 v92 Z", "#8e949c", 7, 5, 0.34, 0.3, S("M-36,0 v-90 q0,-34 36,-36 q36,2 36,36 v90", "#767c84", 2) + S("M30,-104 l-8,20 6,14 -5,16", "#5e646c", 1.4) + "".join(E(x, y, 8, 4, "#5e6e4e", 0.8) for x, y in ((-40, -4), (-30, -10), (38, -6), (26, -2)))) + S("M-46,0 v-92 q0,-44 46,-46 q46,2 46,46 v92 Z", INK, 1.4) + B(-54, -10, 108, 12, "#7a8088", 4, 3)
    # KROKER tallado / carved KROKER
    glyph = {"K": ["1001", "1010", "1100", "1100", "1010", "1001"], "R": ["1110", "1001", "1001", "1110", "1010", "1001"], "O": ["0110", "1001", "1001", "1001", "1001", "0110"], "E": ["1111", "1000", "1110", "1000", "1000", "1111"]}
    for i, ch in enumerate("KROKER"):
        for r, row in enumerate(glyph[ch]):
            for q, v in enumerate(row):
                if v == "1":
                    b += F(-29 + i * 10 + q * 2, -84 + r * 2, 2, 2, "#3e4248") + F(-29 + i * 10 + q * 2, -82 + r * 2, 2, 0.8, "#b4bac2", 0.6)
    b += F(-20, -64, 40, 1.6, "#5e646c") + F(-14, -56, 28, 1.6, "#5e646c") + S("M0,-112 v14 M-5,-107 h10", "#5e646c", 2)
    prop("headstone", -58, -142, 116, 146, b)
    b = P("M-100,-16 Q-60,-26 0,-26 Q64,-26 100,-14 L92,30 H-92 Z", "#4a3c32") + "".join(E(rr.uniform(-94, 94), rr.uniform(-22, -14), rr.uniform(4, 9), 3, rr.choice(["#5e4c3e", "#3a2e28", "#6e5a48"])) for _ in range(44)) + P("M-84,-10 Q0,-24 84,-8 L78,30 H-78 Z", "#0a080c") + "".join(S("M%d,-14 q%d,8 0,18" % (x, rr.randint(-4, 4)), "#2a2220", 2) for x in range(-70, 78, 9))
    prop("pit", -106, -30, 212, 60, b)
    b = P("M-104,-2 Q-92,-10 -84,-4 Q-50,8 0,8 Q54,8 84,-2 Q94,-8 104,0 V60 H-104 Z", "#46504a") + P("M-90,-6 Q-84,-8 -78,-3 Q-40,8 0,8 Q50,8 78,-1 Q86,-6 92,-4 Q50,18 0,18 Q-50,18 -90,-6 Z", "#5e4e40") + "".join(E(rr.uniform(-80, 80), 8 + rr.uniform(-2, 6), rr.uniform(3, 7), 2.4, rr.choice(["#6e5a48", "#4a3c32"])) for _ in range(30)) + "".join(S("M%d,%d l%d,-%d" % (rr.uniform(-100, 100), rr.uniform(14, 56), rr.randint(-2, 2), rr.randint(4, 8)), rr.choice(["#5a6a58", "#36403a"]), 1) for _ in range(160))
    A.ART["pit_front"] = (-104, -12, 208, 72, b, "clear")
    b = V("M-60,0 Q-50,-30 -20,-36 Q4,-46 26,-28 Q52,-20 64,0 Z", "#5a4a3c", 5, 4, 0.35, 0.2, "".join(E(rr.uniform(-54, 56), rr.uniform(-34, -2), rr.uniform(3, 8), 3, rr.choice(["#6e5a48", "#463a30", "#7e6a54"])) for _ in range(60))) + S("M22,-30 L34,-104", "#8a6446", 4) + S("M23,-30 L35,-104", "#b08860", 1) + S("M28,-104 h13", "#4a3a30", 4) + V("M12,-40 l18,3 -4,28 q-8,8 -14,-2 Z", "#8e949c", 2, 2)
    prop("mound", -64, -112, 132, 116, b)
    b = B(-4, -26, 9, 26, "#e0dccc", 2, 1, S("M-2,-26 v8 M3,-26 v13", "#f8f4e8", 1.6)) + E(0.5, 0, 9, 3, "#8a8474")
    prop("candle", -10, -28, 21, 32, b)
    # Primer término desenfocado: siluetas de ramas y verja / Blurred foreground: silhouettes of branches and railings
    b = tree(120, 372, 420, "#0e0c12", random.Random(91), None, 30, 1.1) + tree(980, 372, 400, "#0e0c12", random.Random(92), None, 26, 1.0)
    A.layer("near_trees", 1400, b, "clear", 0, 360)
    return dict(B=B, boards=boards, skirting=skirting, paper=paper, window=window, curtain=curtain, door=door, frame=frame, portrait=portrait, books=books, lamp=lamp, shaft=shaft, tree=tree, prop=prop)
