"""Decorados de los finales de cada amigo. Los llama tools/ending_art.py, con las piezas de
tools/ending_sets.py. Suelo en y = 286 y pies en y = 304; de cerca solo se ve de y = 50 a y = 230.
Sets for each friend's ending. Called by tools/ending_art.py, with the pieces from
tools/ending_sets.py. Floor at y = 286 and feet at y = 304; up close only y = 50 to y = 230 shows.
"""
import math
import random

FL = 286


def build(A, K):
    F, P, S, E, V, GR, GLOW, clip, mix, dk, lt, INK = A.F, A.P, A.S, A.E, A.V, A.GR, A.GLOW, A.clip, A.mix, A.dk, A.lt, A.INK
    B, boards, skirting, paper, window, curtain, door, frame, portrait, books, lamp, shaft, tree, prop = (K[k] for k in "B boards skirting paper window curtain door frame portrait books lamp shaft tree prop".split())

    def bricks(x, y, w, h, c, rng, bw=22, bh=10):
        """Ladrillo visto, con juntas y piezas de distinto tono / Bare brick, with joints and uneven tones"""
        b = F(x, y, w, h, dk(c, 0.45))
        for j, yy in enumerate(range(int(y), int(y + h), bh)):
            for xx in range(int(x) - (j % 2) * bw // 2, int(x + w), bw):
                a, z = max(x, xx + 0.8), min(x + w, xx + bw - 0.8)
                if z > a:
                    q = rng.choice([c, lt(c, 0.05), dk(c, 0.09), lt(c, 0.09), dk(c, 0.16)])
                    b += F(a, yy + 0.8, z - a, bh - 1.4, q) + F(a, yy + 0.8, z - a, 1, lt(q, 0.14))
        return b

    def bubble(txt, x, y, s, c, edge, shine="#ffffff"):
        """Letras de grafiti hinchadas / Puffy graffiti letters"""
        G = {"K": "M0,0 h10 v11 l9,-11 h12 l-12,14 l13,18 h-13 l-9,-13 v13 h-10 Z", "R": "M0,0 h17 q12,1 11,11 q0,6 -6,9 l8,12 h-12 l-6,-11 h-2 v11 h-10 Z M10,8 v6 h5 q3,0 3,-3 q0,-3 -3,-3 Z",
             "O": "M15,-1 q16,1 15,17 q0,16 -16,17 q-15,-1 -14,-17 q0,-16 15,-17 Z M15,9 q-5,0 -5,7 q0,7 5,7 q5,0 5,-7 q0,-7 -5,-7 Z", "S": "M27,2 l-3,9 q-7,-4 -11,-2 q-2,2 3,3 q13,3 12,11 q-2,12 -17,10 q-7,0 -11,-4 l4,-8 q7,5 11,3 q3,-2 -3,-4 q-12,-3 -11,-11 q2,-11 15,-10 q6,0 11,3 Z",
             "T": "M0,0 h29 v9 h-9 v23 h-11 v-23 h-9 Z", "L": "M0,0 h10 v22 h15 v10 h-25 Z", "E": "M0,0 h25 v9 h-15 v4 h12 v8 h-12 v3 h16 v8 h-26 Z"}
        o = ""
        for i, ch in enumerate(txt):
            t = "transform='translate(%g %g) rotate(%d) scale(%g)'" % (x + i * 29 * s, y + (i % 2) * 5 * s, (-6, 5, -3, 7, -5)[i % 5], s)
            o += "<g %s><path d='%s' fill='%s' stroke='%s' stroke-width='7' stroke-linejoin='round'/><path d='%s' fill='%s' fill-rule='evenodd'/><path d='M4,4 h5 M4,4 v7' stroke='%s' stroke-width='2.4' fill='none' stroke-linecap='round'/></g>" % (t, G[ch], edge, edge, G[ch], c, shine)
        return o

    def stars(x, y, w, h, n, rng):
        return "".join(F(rng.uniform(x, x + w), rng.uniform(y, y + h), 1, 1, rng.choice(["#e8ecff", "#a8b0d8"]), rng.uniform(0.3, 0.9)) for _ in range(n))

    stolk(A, K, bricks, bubble, stars)
    ad(A, K, stars)
    lilkey(A, K, bricks, bubble, stars)
    svinho(A, K, bricks, bubble, stars)
    superk(A, K, bricks, stars)
    pinche(A, K, stars)


def stolk(A, K, bricks, bubble, stars):
    F, P, S, E, V, GR, GLOW, clip, mix, dk, lt, INK = A.F, A.P, A.S, A.E, A.V, A.GR, A.GLOW, A.clip, A.mix, A.dk, A.lt, A.INK
    B, boards, window, door, prop = K["B"], K["boards"], K["window"], K["door"], K["prop"]

    # ================================================================ Callejón de noche / Alley at night
    rng = random.Random(21)
    W = 1200
    b = bricks(0, -10, W, FL + 10, "#4a3a48", rng)
    b += GR(0, 0, W, FL, [(0, "#0c0e22", 0.72), (0.5, "#141630", 0.3), (1, "#0a0a18", 0.55)])
    for x in (70, 400, 1010):          # ventanas con reja / barred windows
        lit = x == 400
        b += B(x - 5, 60, 70, 74, "#5a5666") + GR(x, 65, 60, 64, [(0, "#e8b868" if lit else "#1a2038", 1), (1, "#b87a40" if lit else "#262e4a", 1)]) + (P("M%d,129 v-26 q-2,-14 12,-14 q14,0 12,14 v26 Z" % (x + 14), "#4a2e2a", 0.85) if lit else "") + "".join(F(x + 6 + i * 12, 62, 3, 70, "#26242e") + F(x + 6 + i * 12, 62, 1, 70, "#6a6878") for i in range(5)) + B(x - 9, 134, 78, 7, "#6a6474")
        b += GLOW(x + 30, 100, 80, 70, "#ffc878", 0.3) if lit else ""
    b += "".join(S("M%d,-5 V%d h%d V300" % (x, y, d), "#3a3644", 7) + S("M%d,-5 V%d h%d V300" % (x - 2, y, d), "#6e6a7c", 1.4) + "".join(B(x - 6, yy, 12, 5, "#4e4a5a") for yy in (30, 90)) for x, y, d in ((200, 150, 26), (880, 110, -22)))
    b += B(250, 78, 72, 30, "#8a3a4a") + F(256, 84, 60, 18, "#e86a7a") + "".join(F(262 + i * 10, 88, 6, 10, "#fff0e0") for i in range(5)) + GLOW(286, 93, 100, 60, "#ff6a80", 0.4)      # neón / neon
    # Firmas viejas y carteles rotos / Old tags and torn posters
    b += "".join(S("M%d,%d q8,-22 16,-2 t14,-4 q6,-16 10,6 l12,-12" % (x, y), c, 2.6, 0.8) for x, y, c in ((110, 200, "#8ad0c8"), (470, 176, "#d8a05a"), (940, 196, "#c86a9a"), (1090, 170, "#7a9ad8")))
    for x, y, c in ((356, 160, "#a89a7a"), (930, 78, "#8a9a9a"), (1100, 90, "#b08a7a")):
        b += "<g transform='rotate(%d %d %d)'>" % (rng.randint(-4, 4), x, y) + F(x, y, 34, 44, c) + F(x + 4, y + 5, 26, 14, dk(c, 0.45)) + "".join(F(x + 4, y + 23 + i * 5, 24 - i * 5, 2, dk(c, 0.4)) for i in range(3)) + P("M%d,%d l-12,0 l12,-14 Z" % (x + 34, y + 44), "#3a2e3a") + "</g>"
    # Contenedor, cajas y farola / Dumpster, crates and street lamp
    b += B(20, 200, 130, 92, "#3a6a5a", 6, 5, "".join(F(30 + i * 24, 214, 4, 70, "#2a5044") for i in range(5))) + V("M14,200 l8,-14 h118 l16,14 Z", "#4a7a6a", 3, 2) + P("M36,186 q8,-18 22,-12 q14,-8 20,4 q14,-4 14,8 Z", "#1e1c26") + S("M44,178 q6,4 14,0", "#4a4858", 1.4)
    b += B(820, 218, 60, 70, "#7a5a40", 3, 3, "".join(F(820, 218 + i * 15, 60, 2, "#5a4030") for i in range(5))) + B(832, 184, 44, 34, "#8a6848", 3, 3, F(832, 200, 44, 2, "#5a4030"))
    b += B(760, 20, 8, 268, "#2a2834") + S("M764,24 q0,-16 -34,-14", "#2a2834", 6) + V("M714,6 h34 l6,12 h-46 Z", "#4a4858", 2, 2) + F(712, 18, 38, 4, "#fff0b8") + GLOW(731, 40, 150, 90, "#ffd890", 0.5) + "<path d='M712,22 h38 l70,264 h-190 Z' fill='#ffd890' opacity='0.12'/>"
    b += GR(0, FL, W, 74, [(0, "#16141e", 1), (0.3, "#2e2c3a", 1), (1, "#1c1a26", 1)]) + F(0, FL - 2, W, 3, INK)
    A.layer("k_alley", W, b)
    # La pintada: su nombre y el de su amigo / The graffiti: his name and his friend's
    b = "".join(E(random.Random(i).uniform(-6, 200), random.Random(i + 50).uniform(-14, 62), 5, 5, "#f0c040", 0.2) for i in range(40)) + bubble("KROKER", 6, 4, 1.05, "#e8486a", "#1a1424") + bubble("STOLK", 30, 44, 0.8, "#48c8d8", "#1a1424")
    b += "".join(S("M%d,%d v%d" % (x, y, h), c, 2) for x, y, h, c in ((22, 40, 14, "#e8486a"), (86, 42, 20, "#e8486a"), (150, 40, 12, "#e8486a"), (60, 74, 10, "#48c8d8"), (118, 72, 16, "#48c8d8"))) + P("M206,-14 l4,10 11,1 -8,7 3,11 -10,-6 -10,6 3,-11 -8,-7 11,-1 Z", "#f0d048")
    A.ART["k_graf"] = (-12, -24, 240, 120, b, "clear")
    b = V("M-6,-8 h12 v26 h-12 Z", "#c8485a", 2, 2, 0.35, 0.4, F(-6, 0, 12, 8, "#e8e4ec")) + V("M-4,-13 h8 v5 h-8 Z", "#c8ccd8", 1, 1) + V("M-2.4,-18 h5 v5 h-5 Z", "#e8486a", 1, 1)
    prop("k_spray", -9, -21, 18, 42, b)
    b = V("M-17,-4 q0,-7 8,-7 h18 q8,0 8,7 l-1,3 h-32 Z", "#d8a058", 2, 2, 0.28, 0.35, "".join(S("M%d,-10 l4,5" % x, "#a87034", 1.2) for x in (-9, -2, 5))) + F(-16, -2, 32, 2.6, "#d86a5a") + F(-15, 0, 30, 1.6, "#f4e0a0") + V("M-16,1 h32 q0,6 -8,6 h-16 q-8,0 -8,-6 Z", "#c89048", 2, 1)      # un bocadillo / a baguette sandwich
    b += V("M3,-12 h14 l2,20 h-15 l2,-5 l-3,-5 l2,-5 Z", "#d8dce6", 2, 2, 0.25, 0.5, S("M8,-9 l3,6 l-2,5 l4,5", "#a8aebc", 1))
    prop("k_lunch", -20, -14, 42, 26, b)
    # libros y hojas que salen volando / books and sheets that go flying
    for i_, c_ in enumerate(("#3a78b8", "#d8a03a", "#5a9a5a")):
        b = V("M-13,-9 h26 v18 h-26 Z", c_, 2, 1.6, 0.3, 0.3, F(-13, -9, 4, 18, dk(c_, 0.3)) + F(-4, -5, 12, 3, "#f0ece0") + F(-4, 0, 8, 1.4, "#f0ece0")) + F(12.6, -7.4, 2, 15.4, "#f0ece0")
        prop("k_book%d" % i_, -15, -11, 32, 22, b)
    b = "".join(V("M-13,%d h25 v5 h-25 Z" % y, c_, 1, 1, 0.3, 0.3) + F(11, y + 1, 2, 3, "#f0ece0") for y, c_ in ((1, "#3a78b8"), (-4, "#d8a03a"), (-9, "#5a9a5a")))
    prop("k_books", -15, -11, 30, 19, b)
    b = P("M-7,-9 h14 v18 h-14 Z", "#f0ece0") + "".join(F(-5, y, 10 - (y % 5), 1.1, "#9a96a8") for y in (-6, -3, 0, 3, 6))
    prop("k_sheet", -9, -11, 18, 22, b)
    b = V("M-14,-6 h28 v13 h-28 Z", "#a8503c", 2, 2, 0.35, 0.3) + E(-6, 0, 2, 2, "#6a2e22") + E(6, 0, 2, 2, "#6a2e22")
    prop("k_brick", -16, -8, 32, 17, b)

    # ================================================================ Calle comercial cerrada / Closed shopping street
    rng = random.Random(22)
    W = 1500
    b = GR(0, 0, W, 360, [(0, "#0c1026", 1), (1, "#1c2240", 1)])
    names = [("#3a4460", "#e8b858", 1), ("#4a3a50", "#e86a8a", 0), ("#34504e", "#e8d890", 2), ("#4e4038", "#8ac8d8", 0), ("#3a3a58", "#d8a0e0", 0)]
    for i, (c, li, k) in enumerate(names):
        x = i * 300
        b += B(x, -10, 300, FL + 12, c, 6, 3) + bricks(x + 3, -6, 294, 76, c, rng, 20, 9)
        for q in range(3):
            lit = rng.random() < 0.25
            b += B(x + 26 + q * 92, 4, 48, 50, "#5a5666") + GR(x + 30 + q * 92, 8, 40, 42, [(0, "#d8a860" if lit else "#141a30", 1), (1, "#a87840" if lit else "#1e2642", 1)]) + F(x + 49 + q * 92, 8, 2, 42, "#5a5666")
        b += B(x + 8, 74, 284, 30, dk(c, 0.4), 3, 2) + "".join(F(x + 60 + q * 20, 82, 12, 13, li, 0.85) + F(x + 63 + q * 20, 86, 6, 5, dk(c, 0.4)) for q in range(9)) + GLOW(x + 150, 90, 150, 40, li, 0.3)
        if k == 1:           # joyería / jeweller's
            b += B(x + 24, 114, 190, 150, "#2a2834") + GR(x + 30, 120, 178, 138, [(0, "#4a5a7a", 1), (1, "#2a3450", 1)]) + "".join(B(x + 40 + q * 42, 196, 32, 60, "#5a3a5a", 2, 2) + E(x + 56 + q * 42, 190, 10, 5, "#3a2438") + S("M%d,188 q8,14 16,0" % (x + 48 + q * 42), "#f0d060", 2.4) + E(x + 56 + q * 42, 196, 2.4, 3, "#a0f0f8") for q in range(4)) + S("M%d,150 l26,-28 M%d,166 l34,-38" % (x + 44, x + 48), "#c8e0f8", 2, 0.5) + B(x + 226, 114, 56, 172, "#3a3848", 3, 2)
        else:                # persiana echada / shutter down
            b += B(x + 24, 114, 190, 172, "#5a6070", 2, 2, "".join(F(x + 24, y, 190, 1.4, "#3c4150") + F(x + 24, y + 1.4, 190, 1, "#7a8092") for y in range(118, 286, 8))) + B(x + 226, 114, 56, 172, dk(c, 0.2), 3, 2, F(x + 238, 128, 32, 60, "#1a2036")) + (S("M%d,210 q14,-40 28,-4 t24,-8 q10,-28 16,10 l20,-20" % (x + 60), li, 3, 0.7) if k == 2 or i == 3 else "")
        b += B(x + 294, 60, 6, 230, "#1e1c28")
    for x in (140, 760, 1340):
        b += B(x, 24, 7, 264, "#22202c") + V("M%d,22 l-9,-18 h26 l-9,18 Z" % (x - 1), "#ffe8b0", 2, 2) + GLOW(x + 3, 16, 90, 70, "#ffd890", 0.5) + "<path d='M%d,24 h8 l90,262 h-188 Z' fill='#ffd890' opacity='0.09'/>" % x
    b += GR(0, FL, W, 74, [(0, "#14162a", 1), (0.3, "#2c3048", 1), (1, "#181a2c", 1)]) + F(0, FL - 2, W, 3, INK)
    A.layer("k_shops", W, b)
    b = P("M-60,-46 L-20,-14 L-34,-60 L-6,-22 L4,-66 L12,-20 L44,-58 L26,-10 L66,-24 L34,6 L70,30 L24,16 L30,56 L6,22 L-10,58 L-14,18 L-52,40 L-26,8 L-70,4 L-30,-6 Z", "#0a0e1c") + S("M-60,-46 L-20,-14 L-34,-60 L-6,-22 L4,-66 L12,-20 L44,-58 L26,-10 L66,-24 L34,6 L70,30 L24,16 L30,56 L6,22 L-10,58 L-14,18 L-52,40 L-26,8 L-70,4 L-30,-6 Z", "#d8ecff", 1.6)
    A.ART["k_hole"] = (-74, -70, 150, 132, b, "clear")

    # ================================================================ La ficha: rayas de altura / Mugshot: height lines
    W = 700
    b = GR(0, 0, W, 360, [(0, "#8a8e98", 1), (0.5, "#b4b8c0", 1), (1, "#7a7e8a", 1)]) + "".join(E(random.Random(i).uniform(0, W), random.Random(i + 9).uniform(20, 260), 30, 14, "#6e727e", 0.16) for i in range(26))
    for i, y in enumerate(range(20, 280, 16)):
        b += F(0, y, W, 2.4 if i % 2 == 0 else 1.2, "#3a3e4c", 0.9 if i % 2 == 0 else 0.55)
        if i % 2 == 0:
            n = str(200 - i * 5)
            seg = {"0": "1110111", "1": "0010010", "2": "1011101", "3": "1011011", "4": "0111010", "5": "1101011", "6": "1101111", "7": "1010010", "8": "1111111", "9": "1111011"}
            for bx in range(40, W, 330):
                for j, ch in enumerate(n):
                    s_, x = seg[ch], bx + j * 11
                    b += "".join(F(x + q[0], y - 15 + q[1], q[2], q[3], "#3a3e4c") for q, v in zip(((0, 0, 7, 1.6), (0, 0, 1.6, 6), (5.4, 0, 1.6, 6), (0, 5.4, 7, 1.6), (0, 6, 1.6, 6), (5.4, 6, 1.6, 6), (0, 11, 7, 1.6)), s_) if v == "1")
    A.layer("k_mug", W, b)
    b = V("M-44,-26 h88 v52 h-88 Z", "#26242e", 4, 3, 0.2, 0.3) + F(-38, -20, 76, 10, "#e8e4dc") + "".join(F(-34 + i * 8, -18, 5, 6, INK) for i in range(8)) + "".join(F(-34 + i * 11, -3, 8, 12, "#e8e4dc") + F(-32 + i * 11, 0, 4, 5, "#26242e") for i in range(7)) + F(-34, 14, 50, 3, "#a8a49c")
    b += "".join(V("M%d,%d h9 q3,0 3,2.6 q0,2.6 -3,2.6 h-9 Z" % (-50, -14 + i * 5.4), "#d8b09a", 2, 1) + V("M%d,%d h-9 q-3,0 -3,2.6 q0,2.6 3,2.6 h9 Z" % (50, -14 + i * 5.4), "#d8b09a", 2, 1) for i in range(4))      # los dedos que lo sujetan / the fingers holding it
    prop("k_plate", -54, -30, 108, 60, b)

    # ================================================================ Galería de la cárcel / Prison gallery
    rng = random.Random(23)
    W = 1200
    b = GR(0, 0, W, FL, [(0, "#3a4248", 1), (0.6, "#6e7a7c", 1), (1, "#4e585c", 1)]) + "".join(E(rng.uniform(0, W), rng.uniform(20, 270), rng.uniform(14, 40), rng.uniform(6, 18), "#4a5458", 0.3) for _ in range(60)) + F(0, 176, W, 110, "#5a7068", 0.7) + F(0, 174, W, 4, "#8a9c94")
    for i, x in enumerate(range(30, W, 240)):
        b += B(x - 8, 52, 166, 236, "#4a5054", 4, 3) + GR(x, 60, 150, 226, [(0, "#14181e", 1), (1, "#262c34", 1)]) + F(x + 10, 214, 80, 8, "#5a5e68") + F(x + 10, 222, 80, 14, "#3a4048") + B(x + 104, 84, 28, 24, "#1a2028") + GR(x + 107, 87, 22, 18, [(0, "#8aa0b8", 1), (1, "#a8b8c8", 1)]) + "".join(F(x + 110 + q * 6, 86, 2, 20, "#1a2028") for q in range(3))
        if i % 2 == 0:       # alguien dentro / someone inside
            b += E(x + 46, 142, 15, 17, "#3a424e") + P("M%d,214 q0,-56 22,-56 q24,0 26,56 Z" % (x + 22), "#3a424e")
        b += "".join(F(x + 4 + q * 13, 60, 5, 226, "#2a2e36") + F(x + 4 + q * 13, 60, 1.6, 226, "#8a929c") for q in range(12)) + F(x, 118, 150, 6, "#2a2e36") + F(x, 118, 150, 1.6, "#8a929c") + F(x, 226, 150, 6, "#2a2e36")
        b += B(x + 162, 96, 40, 22, "#d8d4c4") + "".join(F(x + 168 + q * 10, 101, 6, 12, INK) for q in range(3))
        if i % 2 == 0:
            b += "".join(V("M%d,146 q7,-3 8,2 q1,6 -8,6 Z" % (x + q), "#4a525e", 1, 1) for q in (27, 66))      # manos en los barrotes / hands on the bars
    for x in range(100, W, 240):
        b += F(x, 10, 80, 5, "#e8f4ec") + B(x - 6, 2, 92, 8, "#5a6468") + GLOW(x + 40, 26, 130, 70, "#e4fff0", 0.3)
    b += GR(0, FL, W, 74, [(0, "#2e363a", 1), (0.3, "#5a666a", 1), (1, "#3a4448", 1)]) + F(0, FL - 2, W, 3, INK)
    A.layer("k_gallery", W, b)

    # ================================================================ La celda, en sección, con la de al lado / The cell, in section, with the one next door
    rng = random.Random(24)
    W = 1100
    b = F(0, -80, W, 460, "#1c2026")
    def cell(x, y, w, h, c, seed, mine=False, back=False):
        r = random.Random(seed)
        o = GR(x, y, w, h, [(0, dk(c, 0.45), 1), (0.6, c, 1), (1, dk(c, 0.3), 1)]) + "".join(F(x, y + q * 16, w, 1, dk(c, 0.25)) + "".join(F(x + ((q % 2) * 18 + j * 36), y + q * 16, 1, 16, dk(c, 0.25)) for j in range(int(w / 36))) for q in range(int(h / 16))) + "".join(E(x + r.uniform(0, w), y + r.uniform(0, h), r.uniform(8, 26), r.uniform(4, 12), dk(c, 0.3), 0.3) for _ in range(16))
        wx = x + (w * 0.62 if not back else w * 0.2)
        o += B(wx - 6, y + 16, 56, 44, "#3a4046") + (F(wx, y + 22, 44, 32, "#26304a") if not mine else "")
        if not mine:
            o += GR(wx, y + 22, 44, 32, [(0, "#3a4a70", 1), (1, "#7a8aa8", 1)]) + "".join(F(wx + 5 + q * 10, y + 20, 3, 36, "#1c2026") for q in range(4))
        o += F(x, y + h - 14, w, 14, dk(c, 0.5)) + F(x, y + h - 14, w, 1.4, lt(c, 0.12))
        return o
    b += cell(500, 96, 300, 208, "#6a7472", 1, True) + cell(184, 96, 300, 208, "#66706e", 2, False, True) + cell(816, 96, 300, 208, "#626c6a", 3) + cell(-132, 96, 300, 208, "#626c6a", 4)
    b += "".join(cell(x, -130, 300, 208, c, 7 + i) for i, (x, c) in enumerate(((342, "#5a6462"), (658, "#5e6866"), (26, "#5e6866"), (974, "#5a6462")))) + "".join(cell(x, 322, 300, 100, c, 17 + i) for i, (x, c) in enumerate(((342, "#5a6462"), (658, "#5e6866"), (26, "#5e6866"))))
    for x, y, f in ((600, 64, 1), (420, 64, -1), (120, 64, 1), (900, 64, -1)):   # los de arriba / those upstairs
        b += "<g transform='translate(%d %d) scale(%d 1)'>" % (x, y, f) + P("M-16,0 q-4,-54 14,-60 q18,4 16,60 Z", "#38424a") + E(4, -72, 14, 16, "#38424a") + "</g>"
    # Litera, lavabo y retrete / Bunk, basin and toilet
    b += B(500, 246, 128, 9, "#8a9296", 3, 2) + V("M502,246 v-10 q60,-6 124,0 v10 Z", "#a8a498", 3, 2, 0.3, 0.2, "".join(F(504 + i * 14, 232, 5, 16, "#8a867c") for i in range(9))) + B(618, 255, 7, 36, "#5a6266") + S("M500,150 h96 M500,154 h96", "#5a6266", 3) + V("M502,150 v-8 q46,-5 92,0 v8 Z", "#8a867c", 2, 2)
    b += B(356, 246, 128, 9, "#8a9296", 3, 2) + V("M358,246 v-10 q60,-6 124,0 v10 Z", "#a8a498", 3, 2, 0.3, 0.2, "".join(F(360 + i * 14, 232, 5, 16, "#8a867c") for i in range(9))) + B(358, 255, 7, 36, "#5a6266")
    b += B(742, 214, 44, 14, "#c8ccd0", 3, 2) + S("M764,214 v-10 h-10", "#8a9296", 3) + V("M740,262 h38 q2,18 -12,20 v10 h-16 v-10 q-10,-2 -10,-20 Z", "#c8ccd0", 3, 3)
    b += B(690, 134, 0.1, 0.1, INK, o=False) + "".join("<g transform='rotate(%d %d %d)'>%s</g>" % (a, x, y, F(x, y, 20, 26, c) + F(x + 3, y + 4, 14, 9, dk(c, 0.4)) + F(x + 3, y + 16, 12, 1.4, dk(c, 0.4))) for x, y, a, c in ((636, 172, -5, "#d8d0b8"), (660, 168, 4, "#c8b8a0")))
    # Barrotes y puerta al fondo derecha / Bars at the right end
    b += "".join(F(790 + q * 5, 96, 3, 194, "#2a3036") for q in range(3))
    # Muros entre celdas / Walls between cells
    for x in (484, 800, 168):
        b += bricks(x, 78, 16, 244, "#4a4e52", rng, 16, 9)
    b += bricks(-10, 78, W + 20, 18, "#44484c", rng, 24, 9) + bricks(-10, 304, W + 20, 18, "#44484c", rng, 24, 9)
    A.layer("k_cell", W, b, "hole:686,118,44,32,0", -80, 460)
    b = bricks(0, 0, 400, 460, "#2a2c32", rng, 24, 10) + GR(0, 0, 400, 460, [(0, "#0a0c10", 0.4), (1, "#0a0c10", 0.4)])
    A.ART["k_mass"] = (0, 0, 400, 460, b, "opaque")


def ad(A, K, stars):
    F, P, S, E, V, GR, GLOW, clip, mix, dk, lt, INK = A.F, A.P, A.S, A.E, A.V, A.GR, A.GLOW, A.clip, A.mix, A.dk, A.lt, A.INK
    B, boards, paper, window, curtain, door, frame, portrait, books, prop, skirting = (K[k] for k in "B boards paper window curtain door frame portrait books prop skirting".split())

    def parcel(x, y, w, h, c="#b08a5a", r=0):
        """Una caja de cartón con su cinta y su etiqueta / A cardboard box with tape and a label"""
        return "<g transform='rotate(%g %g %g)'>" % (r, x + w / 2, y + h) + B(x, y, w, h, c, 4, 3, F(x + w * 0.42, y, w * 0.14, h, lt(c, 0.25)) + F(x, y + h * 0.3, w, 1, dk(c, 0.2))) + F(x + 4, y + h * 0.5, w * 0.3, h * 0.28, "#e8e4d8") + F(x + 6, y + h * 0.56, w * 0.2, 1.4, INK) + F(x + 6, y + h * 0.65, w * 0.14, 1.4, INK) + S("M%g,%g q-7,-3 -7,1 q0,3 4,3 q4,1 2,4 q-3,3 -7,0 M%g,%g v12" % (x + w * 0.84, y + h * 0.56, x + w * 0.76, y + h * 0.5), "#4a3018", 1.4) + "</g>"

    def bottle(x, y, c, h=26, tilt=0):
        return "<g transform='rotate(%g %g %g)'>" % (tilt, x, y) + V("M%g,%g v%g q0,-4 3,-6 v-7 h4 v7 q3,2 3,6 v%g Z" % (x - 5, y, -(h - 13), h - 13), c, 2, 1, 0.35, 0.45) + F(x - 4.6, y - h * 0.4, 9, 7, "#e0d8c0") + "</g>"

    # ================================================================ El salón, de día / The living room, by day
    rng = random.Random(31)
    W = 1000
    b = paper(W, "#8a7a5e", "damask", rng)
    sky = [(0, "#88b4e0", 1), (0.7, "#c8dcf0", 1), (1, "#a8cc8a", 1)]
    tr = "".join(E(x, 150 + (x * 7) % 12, 22, 16, "#7aa860") for x in range(150, 420, 26)) + F(140, 160, 300, 40, "#8abc6a")
    b += window(160, 56, 170, 126, sky, "#d8d0c4", E(300, 78, 11, 11, "#fff4c8") + tr, (3, 1)) + curtain(136, 34, 44, 190, "#b0584a") + curtain(312, 34, 44, 190, "#b0584a", False) + B(126, 28, 240, 8, "#6a4a34")
    b += frame(30, 70, 66, 52, "#8a6a40", F(30, 70, 66, 52, "#a8c0c8") + P("M34,122 q16,-34 30,-6 q14,-20 30,6 Z", "#6a8a6a")) + portrait(388, 66, 52, 66, "#7a5a3a", "#2a2430", "#5a6a8a") + portrait(456, 82, 40, 50, "#5a4438", "#6a4a34", "#8a5a5a")
    b += B(384, 176, 128, 8, "#7a5a40") + B(392, 184, 112, 104, "#6a4a34", 4, 3, "".join(F(392, 184 + q * 34, 112, 2, "#4a3222") for q in range(1, 3))) + books(396, 176, 60, rng, 24) + V("M478,176 q-8,-12 -2,-22 h18 q6,10 -2,22 Z", "#6a9aa0", 3, 1) + "".join(S("M485,154 q%d,-14 %d,-28" % (d * 0.4, d), "#5e7a44", 1.6) + E(485 + d, 126, 5, 5, c) for d, c in ((-14, "#e88a7a"), (0, "#f0c860"), (14, "#d87aa0")))
    # Sofá y tele / Sofa and telly
    b += V("M150,226 q0,-22 20,-22 h170 q20,0 20,22 v66 h-210 Z", "#a86a4a", 6, 5, 0.32, 0.2, "".join(S("M%d,206 v44" % x, "#7a4630", 1.6) for x in (220, 290))) + V("M136,238 q0,-12 14,-12 q12,0 12,12 v54 h-26 Z M348,238 q0,-12 14,-12 q12,0 12,12 v54 h-26 Z", "#b87856", 3, 3)
    b += B(600, 226, 190, 62, "#6a4a34", 5, 4, F(690, 228, 2, 58, "#4a3222")) + B(622, 96, 146, 128, "#3a2e34", 7, 5) + B(632, 104, 110, 92, "#14121c", 2, 2) + "".join(E(754, y, 5, 5, "#8a7a6a") + S("M754,%d v4" % (y - 3), INK, 1.4) for y in (120, 140)) + "".join(F(748, y, 12, 1.6, "#8a7a6a") for y in range(160, 190, 5)) + S("M680,96 L650,52 M700,96 L738,48", "#8a8a94", 2.4) + E(650, 52, 2.6, 2.6, "#c8c8d4") + E(738, 48, 2.6, 2.6, "#c8c8d4")
    b += frame(860, 70, 76, 60, "#6a4a34", F(860, 70, 76, 60, "#c8b890") + E(898, 100, 18, 16, "#b05a4a"))
    b += skirting(W, "#6a4a38") + boards(W, "#8a6446", rng)
    A.layer("a_living", W, b)

    # ================================================================ El mismo pasillo, tres épocas / The same hallway, three eras
    for era in (1, 2, 3):
        rng = random.Random(32)
        W = 900
        c = ("#6e7a86", "#5a6068", "#484850")[era - 1]
        b = paper(W, c, "stripes", rng) + GR(0, FL - 96, W, 96, [(0, dk(c, 0.2), 1), (1, dk(c, 0.42), 1)]) + F(0, FL - 98, W, 4, lt(c, 0.2 if era < 3 else 0.05))
        if era > 1:
            b += "".join(E(rng.uniform(0, W), rng.uniform(20, 200), rng.uniform(12, 40), rng.uniform(8, 24), "#3a3a2e", 0.12 * era) for _ in range(24)) + "".join(S("M%d,%d q8,14 2,26 t6,22" % (x, y), dk(c, 0.4), 1.2) for x, y in ((340, 20), (690, 40)))
        b += door(60, 100, 226, ("#8a6248", "#735240", "#5a4238")[era - 1], False) + door(560, 104, 226, ("#8a6248", "#735240", "#5a4238")[era - 1], False, -1)
        # La ventana: abierta, con la persiana a medias y tapiada / The window: open, half shut and boarded up
        day = [(0, "#8ab8e4", 1), (1, "#d8e4ec", 1)]
        trees = "".join(E(x, 172 + (x * 3) % 9, 20, 15, "#7aa066") for x in range(230, 440, 22))
        b += window(250, 60, 180, 118, day if era == 1 else [(0, "#c8a878", 1), (1, "#e8d0a0", 1)], "#c8c8cc" if era == 1 else "#8a8a8e", trees if era == 1 else "", (3, 1))
        if era >= 2:
            b += "".join(F(248, y, 184, 5.4, "#a8a094" if era == 2 else "#7a746c") + F(248, y + 5.4, 184, 1.4, "#e8c890" if era == 2 else "#4a4640", 0.9 if era == 2 else 1) for y in range(58, 180, 7))
        if era == 3:
            b += "".join("<g transform='rotate(%d 340 %d)'>%s</g>" % (a, y, B(236, y, 208, 17, "#6a5240", 3, 2, F(236, y + 6, 208, 1, "#4a3828")) + "".join(E(x, y + 8, 1.6, 1.6, "#1c1a1e") for x in (246, 434))) for y, a in ((74, -3), (110, 4), (146, -2)))
        for x, k in ((190, 0), (474, 1), (710, 2), (790, 1)):
            if era == 3 and k == 1:
                b += F(x, 74, 40, 52, lt(c, 0.07)) + S("M%d,70 v3" % (x + 20), INK, 1.6)       # cuadros que ya no están / pictures no longer there
            else:
                b += "<g transform='rotate(%d %d 80)'>%s</g>" % ((era - 1) * (3 if k else -4), x + 20, portrait(x, 74, 40, 52, "#7a5a3a", "#2a2430", ("#5a6a8a", "#8a5a5a", "#5a7a5a")[k]))
        b += "".join(B(x, -4, 3, 30, "#3a3a40") + V("M%d,42 l8,-18 h16 l8,18 Z" % (x - 14), "#c8b890" if era < 3 else "#5a5448", 2, 1) + (GLOW(x + 2, 52, 110, 70, "#ffe8b0", 0.36 if era == 1 else 0.2) if era < 3 else "") for x in (150, 500, 850))
        if era >= 2:         # cajas que se van apilando / boxes piling up
            hts = {2: ((176, 1), (446, 2), (680, 2), (768, 1)), 3: ((168, 3), (214, 2), (430, 4), (484, 3), (668, 4), (726, 3), (782, 4), (836, 2), (18, 2))}[era]
            for x, n in hts:
                y = FL + 4
                for i in range(n):
                    w, h = rng.randint(44, 62), rng.randint(34, 48)
                    y -= h
                    b += parcel(x + rng.randint(-5, 5), y, w, h, rng.choice(["#b08a5a", "#a07a4c", "#bc9666"]) if era == 2 else rng.choice(["#8a6c48", "#7c6040", "#947450"]), rng.uniform(-2.5, 2.5))
                if era == 3 and n < 4:
                    b += "".join(bottle(x + 8 + q * 13, y, rng.choice(["#3a6a4a", "#7a4a2a", "#4a5a7a"]), rng.randint(22, 30)) for q in range(3))
                elif era == 2:
                    b += V("M%d,%d h34 l3,7 h-40 Z" % (x + 6, y - 7), "#d8c8a8", 2, 1) + F(x + 12, y - 5, 16, 1.6, "#c84a3a")       # caja de pizza / pizza box
        if era == 3:
            b += "".join("<g transform='rotate(%d %d %d)'>%s</g>" % (a, x, y, F(x, y, 26, 34, "#e8e0d0") + F(x + 3, y + 4, 20, 6, "#c83a3a") + "".join(F(x + 3, y + 14 + q * 4, 18 - q * 3, 1.4, INK) for q in range(4))) for x, y, a in ((86, 126, -4), (112, 140, 6), (590, 120, 3), (606, 150, -7), (578, 158, 5)))      # avisos en la puerta / notices on the door
            b += "".join(S("M%d,0 q%d,%d %d,%d" % (x, d, 20, d * 1.6, 44), "#8a8a90", 0.8, 0.6) for x in (20, 880, 430) for d in (-26, -12, 4, 18)) + GR(0, 0, W, FL, [(0, "#08080e", 0.5), (0.6, "#08080e", 0.2), (1, "#08080e", 0.5)])
        b += skirting(W, dk(c, 0.45)) + boards(W, ("#7a6a5e", "#5e5450", "#443e3e")[era - 1], rng)
        A.layer("a_hall%d" % era, W, b)
    b = parcel(-20, -28, 40, 30)
    prop("a_parcel", -24, -34, 50, 42, b)
    prop("a_bottle", -8, -20, 17, 34, "<g transform='translate(0 12)'>" + bottle(0, 0, "#7a4a2a", 30) + "</g>")
    b = V("M-90,0 h180 v7 h-180 Z", "#a8a094", 1, 1) + "".join(F(-90, y, 180, 5.4, "#a8a094") + F(-90, y + 5.4, 180, 1.5, "#6a6458") for y in range(-116, 0, 7)) + S("M70,6 v26", "#e8e0d0", 1.4) + E(70, 34, 3, 4, "#e8e0d0")
    A.ART["a_blind"] = (-92, -118, 184, 160, b, "clear")

    # ================================================================ La guarida / The den
    rng = random.Random(33)
    W = 1000
    b = GR(0, -80, W, 460, [(0, "#0e0e16", 1), (0.5, "#1e1e2a", 1), (1, "#14141c", 1)]) + "".join(F(x, -80, 14, 366, "#ffffff", 0.018) for x in range(0, W, 30)) + "".join(E(rng.uniform(0, W), rng.uniform(-40, 260), rng.uniform(20, 60), rng.uniform(10, 30), "#0a0a10", 0.4) for _ in range(26))
    b += F(0, 286, W, 100, "#1a181e") + boards(W, "#2e2a30", rng)
    b += B(96, 20, 90, 120, "#2a2630") + "".join(F(99, y, 84, 5, "#3a3642") for y in range(24, 138, 8)) + "".join("<g transform='rotate(%d 140 %d)'>%s</g>" % (a, y, B(84, y, 114, 14, "#3e3230", 2, 2)) for y, a in ((40, 3), (86, -4)))
    # Montañas de cajas a los lados / Mountains of boxes on both sides
    for x0, x1, top in ((0, 250, 60), (250, 400, 190), (800, 1000, 30)):
        y = FL + 8
        while y > top:
            h = rng.randint(34, 52)
            y -= h
            x = x0 + rng.randint(-14, 8) + (FL - y) * (0.16 if x0 == 0 else 0)
            lim = x1 - (FL - y) * 0.42 if x0 < 800 else x1
            x = x if x0 < 800 else x0 + (FL - y) * 0.3
            while x < lim:
                w = rng.randint(42, 66)
                b += parcel(x, y, w, h, rng.choice(["#6a5238", "#5e4830", "#74593c", "#54402c"]), rng.uniform(-2, 2))
                x += w + rng.randint(-2, 3)
    # Muro de pantallas (los marcos; lo que echan lo pinta el juego) / Wall of screens (the frames; the game paints what's on)
    scr = [(640, 40, 100, 66), (746, 34, 84, 60), (636, 112, 70, 50), (712, 102, 116, 78), (640, 168, 66, 56), (712, 186, 72, 52), (790, 186, 58, 46), (560, 60, 72, 54), (566, 120, 62, 44)]
    b += "".join(B(x - 5, y - 5, w + 10, h + 12, "#24242e", 3, 2) + F(x, y, w, h, "#0a0a12") + F(x + w - 8, y + h + 2, 4, 2, "#e03a3a") for x, y, w, h in scr) + B(556, 246, 300, 8, "#3a2e2a", 3, 2) + B(566, 254, 8, 42, "#2a201e") + B(836, 254, 8, 42, "#2a201e") + "".join(S("M%d,%d q%d,20 %d,%d" % (x, 240, d, d * 2, 60), "#101018", 2.4) for x, d in ((600, 10), (680, -12), (760, 14), (820, -8)))
    b += "".join(bottle(x, 246, c, h) for x, c, h in ((580, "#3a6a4a", 28), (596, "#7a4a2a", 24), (614, "#3a6a4a", 30), (846, "#4a5a7a", 26))) + "".join(V("M%d,246 v-12 h9 v12 Z" % x, "#d88a3a", 1, 1) + F(x - 0.4, 231, 10, 4, "#e8e4dc") for x in (632, 646)) + B(664, 238, 26, 8, "#5a5a62") + "".join(S("M%d,238 l4,-6" % x, "#e8dcc8", 2) for x in (668, 674, 681)) + V("M700,246 q-2,-10 6,-12 h26 q8,2 6,12 Z", "#c84a3a", 2, 1)
    # Sillón / Armchair
    b += V("M404,300 v-60 q-10,-80 22,-104 q26,-10 34,16 l10,76 h54 q14,2 14,18 v54 Z", "#5a3a3e", 6, 5, 0.36, 0.2, S("M430,150 q14,40 18,80 M470,232 v62", "#3a2428", 1.6))
    prop("a_arm", -6, -92, 98, 96, V("M6,-60 q0,-22 18,-22 h46 q18,0 18,22 v62 h-82 Z", "#6a464a", 5, 4, 0.34, 0.25) + S("M14,-58 q0,-14 12,-14 h42 q12,0 12,14", "#3a2428", 1.4))
    b += "".join(bottle(x, y, c, h, a) for x, y, c, h, a in ((560, 306, "#3a6a4a", 28, 84), (610, 318, "#7a4a2a", 26, 96), (380, 316, "#4a5a7a", 28, 80), (690, 312, "#3a6a4a", 30, 88)))
    A.layer("a_den", W, b, "opaque", -80, 460)


def lilkey(A, K, bricks, bubble, stars):
    F, P, S, E, V, GR, GLOW, clip, mix, dk, lt, INK = A.F, A.P, A.S, A.E, A.V, A.GR, A.GLOW, A.clip, A.mix, A.dk, A.lt, A.INK
    B, boards, window, door, frame, prop, curtain = (K[k] for k in "B boards window door frame prop curtain".split())

    # ================================================================ El barrio, por la tarde / The neighbourhood, in the afternoon
    rng = random.Random(41)
    W = 1300
    b = GR(0, 0, W, 360, [(0, "#f0a860", 1), (0.4, "#f0c890", 1), (0.8, "#d89a88", 1)]) + GLOW(980, 90, 260, 160, "#fff0b8", 0.8) + E(980, 92, 22, 22, "#fff6d8")
    x = -10
    while x < W:             # bloques lejanos / distant blocks
        w, h = rng.randint(60, 110), rng.randint(110, 210)
        b += F(x, 260 - h, w, h + 40, "#c08070") + F(x, 260 - h, 3, h, "#d89a84") + "".join(F(x + 8 + i * 13, 268 - h + j * 14, 6, 8, "#a86858" if rng.random() < 0.7 else "#f8dc98") for i in range(int(w / 13) - 1) for j in range(int(h / 14)))
        x += w + rng.randint(-6, 20)
    for x0, c in ((0, "#a8604a"), (520, "#7a6a88"), (960, "#5a7a7a")):
        w = 380 if x0 else 420
        b += bricks(x0, -10, w, 300, c, rng, 20, 9) + F(x0 + w - 5, -10, 5, 300, dk(c, 0.4))
        for i in range(3):
            wx = x0 + 30 + i * 122
            b += B(wx, 24, 66, 78, "#e0d4c0") + GR(wx + 5, 29, 56, 68, [(0, "#88a0b8", 1), (1, "#c0c8c8", 1)]) + F(wx + 32, 29, 3, 68, "#e0d4c0") + B(wx - 12, 104, 90, 6, "#5a5058") + "".join(F(wx - 10 + q * 9, 82, 2, 24, "#3a343e") for q in range(10)) + F(wx - 12, 80, 90, 3, "#3a343e") + "".join(E(wx + q * 16, 78, 6, 7, rng.choice(["#6a9a50", "#d8605a", "#e8a040"])) for q in range(5) if rng.random() < 0.7)
    # Ropa tendida / Washing on the line
    b += S("M420,40 Q470,66 520,40", "#4a3a44", 1.4) + "".join(V("M%g,%g h%g v%g h%g Z" % (x, 48 + abs(q - 1.5) * -2 + 6, 17, 26, -17), c, 2, 1, 0.2, 0.3) for q, (x, c) in enumerate(((430, "#e85a6a"), (451, "#f0ece0"), (472, "#48a0c8"), (493, "#f0c848"))))
    b += "".join(S("M%d,-10 V300" % x, "#4a4048", 6) + S("M%d,-10 V300" % (x - 1.6), "#8a7a80", 1.2) for x in (506, 946))
    # Mural y portal / Mural and doorway
    b += "".join(E(x, y, r, r, c, 0.9) for x, y, r, c in ((100, 176, 34, "#f0c848"), (160, 200, 28, "#e8486a"), (60, 214, 24, "#48c8d8"), (214, 176, 22, "#8a5ad0"))) + bubble("KROKER", 40, 164, 1.0, "#f8f4ff", "#1a1424", "#e8486a") + bubble("LTS", 610, 170, 1.1, "#f0c848", "#1a1424")
    b += B(300, 120, 76, 170, "#4a3a40", 4, 3) + GR(308, 128, 60, 160, [(0, "#2a2430", 1), (1, "#4a3e48", 1)]) + "".join(F(308 + q * 12, 128, 3, 160, "#6a5a60") for q in range(6)) + B(380, 150, 16, 24, "#b0a8a0") + "".join(E(388, 156 + q * 6, 1.6, 1.6, INK) for q in range(3))
    # Canasta / Basketball hoop
    b += B(1010, 30, 8, 260, "#5a5a68") + B(1022, 60, 66, 48, "#e8e4e8", 3, 2) + S("M1042,76 h26 v20 h-26 Z", "#d84a4a", 2.4) + S("M1040,108 h32", "#e87a3a", 4) + "".join(S("M%d,110 l%d,26" % (1042 + q * 6, (2 - q) * 2), "#f0ece8", 1.2) for q in range(5)) + S("M1042,120 q14,4 28,0 M1045,130 q11,4 22,0", "#f0ece8", 1.2)
    b += GR(0, FL, W, 74, [(0, "#7a5a50", 1), (0.3, "#a87e68", 1), (1, "#8a6454", 1)]) + F(0, FL - 2, W, 3, INK)
    A.layer("l_court", W, b)
    b = B(-34, -40, 68, 38, "#4a4a58", 5, 4) + S("M-26,-40 v-8 h52 v8", "#8a8a98", 3) + "".join(E(x, -19, 13, 13, "#23222c") + E(x, -19, 10, 10, "#6a6a7a") + E(x, -19, 4, 4, "#23222c") for x in (-19, 19)) + B(-6, -34, 12, 8, "#d8c890") + "".join(F(-5 + q * 4, -10, 3, 3, c) for q, c in enumerate(("#e85a4a", "#f0c040", "#5ac080")))
    prop("l_box", -38, -52, 78, 54, b)
    b = V("M-3,-2 L3,-2 L2,20 L-2,20 Z", "#2c2a36", 1.4, 1) + E(0, -7, 6, 6.4, "#8a8c9c") + "".join(S("M-6,%d h12" % y, "#5a5c6a", 0.7) for y in (-10, -7, -4)) + F(-5, -2.4, 10, 2.6, "#e8c050")
    prop("l_mic", -9, -16, 18, 38, b)
    b = E(-3, 4, 4.4, 3.4, "#fff0c0") + S("M1,4 V-12 q8,2 7,10", "#fff0c0", 2.2)
    A.ART["l_note"] = (-10, -16, 22, 26, b, "cut")

    # ================================================================ El estudio / The studio
    rng = random.Random(42)
    W = 1000
    b = F(0, 0, W, 300, "#26222e")
    for j, y in enumerate(range(0, 200, 25)):       # espuma acústica / acoustic foam
        for i, x in enumerate(range(0, W, 25)):
            c = ("#4a3a52", "#3e3046")[(i + j) % 2]
            b += F(x, y, 24, 24, c) + "".join((F(x, y + q * 6, 24, 2, lt(c, 0.12)) if (i + j) % 2 else F(x + q * 6, y, 2, 24, lt(c, 0.12))) for q in range(4))
    b += GR(0, 0, W, 210, [(0, "#0e0a14", 0.5), (0.5, "#0e0a14", 0), (1, "#0e0a14", 0.4)]) + B(0, 200, W, 90, "#5a4030", 4, 3, "".join(F(x, 200, 1.4, 90, "#3e2a1e") for x in range(0, W, 40)))
    b += B(470, 56, 270, 124, "#3a3038", 5, 4) + GR(480, 66, 250, 104, [(0, "#5a4a3e", 1), (1, "#a87a4a", 1)])       # la pecera / the control room window
    b += "".join(B(x, 74, 38, 50, "#2a2630", 2, 2) + E(x + 19, 90, 9, 9, "#4a4654") + E(x + 19, 110, 12, 12, "#4a4654") + E(x + 19, 110, 4, 4, "#1a1820") for x in (490, 680)) + B(536, 130, 136, 40, "#3a3642", 3, 2) + "".join(F(542 + q * 9, 136 + (q * 5) % 14, 5, 3, "#d8d4e0") + F(544 + q * 9, 134, 1, 24, "#1a1820") for q in range(14)) + "".join(E(544 + q * 9, 164, 2, 2, ("#e85a4a", "#f0c040", "#5ac080")[q % 3]) for q in range(14))
    b += S("M492,160 l40,-86 M506,164 l44,-92", "#ffffff", 2, 0.25)
    for x, c in ((60, "#d8a830"), (150, "#b8bcc8"), (240, "#d8a830")):       # discos enmarcados / framed records
        b += frame(x, 40, 66, 66, "#26222a", F(x, 40, 66, 66, "#1a1622") + E(x + 33, 73, 22, 22, c) + E(x + 33, 73, 16, 16, dk(c, 0.2)) + E(x + 33, 73, 7, 7, "#e8e0d0") + E(x + 33, 73, 2, 2, INK), False)
    b += B(840, 60, 70, 26, "#3a1a1e", 2, 2) + F(846, 65, 58, 16, "#8a2a2a")
    b += S("M330,290 L330,120 L380,100", "#8a8c9c", 4) + S("M330,290 L330,120 L380,100", "#c8ccd8", 1) + S("M800,290 v-90 M790,290 h40", "#6a6c7a", 4) + V("M786,120 q14,-8 26,2 q6,26 -2,60 q-12,16 -26,4 q-8,-34 2,-66 Z", "#a84a3a", 4, 3) + S("M800,196 L806,40", "#d8b080", 5)
    b += boards(W, "#5a4236", rng)
    A.layer("l_studio", W, b)
    # micro de estudio: cápsula en su araña, brazo que baja del techo y antipop / studio mic: capsule in its shock mount, arm from above, pop shield
    b = S("M8,-22 L30,-74 L84,-96", INK, 7) + S("M8,-22 L30,-74 L84,-96", "#4a4c5c", 4.6) + S("M7,-24 L29,-75 L83,-97", "#8a8c9c", 1.2) + E(30, -74, 4.4, 4.4, "#2a2834") + E(30, -74, 1.6, 1.6, "#8a8c9c")
    b += V("M-9,-4 v-8 q0,-10 9,-10 q9,0 9,10 v8 Z", "#a8acba", 3, 2, 0.35, 0.5, "".join(F(x, -24, 0.9, 22, "#6a6c7c") for x in range(-8, 10, 3)) + "".join(F(-10, y, 20, 0.9, "#6a6c7c") for y in range(-21, -3, 3))) + V("M-9,-4 h18 v23 q0,5 -5,5 h-8 q-5,0 -5,-5 Z", "#3a3c4c", 3, 2, 0.35, 0.35) + F(-9, -5, 18, 2.6, "#e8c050") + E(-1, 6, 2.6, 2.6, "#e8c050")
    b += S("M-13,-2 h26 M-13,14 h26 M-13,-2 v16 M13,-2 v16", "#1e1c28", 2.2) + S("M-13,-2 L-9,4 M13,-2 L9,4 M-13,14 L-9,8 M13,14 L9,8", "#c83a48", 1.2)
    b += S("M10,14 Q-6,34 -20,14", "#2a2834", 2) + V("M-21,-16 q3,0 3,14 q0,14 -3,14 q-3,0 -3,-14 q0,-14 3,-14 Z", "#2a2834", 1, 1, 0.2, 0.6)
    prop("l_stand", -26, -102, 114, 134, b)
    # micro antiguo, de pie recto / vintage mic, on a straight stand
    b = S("M2,14 V150", INK, 6) + S("M2,14 V150", "#8a8c9c", 3.8) + S("M1,14 V150", "#d8dce6", 1.1) + "<g transform='rotate(-14)'>" + V("M-11,-14 q0,-9 11,-9 q11,0 11,9 v18 q0,10 -11,10 q-11,0 -11,-10 Z", "#a8acba", 3, 2, 0.38, 0.55, "".join(F(x, -24, 1.7, 40, "#4a4c5c") for x in range(-9, 11, 4))) + F(-11, -6, 22, 4, "#d8dce6") + F(-11, -2.4, 22, 1, "#5a5c6a") + S("M0,-22 V-7", "#e4e8f0", 2) + "</g>" + V("M-4,12 h12 v7 h-12 Z", "#5a5c6a", 1, 1)
    prop("l_vint", -18, -30, 38, 184, b)

    # ================================================================ La fiesta / The party
    rng = random.Random(43)
    W = 1100
    b = GR(0, 0, W, FL, [(0, "#1a1030", 1), (0.6, "#3a1c54", 1), (1, "#281440", 1)]) + "".join(B(x, 0, 14, 290, "#3e2460", 3, 2) + F(x + 4, 0, 2, 290, "#e85ac8", 0.7) for x in range(60, W, 220))
    b += B(120, 60, 130, 130, "#1a1428", 4, 3) + GR(126, 66, 118, 118, [(0, "#101a44", 1), (1, "#5a3a80", 1)]) + clip("M126,66 h118 v118 h-118 Z", "".join(F(126 + q * 12, 184 - (q * 29) % 60, 10, 60, "#0c1230") + F(129 + q * 12, 190 - (q * 29) % 60, 2, 2, "#f8d878") + F(133 + q * 12, 200 - (q * 29) % 60, 2, 2, "#f8d878") for q in range(10))) + F(183, 66, 4, 118, "#1a1428")
    b += B(330, 118, 190, 172, "#2a1c40", 5, 4) + "".join(B(336, 126 + r * 34, 178, 5, "#e85ac8", 1, 1) + "".join(V("M%g,%g v-14 q0,-3 2,-5 v-5 h3 v5 q2,2 2,5 v14 Z" % (342 + q * 14, 126 + r * 34), rng.choice(["#48a878", "#c87a3a", "#d8d4f0", "#5a7ad8", "#c84a6a"]), 1, 1, 0.3, 0.5) for q in range(12)) for r in range(1, 3)) + GLOW(425, 150, 160, 90, "#ff7ad8", 0.3)
    b += "".join(S("M%d,110 q10,-26 22,-4 t24,-6 t22,4" % x, c, 4) + S("M%d,110 q10,-26 22,-4 t24,-6 t22,4" % x, "#ffffff", 1.2) + GLOW(x + 34, 100, 80, 50, c, 0.5) for x, c in ((590, "#48e0f0"), (820, "#ff5a9a")))
    b += B(620, 150, 160, 140, "#241a38", 4, 3) + "".join(E(x, y, r, r, "#120c20") + E(x, y, r * 0.8, r * 0.8, "#4a3a68") + E(x, y, r * 0.3, r * 0.3, "#120c20") for x, y, r in ((660, 176, 18), (740, 176, 18), (660, 230, 28), (740, 230, 28)))
    b += V("M900,212 q0,-14 16,-14 h140 q16,0 16,14 v78 h-172 Z", "#7a2a5a", 5, 4) + GR(0, FL, W, 74, [(0, "#1a0e2c", 1), (0.3, "#4a2468", 1), (1, "#26123c", 1)]) + F(0, FL - 2, W, 3, INK)
    A.layer("l_party", W, b)

    # ================================================================ El camerino / The dressing room
    rng = random.Random(44)
    W = 1000
    b = GR(0, 0, W, FL, [(0, "#3a3238", 1), (0.6, "#6a5a58", 1), (1, "#4a3e40", 1)]) + "".join(E(rng.uniform(0, W), rng.uniform(10, 240), rng.uniform(14, 44), rng.uniform(6, 20), "#3a3034", 0.35) for _ in range(30))
    b += B(30, 40, 6, 250, "#8a8a94") + B(150, 40, 6, 250, "#8a8a94") + B(26, 40, 134, 5, "#a8a8b4") + "".join(V("M%d,46 q-10,4 -10,20 v100 q14,6 30,0 v-100 q0,-16 -10,-20 Z" % (x + 8), c, 3, 2) + S("M%d,46 v-6" % (x + 12), "#c8c8d4", 1.6) for x, c in ((40, "#6a3aa8"), (66, "#a83a5a"), (92, "#d8b84a"), (118, "#2a2a3a")))
    b += "".join("<g transform='rotate(%d %d %d)'>%s</g>" % (a, x, y, F(x, y, 52, 72, c) + E(x + 26, y + 28, 15, 17, dk(c, 0.5)) + F(x + 6, y + 52, 40, 7, "#f4ecd8") + F(x + 12, y + 63, 28, 3, "#f4ecd8") + P("M%d,%d l-16,0 l16,-20 Z" % (x + 52, y + 72), "#5a4c4c")) for x, y, a, c in ((190, 60, -3, "#8a4ac0"), (252, 76, 4, "#c84a6a"), (820, 60, -5, "#4a8ab0")))
    b += B(360, 24, 300, 172, "#8a6a4a", 5, 4) + F(374, 38, 272, 146, "#2e3038")      # el espejo: el reflejo lo pone el juego / the mirror: the game paints the reflection
    b += "<g transform='translate(0 -46)'>" + B(330, 214, 360, 9, "#7a5a40", 3, 2) + B(342, 223, 336, 112, "#5a4030", 4, 3, "".join(F(342 + q * 112, 223, 2, 66, "#3e2a20") for q in range(1, 3)))
    b += "".join("<g transform='rotate(%d %d %d)'>" % (a, x, y) + V("M%g,%g v%g q0,-4 3,-6 v-8 h5 v8 q3,2 3,6 v%g Z" % (x - 5.5, y, -(h - 14), h - 14), c, 2, 1, 0.3, 0.5) + F(x - 5, y - h * 0.4, 10, 8, "#e8dcc0") + "</g>" for x, y, c, h, a in ((380, 214, "#48784a", 34, 0), (398, 214, "#8a4a2a", 28, 0), (640, 214, "#48784a", 32, 0), (612, 212, "#c8ccd8", 30, -86)))
    b += "".join(V("M%d,214 v-14 h11 v14 Z" % x, "#e08a3a", 1, 1, 0.3, 0.4) + F(x - 0.6, 196, 12.4, 5, "#f0ece4") + F(x + 1, 204, 9, 5, "#f4f0e8") for x in (436, 450)) + "".join(E(466 + q * 5, 212 - q % 2, 2, 1.4, "#f0f0f4") for q in range(5)) + V("M520,214 q-6,-12 4,-20 h12 q10,8 4,20 Z", "#6a5a78", 2, 1) + "".join(S("M%d,194 q%d,-10 %d,-18" % (526, d, d * 1.6), "#6a6a4a", 1.4) + E(526 + d * 1.6, 175, 4, 3, "#8a6a4a") for d in (-7, 0, 7)) + "</g>"
    b += boards(W, "#4a3a38", rng)
    A.layer("l_dressing", W, b)

    # ================================================================ La sala vacía / The empty venue
    rng = random.Random(45)
    W = 1300
    b = GR(0, -80, W, 460, [(0, "#08070e", 1), (0.5, "#17131f", 1), (1, "#0e0c14", 1)])
    for x in range(420, W, 150):     # palcos y columnas al fondo / boxes and columns at the back
        b += B(x, -80, 20, 380, "#241c2c", 4, 3) + V("M%d,60 h118 v34 q-59,14 -118,0 Z" % (x + 26), "#3a2430", 4, 3, 0.3, 0.2) + F(x + 26, 58, 118, 4, "#6a5030") + P("M%d,58 v-40 q59,-34 118,0 v40 Z" % (x + 26), "#0c0a12") + V("M%d,170 h118 v34 q-59,14 -118,0 Z" % (x + 26), "#3a2430", 4, 3, 0.3, 0.2) + F(x + 26, 168, 118, 4, "#6a5030") + P("M%d,168 v-36 q59,-30 118,0 v36 Z" % (x + 26), "#0c0a12")
    b += "".join(V("M%d,-80 h34 q6,180 -4,392 h-30 Z" % x, "#6a1e2e", 6, 3, 0.4, 0.16, S("M%d,-80 q4,200 -2,392" % (x + 12), "#4a121e", 3)) for x in range(-20, 240, 30))      # telón / curtain
    b += "".join(V("M%d,-80 h44 v60 q-22,22 -44,0 Z" % x, "#7a2434", 4, 3, 0.4, 0.2) + F(x, -24, 44, 3, "#a8842c") for x in range(-10, 420, 44))
    b += B(-20, 304, 480, 80, "#4a3424", 5, 4, "".join(F(x, 304, 1.6, 80, "#2e2016") for x in range(0, 470, 30))) + F(-20, 304, 480, 5, "#7a5a3c") + "".join(E(x, 316, 4, 3, "#e8c870", 0.5) for x in range(20, 450, 40)) + F(460, 344, W, 60, "#141019")
    b += B(250, 252, 60, 52, "#1c1a24", 4, 3) + E(280, 278, 17, 17, "#0e0c14") + E(280, 278, 13, 13, "#3a3644") + E(280, 278, 5, 5, "#0e0c14") + B(130, 236, 54, 68, "#1c1a24", 4, 3) + E(157, 254, 11, 11, "#3a3644") + E(157, 282, 14, 14, "#3a3644")
    b += "".join(E(rng.uniform(460, 1280), rng.uniform(348, 372), 2, 1.2, rng.choice(["#a88a3a", "#8a3a4a", "#3a6a8a", "#5a7a4a"])) for _ in range(160)) + "".join(F(rng.uniform(300, 450), 303, 3, 1.6, rng.choice(["#e8c050", "#d85a7a", "#5ab0d8"])) for _ in range(16))
    A.layer("l_hall", W, b, "opaque", -80, 460)
    b = V("M8,0 v-34 q-2,-6 -8,-6 h-20 q-4,0 -4,5 h20 v35 Z", "#7a2a3a", 3, 2, 0.35, 0.25) + V("M2,-36 q-4,-40 6,-46 q10,2 8,46 Z", "#8a3444", 3, 2, 0.35, 0.3) + F(-12, 0, 18, 3, "#2a2430") + B(-22, -46, 26, 4, "#5a4030", 1, 1)
    prop("l_seat", -28, -86, 48, 92, b)
    b = S("M0,-70 L0,-6", "#a8824a", 3) + V("M-9,-8 h18 l4,14 h-26 Z", "#c8a050", 2, 2, 0.3, 0.2, "".join(S("M%d,-6 l%d,12" % (x, x // 3), "#8a6a2c", 1) for x in range(-8, 10, 4)))
    prop("l_broom", -15, -72, 30, 80, b)


def svinho(A, K, bricks, bubble, stars):
    F, P, S, E, V, GR, GLOW, clip, mix, dk, lt, INK = A.F, A.P, A.S, A.E, A.V, A.GR, A.GLOW, A.clip, A.mix, A.dk, A.lt, A.INK
    B, boards, window, door, prop, frame, tree = (K[k] for k in "B boards window door prop frame tree".split())

    # El balón / The ball
    b = V("M0,-12 a12,12 0 1 0 0.1,0 Z", "#f0eef4", 4, 3, 0.26, 0.5, P("M0,-5 l5,3.6 l-2,6 h-6 l-2,-6 Z", "#26242e") + "".join("<g transform='rotate(%d)'>%s</g>" % (a, P("M-4,-13 h8 l-1.4,4 h-5.2 Z", "#26242e") + S("M0,-9 V-5", "#26242e", 1.2)) for a in range(0, 360, 72)))
    prop("v_ball", -14, -14, 28, 28, b)
    b = S("M0,-54 V66", "#8a8e9a", 5) + S("M-1.4,-54 V66", "#dce0ea", 1.4) + V("M-11,-60 h22 q3,0 3,4 q-3,5 -14,5 q-11,0 -14,-5 q0,-4 3,-4 Z", "#5a4a44", 2, 1) + S("M-7,-52 L0,-26 M7,-52 L0,-26", "#8a8e9a", 2.6) + F(-5, -3, 10, 5, "#3a3440") + F(-3, 64, 6, 5, "#26242e")
    prop("v_crutch", -16, -62, 32, 134, b)

    # ================================================================ La plaza, con sol y con lluvia / The square, in the sun and in the rain
    for wet in (0, 1):
        rng = random.Random(51)
        W = 1200
        sky = [(0, "#7ab8e8", 1), (0.6, "#c8e4f0", 1), (1, "#f0e0b8", 1)] if not wet else [(0, "#3e4656", 1), (0.6, "#6a7280", 1), (1, "#7a7c84", 1)]
        q = (lambda c: c) if not wet else (lambda c: mix(c, "#4e5666", 0.55))
        b = GR(0, 0, W, 360, sky) + ("" if wet else GLOW(220, 60, 200, 120, "#fff8d8", 0.8))
        b += "".join(E(x + k * 24, y + (k % 2) * 6, 26, 12, "#ffffff" if not wet else "#4a5262", 0.7) for x, y in ((140, 60), (560, 44), (900, 70)) for k in range(4))
        x = 0
        for i, c in enumerate(("#e8b45a", "#e88a6a", "#6ab0a0", "#e8d088", "#c87a9a", "#7aa0d0", "#e8a070", "#8ac07a")):
            w, h = 150, 150 + (i * 47) % 60
            c = q(c)
            b += B(x, 262 - h, w, h + 30, c, 5, 4) + V("M%d,%d l%d,-26 h%d l%d,26 Z" % (x - 6, 262 - h, 14, w - 16, 14), q("#b0503c"), 3, 3, 0.3, 0.2, "".join(F(x - 6 + k * 9, 230 - h, 1.6, 40, q("#7a3428")) for k in range(18)))
            for r in range(2):
                for k in range(3):
                    wx, wy = x + 16 + k * 44, 276 - h + r * 56
                    b += B(wx, wy, 28, 38, q("#f4ece0")) + GR(wx + 3, wy + 3, 22, 32, [(0, q("#5a7a90"), 1), (1, q("#8aaab8"), 1)]) + F(wx + 13, wy + 3, 2, 32, q("#f4ece0")) + B(wx - 8, wy, 7, 38, q("#4a7a6a"), 1, 1) + B(wx + 29, wy, 7, 38, q("#4a7a6a"), 1, 1) + (B(wx - 3, wy + 40, 34, 7, q("#8a5a3a"), 1, 1) + "".join(E(wx + z * 7, wy + 38, 4, 4, q(rng.choice(["#e84a5a", "#f0c040", "#f0f0f0"]))) for z in range(5)) if (k + r) % 2 == 0 else "")
            x += w
        b += "".join(S("M%d,%d Q%d,%d %d,%d" % (x, 60, x + 75, 86, x + 150, 60), "#4a4a50", 1.2) + "".join(P("M%d,%d l12,0 l-6,14 Z" % (x + 8 + z * 20, 66 + (18 - abs(z - 3) * 5)), q(("#2c9a58", "#f0cc48", "#2a50a8")[z % 3])) for z in range(7)) for x in range(0, W, 300)) if not wet else ""
        # La tapia con la portería pintada / The wall with the painted goal
        c = q("#d8c8a8")
        b += B(420, 150, 360, 140, c, 5, 4) + "".join(E(rng.uniform(430, 770), rng.uniform(160, 280), rng.uniform(10, 30), rng.uniform(5, 14), dk(c, 0.15), 0.5) for _ in range(12)) + S("M470,290 V172 H730 V290", "#fffdf4", 6, 0.85 if not wet else 0.45) + "".join(E(x_, y_, 12, 12, dk(c, 0.22), 0.6) for x_, y_ in ((520, 200), (640, 190), (690, 236), (580, 226)))
        b += tree(1010, 288, 250, q("#6a4a38"), random.Random(5), [q(z) for z in ("#5a9a48", "#6ab058", "#4a8840")] if not wet else None, 18)
        b += GR(0, FL, W, 74, [(0, q("#a8906a"), 1), (0.3, q("#d8c090"), 1), (1, q("#b09a70"), 1)]) + F(0, FL - 2, W, 3, INK)
        A.layer("v_plaza%d" % wet, W, b)

    # ================================================================ La cantera / The academy
    rng = random.Random(52)
    W = 1200
    b = GR(0, 0, W, 360, [(0, "#88b0d8", 1), (0.5, "#cfe0e8", 1), (1, "#d8e4c8", 1)]) + "".join(E(x + k * 26, y + (k % 2) * 6, 30, 12, "#ffffff", 0.75) for x, y in ((80, 70), (430, 50), (820, 76)) for k in range(5))
    b += "".join(E(x, 216 + (x * 7) % 11, 40, 32, "#5a8a58") + E(x - 8, 204 + (x * 7) % 11, 22, 16, "#6a9c64") for x in range(0, W + 40, 36))
    b += B(560, 96, 300, 130, "#e4e0dc", 6, 5) + B(548, 88, 324, 12, "#3a6a88", 3, 2) + "".join(B(580 + k * 54, 120, 38, 34, "#4a6a80") + S("M%d,150 l14,-24" % (586 + k * 54), "#c8e0f0", 2, 0.6) for k in range(5)) + V("M700,180 l12,-6 h22 l12,6 v20 q-10,14 -23,20 q-13,-6 -23,-20 Z", "#3a8aa8", 3, 2) + F(714, 184, 18, 5, "#f0cc48")
    b += "".join(F(x, 170, 3, 118, "#5a6a70") for x in range(20, W, 80)) + "".join(S("M%d,232 l58,-58 M%d,232 l-58,-58" % (x, x), "#7a8a90", 0.9, 0.5) for x in range(-60, W + 80, 14)) + F(0, 172, W, 2, "#8a9aa0")
    b += S("M240,290 V150 H420 V290", "#f4f4f8", 7) + S("M240,290 V150 H420 V290", "#a8b0bc", 1.4) + "".join(S("M%d,154 V288" % x, "#ffffff", 0.9, 0.6) for x in range(250, 420, 11)) + "".join(S("M244,%d H416" % y, "#ffffff", 0.9, 0.6) for y in range(160, 288, 11))
    b += "".join(V("M%d,286 l7,-26 h4 l7,26 Z" % x, "#e8743a", 1, 1) + F(x + 4, 272, 10, 3, "#fff") for x in (470, 500, 530, 930, 960)) + GR(0, FL - 24, W, 24, [(0, "#6aa050", 1), (1, "#4e8a40", 1)]) + GR(0, FL, W, 74, [(0, "#4e8a40", 1), (1, "#6aa850", 1)])
    A.layer("v_academy", W, b)

    # ================================================================ El estadio, lleno y vacío / The stadium, full and empty
    for full in (1, 0):
        rng = random.Random(53)
        W = 1300
        b = GR(0, -80, W, 460, [(0, "#0a1030", 1), (0.5, "#1c2a58", 1), (1, "#142044", 1)]) if full else GR(0, -80, W, 460, [(0, "#070a16", 1), (0.5, "#12182c", 1), (1, "#0c1020", 1)])
        for r in range(17):        # gradas / stands
            y = 26 + r * 10.4
            c = mix("#2a3454", "#46547c", r / 17) if full else mix("#161c30", "#283050", r / 17)
            b += F(0, y, W, 11, c) + F(0, y, W, 1.4, lt(c, 0.12))
            for k in range(int(W / 11)):
                x = k * 11 + (r % 2) * 5
                if (k + 4) % 24 < 2:
                    b += F(x, y + 1, 11, 10, lt(c, 0.07))       # escaleras / aisles
                elif full:
                    q = rng.choice(["#3a8aa8", "#3a8aa8", "#e4ecf4", "#c88a6a", "#e8b890", "#26304c", "#f0cc48"])
                    b += E(x + 5, y + 4 + rng.uniform(-1, 1), 3, 3.4, rng.choice(["#e8b890", "#b07850", "#8a5a3c", "#f0c8a8"])) + F(x + 1.6, y + 7, 7, 4, q)
                else:
                    b += F(x + 1, y + 3, 8.4, 5.4, lt(c, 0.14)) + F(x + 1, y + 7, 8.4, 1.6, dk(c, 0.3))
        b += F(0, 14, W, 13, "#26304c" if full else "#10162a") + F(0, 12, W, 3, "#5a6a98" if full else "#26304a")
        for x in (90, 740):        # focos / floodlights
            b += B(x, -60, 10, 80, "#3a4468") + B(x - 40, -74, 90, 40, "#4a5680", 3, 3) + "".join(E(x - 31 + (k % 6) * 14, -65 + (k // 6) * 13, 5, 5, "#f8fcff" if full else "#2a3452") for k in range(18)) + (GLOW(x + 5, -54, 240, 160, "#dcecff", 0.6) if full else "")
        b += B(420, 28, 150, 62, "#14182a", 4, 3) + F(426, 34, 138, 50, "#0a0e1c")       # marcador / scoreboard
        # Vallas publicitarias / Advertising boards
        b += "".join(B(x, 204, 128, 30, c if full else mix(c, "#0c1020", 0.72), 2, 2) + "".join(F(x + 14 + k * 17, 212, 11, 14, "#ffffff" if full else "#3a425c", 0.9) for k in range(6)) for x, c in zip(range(0, W, 130), ["#c83a4a", "#e8b83a", "#2a7ac8", "#3aa070", "#7a4ac8"] * 2))
        g1, g2 = ("#3e9a4c", "#48aa56") if full else ("#1c4630", "#225238")
        b += F(0, 234, W, 160, g1) + "".join(P("M%d,234 h65 l%d,150 h-90 Z" % (x, (x - 650) * 0.12), g2) for x in range(0, W, 130)) + F(0, 238, W, 2.4, "#f0f8f0", 0.8 if full else 0.35) + S("M650,240 V384", "#f0f8f0", 2.4, 0.8 if full else 0.35)
        A.layer("v_stadium%d" % full, W, b, "opaque", -80, 460)
    # La portería, de lado / The goal, from the side
    b = "".join(S("M%g,%g L%g,%g" % (0 + k * 5.4, -92 + k * 4, 0 + k * 5.4, 0), "#dce4f0", 0.9, 0.55) for k in range(1, 11)) + "".join(S("M0,%g L%g,%g" % (-92 + k * 9.2, 58, -50 + k * 5), "#dce4f0", 0.9, 0.55) for k in range(1, 10)) + S("M0,-92 L30,-92 L58,-50 V0", "#a8b0c4", 2.4) + S("M0,2 V-94", "#f4f8ff", 5.4) + S("M-1.6,2 V-94", "#ffffff", 1.4) + F(-4, 0, 66, 3, "#f0f8f0", 0.6)
    A.ART["v_goal"] = (-6, -98, 72, 104, b, "clear")

    # ================================================================ El hospital / The hospital
    rng = random.Random(54)
    W = 1100
    b = GR(0, 0, W, FL, [(0, "#8aa4a8", 1), (0.5, "#cfe0de", 1), (1, "#a8bcbc", 1)]) + F(0, 178, W, 108, "#8ab4a8") + F(0, 174, W, 6, "#e8f0ec") + F(0, 190, W, 8, "#5a9488")
    for x in (40, 620):
        b += B(x, 60, 92, 226, "#d8e0e0", 4, 3) + B(x + 26, 84, 40, 46, "#7a9aa4") + S("M%d,124 l22,-34" % (x + 32), "#d8ecf0", 2, 0.7) + B(x + 78, 170, 5, 22, "#8a969c") + B(x + 104, 80, 26, 20, "#4a8aa0", 2, 1) + F(x + 109, 87, 16, 3, "#fff") + F(x + 115, 82, 4, 14, "#fff")
    # La radiografía, encendida / The X-ray, lit
    b += B(210, 62, 130, 104, "#8a969c", 4, 3) + F(218, 70, 114, 88, "#dcf0ff") + F(222, 74, 50, 80, "#16283c") + F(278, 74, 50, 80, "#16283c") + "".join(S("M%d,76 q-4,20 0,34" % x, "#a8d0ec", 8) + E(x - 4, 112, 7, 6, "#c8e4f8") + E(x + 5, 112, 7, 6, "#c8e4f8") + S("M%d,120 q3,16 0,32" % (x - 2), "#a8d0ec", 7) + S("M%d,120 q2,16 0,32" % (x + 7), "#7aa8c8", 3) for x in (244, 300)) + S("M288,96 l8,6 -4,6 12,5 -5,7 10,4", "#ff5a5a", 2.6) + GLOW(275, 114, 130, 90, "#c8e8ff", 0.35)
    b += B(440, 66, 120, 78, "#2a2e38", 4, 4) + F(447, 73, 106, 64, "#0e1420") + S("M500,66 V40", "#5a6068", 4)       # la tele / the telly
    b += "".join(B(410 + k * 44, 236, 40, 8, "#4a8aa0", 2, 2) + B(410 + k * 44, 200, 40, 32, "#5a9ab0", 2, 2) + F(414 + k * 44, 244, 4, 44, "#6a747a") + F(442 + k * 44, 244, 4, 44, "#6a747a") for k in range(4))
    b += frame(790, 70, 70, 84, "#b8c4c4", F(790, 70, 70, 84, "#f0ece0") + E(825, 100, 12, 14, "#d8a890") + P("M806,140 q19,-28 38,0 v14 h-38 Z", "#4a8aa0"), False) + B(910, 150, 60, 40, "#f4f4f0", 2, 2) + V("M930,150 q-4,-16 2,-22 h18 q6,6 2,22 Z", "#7ab0c8", 2, 1) + "".join(E(940 + d, 122 - abs(d) * 0.3, 6, 6, c) for d, c in ((-12, "#e88aa0"), (0, "#f0d070"), (12, "#e88aa0")))
    b += "".join(B(x, 4, 110, 8, "#d8e4e4") + F(x + 4, 11, 102, 4, "#ffffff") + GLOW(x + 55, 22, 140, 66, "#ffffff", 0.4) for x in range(60, W, 260)) + GR(0, FL, W, 74, [(0, "#6a8488", 1), (0.3, "#b4c8c8", 1), (1, "#8aa0a2", 1)]) + F(0, FL - 2, W, 3, INK)
    A.layer("v_hospital", W, b)


def superk(A, K, bricks, stars):
    F, P, S, E, V, GR, GLOW, clip, mix, dk, lt, INK = A.F, A.P, A.S, A.E, A.V, A.GR, A.GLOW, A.clip, A.mix, A.dk, A.lt, A.INK
    B, boards, window, door, frame, prop, tree, paper = (K[k] for k in "B boards window door frame prop tree paper".split())

    # ================================================================ El parque / The park
    rng = random.Random(61)
    W = 1200
    b = GR(0, 0, W, 360, [(0, "#6ab0ec", 1), (0.6, "#c0e2f4", 1), (1, "#d8ecd0", 1)]) + "".join(E(x + k * 28, y + (k % 2) * 7, 32, 14, "#ffffff", 0.85) for x, y in ((60, 60), (380, 84), (700, 50), (980, 90)) for k in range(5)) + GLOW(560, 40, 200, 120, "#fffbe0", 0.7)
    b += "".join(F(x, 200 - h, w, h + 40, "#a8bcd0") + "".join(F(x + 6 + i * 11, 208 - h + j * 13, 5, 7, "#c8d8e4") for i in range(int(w / 11) - 1) for j in range(int(h / 13))) for x, w, h in ((40, 60, 90), (110, 44, 120), (640, 70, 100), (720, 50, 70), (1040, 80, 110)))
    b += "".join(E(x, 226 + (x * 5) % 12, 44, 38, "#5aa050") + E(x - 10, 212 + (x * 5) % 12, 24, 18, "#6cb45e") for x in range(0, W + 40, 42)) + F(0, 244, W, 50, "#6cb052")
    for x, h in ((130, 260), (610, 250), (1090, 266)):
        b += tree(x, 288, h, "#7a5236", random.Random(x), ["#4a9844", "#5aac50", "#6cbc5e", "#3e8a3c"], 20)
    b += S("M300,288 L330,140 L360,288 M430,288 L460,140 L490,288 M326,142 H464", "#d8484a", 6) + S("M300,288 L330,140 M326,140 H464", "#f08a80", 1.4) + S("M370,142 L362,236 M388,142 L380,236 M414,142 V238 M432,142 V238", "#8a8a94", 1.4) + B(356, 234, 32, 6, "#f0b83a", 2, 1) + B(408, 236, 32, 6, "#48a0d8", 2, 1)       # columpios / swings
    b += V("M760,288 L772,150 h34 L800,288 Z", "#48a0d8", 3, 3) + V("M800,156 q60,40 96,132 h-22 q-34,-80 -78,-104 Z", "#f0b83a", 4, 3) + S("M770,146 q18,-34 36,0", "#d8484a", 5) + "".join(F(766 - k * 0.6, 170 + k * 20, 34, 3, "#2a6a98") for k in range(6))
    b += GR(0, FL, W, 74, [(0, "#5a9c46", 1), (0.3, "#7cc062", 1), (1, "#5a9c46", 1)])
    A.layer("u_park", W, b)
    b = V("M0,-30 q15,1 15,17 q-2,14 -15,20 q-13,-6 -15,-20 q0,-16 15,-17 Z", "#e8384a", 4, 3, 0.3, 0.35, E(-6, -20, 3, 5, "#ffc0c0")) + P("M-3,7 h6 l2,5 h-10 Z", "#b8283a") + S("M0,12 q6,14 -2,26 t2,22", "#f4f0ec", 1.2)
    prop("u_balloon", -18, -33, 36, 96, b)

    # ================================================================ La calle nevada / The snowy street
    rng = random.Random(62)
    W = 1300
    b = GR(0, 0, W, 360, [(0, "#101a34", 1), (0.6, "#2a3858", 1), (1, "#4a5878", 1)])
    for x0, w, c in ((0, 330, "#4a4258"), (330, 300, "#3e4a5e"), (630, 340, "#54464e"), (970, 330, "#404a56")):
        b += bricks(x0, -10, w, 300, c, rng, 22, 10) + GR(x0, -10, w, 300, [(0, "#0c1428", 0.6), (1, "#0c1428", 0.1)]) + F(x0 + w - 4, -10, 4, 300, "#1a1e30")
        for k in range(2):
            x, lit = x0 + 34 + k * 150, rng.random() < 0.6
            b += B(x, 24, 74, 84, "#7a7488") + GR(x + 5, 29, 64, 74, [(0, "#f0c070" if lit else "#16203c", 1), (1, "#d89850" if lit else "#22304e", 1)]) + F(x + 35, 29, 4, 74, "#7a7488") + (P("M%d,103 v-26 q8,-14 16,0 v26 Z M%d,103 v-20 q7,-12 14,0 v20 Z" % (x + 12, x + 44), "#7a4a2e", 0.8) if lit else "") + B(x - 6, 108, 86, 7, "#8a8498") + E(x + 37, 108, 42, 4, "#f0f4fc") + (GLOW(x + 37, 66, 90, 80, "#ffc878", 0.25) if lit else "")
    for x in (268, 900):       # portales donde duermen / doorways they sleep in
        b += B(x, 130, 92, 160, "#2e2a3a", 4, 3) + GR(x + 8, 138, 76, 150, [(0, "#141424", 1), (1, "#2a2a40", 1)])
    b += "".join(B(x, 20, 6, 268, "#26283a") + V("M%d,18 l-8,-16 h24 l-8,16 Z" % (x - 1), "#ffe8b0", 2, 2) + E(x + 3, 2, 15, 4, "#f0f4fc") + GLOW(x + 3, 14, 110, 90, "#ffdc98", 0.55) for x in (190, 600, 1020))
    b += GR(0, FL - 14, W, 90, [(0, "#a8b8d4", 1), (0.3, "#dce6f6", 1), (1, "#a0b0cc", 1)]) + "".join(E(rng.uniform(0, W), rng.uniform(276, 290), rng.uniform(20, 60), rng.uniform(4, 9), "#e8f0fc") for _ in range(40))
    A.layer("u_snow", W, b)
    b = B(-24, -52, 48, 56, "#5a4038", 5, 3, "".join(F(-24, y, 48, 2.4, "#3a2822") for y in (-38, -16)) + "".join(E(rng.uniform(-20, 20), rng.uniform(-48, 0), 2.6, 3.4, "#f08a30", 0.8) for _ in range(9))) + E(0, -52, 24, 5, "#2a1a16") + E(0, -52, 18, 3, "#f8b040")
    prop("u_barrel", -28, -60, 56, 68, b)
    b = V("M-8,-8 h16 l-2,16 h-12 Z", "#e8e4dc", 2, 1) + F(-7.4, -3, 14.6, 5, "#c84a3a") + E(0, -8, 8, 2.4, "#c88a4a")
    prop("u_cup", -10, -12, 20, 22, b)
    # tenedor, agarrado por el mango / a fork, held by its handle
    b = S("M0,7 V-9", INK, 3) + S("M-2.2,-15 V-11 Q-2.2,-8 0,-8 Q2.2,-8 2.2,-11 V-15 M0,-15 V-8", INK, 2.6) + S("M0,7 V-9", "#c8ccd4", 1.5) + S("M-2.2,-15 V-11 Q-2.2,-8 0,-8 Q2.2,-8 2.2,-11 V-15 M0,-15 V-8", "#dce0e8", 1)
    prop("u_fork", -6, -19, 12, 29, b)

    # ================================================================ El incendio / The fire
    rng = random.Random(63)
    W = 1100
    b = GR(0, 0, W, FL, [(0, "#1c0c10", 1), (0.5, "#6a2418", 1), (1, "#a83c1c", 1)]) + "".join(F(x, 0, 18, FL, "#3a1612", 0.5) for x in range(0, W, 44))
    for x in (70, 420, 800):
        b += B(x - 9, 84, 112, 206, "#2a1412", 4, 3) + GR(x, 92, 94, 196, [(0, "#f8b03a", 1), (0.5, "#f07a24", 1), (1, "#d84818", 1)]) + "".join(P("M%d,288 q-8,-%d 10,-%d q-2,26 12,34 q10,-20 6,-40 q22,40 8,%d Z" % (x + k * 26, 60 + k * 14, 120 + (k * 37) % 50, 60), "#fff0a0", 0.7) for k in range(3))
    for x in (230, 610, 960):
        b += "<g transform='rotate(%d %d 80)'>%s</g>" % (rng.randint(-14, 14), x, frame(x, 70, 74, 58, "#3a2018", F(x, 70, 74, 58, "#5a3020"))) + B(x - 10, 196, 110, 94, "#34180f", 4, 3) + "".join(E(x + rng.uniform(0, 90), 196 + rng.uniform(0, 80), 5, 2, "#ff9a3a", 0.8) for _ in range(10))
    b += "".join("<g transform='rotate(%d %d %d)'>%s</g>" % (a, x, y, B(x, y, 210, 17, "#241010", 4, 3) + "".join(E(x + rng.uniform(6, 200), y + rng.uniform(3, 14), 5, 1.6, "#ff8a30") for _ in range(12))) for x, y, a in ((150, 18, 9), (520, 40, -12), (840, 14, 14)))
    b += "".join(E(rng.uniform(0, W), rng.uniform(-10, 50), rng.uniform(40, 90), rng.uniform(14, 34), "#140a10", 0.45) for _ in range(40)) + GR(0, FL, W, 74, [(0, "#3a1410", 1), (1, "#1c0a0c", 1)])
    A.layer("u_fire", W, b)

    # ================================================================ La plaza que aplaude / The square that applauds
    rng = random.Random(64)
    W = 1200
    b = GR(0, 0, W, 360, [(0, "#7ab4e4", 1), (0.6, "#d8e8f0", 1), (1, "#e8e0d0", 1)])
    b += B(300, 40, 420, 260, "#e0d8c8", 7, 5) + V("M286,42 L510,-30 L734,42 Z", "#c8bca4", 5, 4) + E(510, 16, 20, 20, "#a89c84") + E(510, 16, 17, 17, "#f4f0e4") + S("M510,16 V4 M510,16 l8,5", INK, 2) + "".join(B(x, 70, 26, 220, "#f0eadc", 6, 3) + B(x - 5, 62, 36, 9, "#f0eadc", 2, 2) for x in range(330, 720, 74)) + "".join(GR(x, 90, 36, 90, [(0, "#4a6480", 1), (1, "#88a4b8", 1)]) for x in range(362, 660, 74))
    for x0, c in ((0, "#c89a78"), (150, "#d8b48a"), (734, "#b88a80"), (890, "#c8a890"), (1046, "#d0a078")):
        b += B(x0, 60, 154, 230, c, 5, 4) + "".join(B(x0 + 14 + i * 46, 78 + j * 62, 30, 42, "#f0e8dc") + GR(x0 + 17 + i * 46, 81 + j * 62, 24, 36, [(0, "#5a7c98", 1), (1, "#a0b8c4", 1)]) for i in range(3) for j in range(3))
    b += "".join(S("M%d,44 Q%d,84 %d,44" % (x, x + 100, x + 200), "#5a5a60", 1.4) + "".join(P("M%g,%g l14,1 l-7,17 Z" % (x + 14 + z * 23, 51 + 18 * math.sin(math.pi * (z + 0.6) / 8)), ("#e8484a", "#f0c040", "#48a0d8", "#5ac080")[z % 4]) for z in range(8)) for x in range(0, W, 200))
    b += "".join("<g>" + S("M%d,70 V120" % x, "#8a7a5a", 3) + V("M%d,72 h44 v26 l-22,-8 l-22,8 Z" % (x + 2), c, 2, 2) + "</g>" for x, c in ((262, "#c8384a"), (728, "#3a5aa8"))) + GR(0, FL, W, 74, [(0, "#a89c88", 1), (0.3, "#d8ccb8", 1), (1, "#a89c88", 1)])
    A.layer("u_square", W, b)

    # ================================================================ Su piso, y la fachada / His flat, and the facade
    rng = random.Random(65)
    W = 900
    b = paper(W, "#4e5868", "none", rng) + "".join(F(x, 0, 1, FL, "#465060") for x in range(0, W, 18))
    b += B(0, 60, 210, 80, "#6a7484", 4, 3) + "".join(B(8 + i * 51, 68, 44, 64, "#76808f", -2, -2) + E(46 + i * 51, 116, 2.4, 2.4, "#c8d0dc") for i in range(4)) + B(0, 196, 216, 9, "#8a8e98", 3, 2) + B(0, 205, 210, 86, "#5e6878", 4, 3)
    b += B(40, 160, 62, 36, "#c8ccd4", 4, 3) + F(46, 166, 36, 24, "#1a2030") + F(86, 168, 12, 5, "#48e0a0") + "".join(E(88 + (i % 3) * 5, 180 + (i // 3) * 5, 1.4, 1.4, INK) for i in range(6)) + V("M150,196 v-22 h16 v22 Z", "#a8503c", 2, 1)
    b += B(236, 84, 78, 206, "#aab0ba", 5, 4) + F(236, 150, 78, 2, INK) + B(304, 104, 5, 30, "#6a7078") + B(304, 164, 5, 44, "#6a7078")
    # Diplomas y medallas, nadie a quien enseñárselos / Certificates and medals, nobody to show them to
    b += "".join(frame(x, y, 48, 38, "#8a6a40", F(x, y, 48, 38, "#f0e8d0") + F(x + 12, y + 12, 24, 2, INK) + F(x + 10, y + 18, 28, 1.4, "#8a8070") + E(x + 24, y + 28, 4, 4, "#d84a4a")) for x, y in ((350, 60), (408, 60), (350, 112), (408, 112), (640, 70))) + "".join(P("M%d,72 l6,0 l5,22 l-6,0 Z M%d,72 l6,0 l-5,22 l-6,0 Z" % (x, x + 6), c) + E(x + 6, 100, 8, 8, "#a8842c") + E(x + 5.4, 99.4, 6, 6, "#f0cc50") for x, c in ((474, "#c8384a"), (500, "#3a5aa8"), (526, "#c8384a"), (552, "#3a8a5a"), (578, "#c8384a")))
    b += B(720, 66, 86, 64, "#3a3e4c", 4, 3) + GR(726, 72, 74, 52, [(0, "#101830", 1), (1, "#2a3654", 1)]) + S("M848,290 V120", "#6a7078", 4) + V("M826,120 h44 l-8,-30 h-28 Z", "#c8b890", 3, 2)
    b += boards(W, "#4a4448", rng)
    A.layer("u_home", W, b)
    b = B(-70, -88, 140, 8, "#8a7a68", 3, 2) + B(-62, -80, 7, 82, "#6a5c4e") + B(55, -80, 7, 82, "#6a5c4e") + E(8, -89, 22, 4, "#c8ccd4") + E(8, -90, 19, 3, "#f0f0f0") + E(6, -92, 10, 3.6, "#c88a4a") + E(14, -92, 5, 3, "#6aa050") + V("M36,-88 v-14 h11 v14 Z", "#a8c8d8", 1, 1, 0.2, 0.5) + B(-46, -92, 22, 5, "#2a2e3a", 1, 1)
    prop("u_table", -74, -106, 148, 110, b)
    CW, CH = 380, 232
    W, H = CW * 5, 230 * 4 + 60
    b = F(0, 0, W, H, "#2a2c40") + bricks(0, 0, W, H, "#3e3a50", rng, 26, 12) + GR(0, 0, W, H, [(0, "#0c1024", 0.55), (1, "#0c1024", 0.2)])
    def fam(x, y, seed):
        """Una familia en su ventana / A family at their window"""
        r = random.Random(seed)
        o = GR(x, y, 300, 155, [(0, "#f8d088", 1), (1, "#d8924a", 1)]) + "".join(F(x + 20 + k * 58, y + 14, 40, 30, "#c88a4e", 0.8) for k in range(5)) + E(x + 150, y + 6, 40, 10, "#fff4cc")
        n = r.randint(3, 5)
        for k in range(n):
            s = r.choice([1.0, 0.94, 0.66, 0.6])
            px = x + 44 + k * (212 / max(1, n - 1))
            c = "#5a3222"
            o += E(px, y + 155 - 84 * s, 17 * s + 3, 19 * s + 3, c) + P("M%g,%g q0,-%g %g,-%g q%g,0 %g,%g Z" % (px - 27 * s, y + 155, 66 * s, 27 * s, 66 * s, 27 * s, 27 * s, 66 * s), c) + (S("M%g,%g q%g,-20 %g,-34" % (px + 18 * s, y + 155 - 46 * s, 12, 26), c, 9 * s) if r.random() < 0.5 else "")
        o += F(x + 50, y + 132, 200, 23, "#8a5230") + "".join(E(x + 76 + k * 30, y + 130, 9, 3, "#f8ecd0") for k in range(6))
        return o
    holes = []
    for i in range(5):
        for j in range(4):
            x, y = 40 + i * CW, 40 + j * CH
            mine = (i, j) == (2, 1)
            b += B(x - 12, y - 12, 324, 179, "#8a8498", 5, 4)
            b += F(x, y, 300, 155, "#000") if mine else fam(x, y, i * 7 + j * 3 + 2)
            b += "" if mine else F(x + 98, y, 5, 155, "#8a8498") + F(x + 198, y, 5, 155, "#8a8498")
            b += B(x - 18, y + 160, 336, 12, "#9a94a8", 3, 2) + ("" if (i + j) % 2 else "".join(B(x + 10 + q * 96, y + 146, 84, 14, "#7a4a3a", 2, 1) + "".join(E(x + 18 + q * 96 + z * 13, y + 144, 7, 6, r_) for z, r_ in enumerate(("#4a7a44", "#d85a6a", "#4a7a44", "#f0c050", "#4a7a44", "#d85a6a"))) for q in range(3)))
    A.ART["u_facade"] = (0, 0, W, H, b, "hole:%d,%d,300,155,0" % (40 + 2 * CW, 40 + CH))
    b = F(0, 0, 300, 155, "#0e1226") + F(98, 0, 5, 155, "#6a6478") + F(198, 0, 5, 155, "#6a6478")
    A.ART["u_dark"] = (0, 0, 300, 155, b, "opaque")


def pinche(A, K, stars):
    F, P, S, E, V, GR, GLOW, clip, mix, dk, lt, INK = A.F, A.P, A.S, A.E, A.V, A.GR, A.GLOW, A.clip, A.mix, A.dk, A.lt, A.INK
    B, boards, window, door, frame, prop, curtain, paper, books = (K[k] for k in "B boards window door frame prop curtain paper books".split())

    # ================================================================ La cocina de casa / The kitchen at home
    rng = random.Random(71)
    W = 1000
    b = GR(0, 0, W, FL, [(0, "#f0d8a0", 1), (1, "#f8ecc8", 1)]) + "".join(F(x, 150, 24, 24, ("#f4f0e4", "#e8a870")[(x // 25 + y) % 2]) if y == 0 else F(x, 175, 24, 24, ("#f4f0e4", "#e8a870")[(x // 25 + y) % 2]) for y in (0, 1) for x in range(0, W, 25))
    b += window(380, 40, 130, 96, [(0, "#88c4f0", 1), (1, "#e0f0f0", 1)], "#ffffff", E(480, 60, 11, 11, "#fff8d0") + "".join(E(x, 132, 20, 14, "#7ab860") for x in range(380, 520, 24))) + curtain(362, 26, 36, 116, "#e87a6a") + curtain(490, 26, 36, 116, "#e87a6a", False) + B(354, 20, 182, 7, "#a87a50")
    b += "".join(B(x, 40, 88, 78, "#c88a5a", 4, 3) + B(x + 7, 47, 34, 64, "#d89a68", -2, -2) + B(x + 47, 47, 34, 64, "#d89a68", -2, -2) for x in (30, 124, 600, 694, 880)) + B(240, 96, 104, 6, "#a87a50", 2, 1) + "".join(V("M%d,96 v-%d h%d v%d Z" % (x, h, w, h), c, 2, 1) + F(x + 2, 96 - h * 0.6, w - 4, 6, "#f8f0e0") for x, h, w, c in ((248, 26, 17, "#d85a5a"), (270, 20, 15, "#5a9ac0"), (290, 28, 17, "#6aa860"), (314, 22, 18, "#e8b040")))
    b += S("M548,56 H596", "#8a8a94", 3) + "".join(S("M%d,56 v14" % x, "#8a8a94", 1.6) + E(x, 82 + k * 3, 12 - k * 2, 12 - k * 2, "#4a4a58") + E(x - 2, 80 + k * 3, 6, 6, "#6a6a7a") for k, x in enumerate((554, 576, 594)))
    b += B(0, 200, W, 9, "#f0e8dc", 3, 2) + B(0, 209, W, 82, "#d08a58", 4, 3, "".join(F(x, 209, 2, 82, "#a86a40") for x in range(0, W, 84))) + "".join(E(x + 70, 226, 2.6, 2.6, "#f0e0b0") for x in range(0, W, 84))
    b += B(770, 128, 96, 164, "#e8e4e0", 5, 4) + GR(782, 176, 72, 54, [(0, "#5a2a1a", 1), (1, "#f0a040", 1)]) + S("M778,168 h80", "#8a8a94", 4) + "".join(E(788 + k * 20, 146, 5, 5, "#4a4a58") for k in range(4)) + GLOW(818, 206, 80, 60, "#ffb050", 0.4)
    b += boards(W, "#b88a60", rng)
    A.layer("p_home", W, b)
    b = V("M-24,-14 h48 q-2,24 -24,26 q-22,-2 -24,-26 Z", "#5a9ac0", 5, 4) + E(0, -14, 24, 5, "#3a7a9a") + E(0, -14, 21, 3.8, "#f8e8c0") + E(-6, -15, 8, 2.6, "#fff8e4")
    prop("p_bowl", -28, -22, 56, 38, b)
    b = S("M0,0 V-10", "#c8a070", 3.4) + "".join(S("M0,0 q%d,12 0,22" % d, "#d8dce4", 1.3) for d in (-9, -4, 4, 9))
    prop("p_whisk", -9, -24, 18, 50, b)
    b = B(-34, -8, 68, 10, "#f0e8dc", 2, 1) + V("M-28,-8 v-22 h56 v22 Z", "#f0d098", 4, 3, 0.25, 0.3, F(-28, -20, 56, 4, "#d85a6a")) + V("M-30,-28 q0,-10 8,-10 h44 q8,0 8,10 v4 q-6,8 -12,0 q-6,8 -12,0 q-6,8 -12,0 q-6,8 -12,0 q-6,6 -12,0 Z", "#f8f4f0", 3, 2, 0.15, 0.4) + E(0, -40, 5, 5, "#e83a4a") + S("M0,-44 q3,-7 8,-7", "#4a7a3a", 1.6)
    prop("p_cake", -38, -56, 76, 62, b)
    # la mesa donde trabajan, en primer término / the table they work at, up front
    b = B(-120, 0, 240, 9, "#e8c898", 3, 2, F(-120, 2, 240, 1.4, "#f8e4c0")) + B(-114, 9, 228, 90, "#b87848", 4, 3, "".join(F(x, 9, 1.6, 90, "#94582e") for x in range(-90, 114, 34)))
    prop("p_table", -124, -4, 248, 110, b)

    # ================================================================ El puesto de siempre: se repite sin fin / The same old station: it repeats endlessly
    rng = random.Random(72)
    W = 480
    H = 520
    b = GR(0, -80, W, H, [(0, "#1e2428", 1), (0.35, "#5a666a", 1), (0.7, "#8a9698", 1), (1, "#4a5456", 1)]) + "".join(F(x, 40, 1, 150, "#6e7a7c") for x in range(0, W, 24)) + "".join(F(0, y, W, 1, "#6e7a7c") for y in range(40, 190, 18))
    front = ""                 # el mostrador va aparte: los camareros pasan por detrás / the counter goes apart: the waiters walk behind it
    for x in (0, 240):         # dos puestos por vuelta / two stations per lap
        b += B(x, -40, 240, 34, "#8a9296", 4, 4, "".join(F(x + k * 12, -40, 1.4, 34, "#6a7276") for k in range(20))) + B(x + 30, -6, 180, 20, "#a8b0b4", 4, 3) + F(x + 44, 10, 152, 5, "#fffbe4") + GLOW(x + 120, 30, 190, 90, "#fff6d0", 0.3)       # campana / extractor
        b += B(x + 6, 58, 228, 6, "#b8c0c4", 2, 1) + "".join(S("M%d,64 v12" % (x + 20 + k * 25), "#8a9296", 1.4) for k in range(9))
        b += "".join(E(x + 26 + k * 26, 90 + (k % 2) * 4, 12 - (k % 2) * 2, 12 - (k % 2) * 2, "#3a4044") + E(x + 24 + k * 26, 88 + (k % 2) * 4, 7, 7, "#5a6266") + S("M%d,78 v-8" % (x + 26 + k * 26), "#3a4044", 3) for k in (0, 1)) + "".join(V("M%d,78 h7 l-2,26 h-3 Z" % (x + 196 + k * 12), "#c8d0d4", 1, 1) + F(x + 197.4 + k * 12, 70, 4, 9, "#2a2428") for k in range(3))
        front += F(x - 8, 196, 16, 100, "#5a6466") + "<g transform='translate(0 -22)'>" + B(x - 2, 208, 244, 10, "#c8d0d4", 3, 3) + F(x - 2, 211, 244, 1.4, "#eef4f6") + B(x + 6, 218, 228, 100, "#9aa4a8", 4, 3, F(x + 6, 256, 228, 3, "#7a8488")) + B(x + 20, 226, 90, 24, "#8a9498", -2, -2) + B(x + 130, 226, 90, 24, "#8a9498", -2, -2) + B(x + 98, 200, 88, 9, "#d8b888", 2, 2) + "".join(V("M%d,208 v-22 h20 v22 Z" % (x + 12 + k * 24), c, 2, 1) for k, c in enumerate(("#c8d0d4", "#d8dce0"))) + "".join(E(x + 22 + k * 24, 186, 10, 4, c) for k, c in enumerate(("#d8503a", "#6aa850"))) + B(x + 190, 176, 38, 32, "#4a5256", 3, 2) + E(x + 209, 176, 17, 4, "#2a3034") + "</g>"
    b += F(0, 296, W, 200, "#3a4244") + "".join(F(x - ((y // 26) % 2) * 13, y, 25, 25, ("#6a7274", "#525a5c")[((x // 26) + (y // 26)) % 2]) for y in range(296, 450, 26) for x in range(-26, W + 26, 26)) + F(0, 294, W, 4, INK)
    A.layer("p_line", W, b, "opaque", -80, H)
    prop("p_counter", 0, 140, W, 160, front)
    # cuchillo de cocinero, cogido por el mango: la punta queda a 36 / chef's knife, held by the handle: the tip sits at 36
    b = V("M5,-4 L30,-3.4 Q35,-1 36,3 Q24,7 5,6.6 Z", "#c8d2dc", 1, 1.4, 0.2, 0.7, S("M6,4.6 Q22,5.4 35,2.6", "#f4f8fc", 1.2)) + V("M-12,-3.6 q-3,3 0,6.6 h16 v-7 Z", "#4a2e26", 1, 1, 0.3, 0.3) + F(3, -4.4, 2.6, 9.4, "#8a929c") + "".join(E(x, -0.4, 0.9, 0.9, "#d8c8a0") for x in (-9, -4, 0))
    prop("p_knife", -16, -7, 56, 17, b)
    # verduras a medio cortar, apoyadas en la tabla / half-cut vegetables, resting on the board
    b = V("M-13,0 C-15,-12 -8,-18 1,-17 C10,-17 15,-10 13,0 Z", "#e0503a", 3, 2, 0.28, 0.4, S("M-5,-16 Q-8,-8 -6,0 M5,-17 Q8,-8 6,0", "#a83224", 1.2)) + S("M1,-17 q1,-5 5,-5", "#4a8a3a", 3)
    prop("p_veg0", -17, -25, 34, 28, b)
    b = V("M-14,0 C-15,-10 -8,-14 0,-14 C9,-14 15,-9 14,0 Z", "#f0e6d8", 3, 2, 0.2, 0.4, "".join(S("M%d,0 Q%d,%d 0,%d Q%d,%d %d,0" % (-x, -x, -x, -x, x, -x, x), "#c8a8c0", 1) for x in (4, 8, 11))) + S("M-1,-14 q-1,-4 1,-6", "#b89a6a", 2)
    prop("p_veg1", -18, -23, 36, 26, b)
    b = V("M-15,0 q-2,-11 5,-11 h20 q7,0 5,11 Z", "#5aa048", 3, 2, 0.3, 0.4, "".join(S("M%d,-11 v11" % x, "#3e7a34", 1) for x in (-7, 0, 7)))
    prop("p_veg2", -19, -14, 38, 17, b)
    b = B(-19, -17, 38, 34, "#e4e0d8", 2, 2) + E(0, 0, 14, 14, "#f8f4ec") + "".join(F(math.cos(a) * 11 - 0.7, math.sin(a) * 11 - 0.7, 1.6, 1.6, INK) for a in [i * math.pi / 6 for i in range(12)])
    prop("p_clock", -22, -20, 44, 40, b)

    # ================================================================ La entrada del restaurante / The restaurant's back entrance
    W = 1000
    b = GR(0, 0, W, FL, [(0, "#3a4448", 1), (0.5, "#8a9a9c", 1), (1, "#6a787a", 1)]) + "".join(F(x, 0, 1, FL, "#74848a") for x in range(0, W, 22)) + "".join(F(0, y, W, 1, "#74848a") for y in range(0, FL, 22))
    b += B(60, 60, 130, 230, "#a84a3a", 5, 4) + B(74, 76, 102, 70, "#8a3a2e", -2, -2) + E(125, 100, 17, 17, "#d8e8ec") + E(125, 100, 13, 13, "#8aa8b0") + B(84, 160, 82, 8, "#d8dce0", 2, 1)
    b += "".join(B(260 + k * 48, 70, 44, 220, ("#5a7a8a", "#64849a")[k % 2], 3, 3) + "".join(F(268 + k * 48, 84 + z * 6, 28, 2, "#3a5262") for z in range(3)) + F(294 + k * 48, 170, 4, 14, "#d8dce0") + F(270 + k * 48, 112, 16, 9, "#f0ece0") for k in range(5))
    b += B(540, 70, 120, 90, "#b08a5a", 3, 2) + "".join(F(550 + (k % 4) * 27, 80 + (k // 4) * 38, 22, 30, c) + "".join(F(553 + (k % 4) * 27, 86 + (k // 4) * 38 + z * 5, 15 - z * 2, 1.4, INK) for z in range(4)) for k, c in enumerate(("#f8f4e8", "#f0d890", "#f8f4e8", "#d8e8f0", "#f0c8c0", "#f8f4e8", "#f0d890", "#f8f4e8")))
    b += "".join(S("M%d,96 v-10" % x, "#d8dce0", 2) + V("M%d,98 q-14,10 -12,60 q14,10 28,0 q2,-50 -12,-60 Z" % (x + 2), "#e8e4f0", 4, 3, 0.2, 0.3) for x in (720, 760, 800, 840)) + B(706, 82, 160, 6, "#8a9296", 2, 1) + B(900, 40, 90, 250, "#c8d0d4", 5, 4) + E(945, 110, 20, 20, "#5a6a70") + E(945, 110, 16, 16, "#fff0c0") + GLOW(945, 110, 60, 60, "#fff0c0", 0.5)
    b += "".join(F(x, 8, 120, 6, "#f4fff8") + GLOW(x + 60, 24, 150, 70, "#ecfff4", 0.35) for x in range(80, W, 260)) + F(0, FL, W, 74, "#5a6264")
    A.layer("p_door", W, b)

    # ================================================================ El autobús de noche / The night bus
    rng = random.Random(73)
    W = 1200
    b = GR(0, 0, W, 360, [(0, "#0c1228", 1), (0.7, "#26304e", 1), (1, "#1a2038", 1)])
    x = 0
    while x < W:
        w, h = rng.randint(50, 100), rng.randint(80, 200)
        b += F(x, 230 - h, w, h + 60, "#1a2240") + "".join(F(x + 7 + i * 11, 238 - h + j * 13, 5, 7, rng.choice(["#f0c878", "#f8e0a0", "#88a8d8"])) for i in range(int(w / 11) - 1) for j in range(int(h / 13)) if rng.random() < 0.3)
        x += w + rng.randint(0, 16)
    b += "".join(B(x, 60, 4, 240, "#101628") + E(x + 2, 60, 7, 5, "#ffe8b0") + GLOW(x + 2, 64, 80, 70, "#ffd890", 0.6) for x in range(60, W, 240))
    A.layer("p_night", W, b)
    W = 600
    b = F(0, 0, W, 300, "#c8b890")
    b += GR(0, 0, W, 300, [(0, "#8a8a80", 1), (0.2, "#b8b4a4", 1), (1, "#7a7a74", 1)]) + F(0, 22, W, 14, "#e8e4d0") + "".join(F(x, 25, 60, 7, c) for x, c in ((20, "#d85a4a"), (100, "#4a8ac0"), (320, "#e8b040"), (470, "#5aa870"))) + F(0, 30, W, 3, "#8a8a80")
    for x in (0, 300):
        b += F(x + 14, 50, 272, 126, "#ff00ff") + S("M%d,50 h272 v126 h-272 Z" % (x + 14), "#3a3e44", 6) + F(x + 148, 50, 5, 126, "#3a3e44")
        b += V("M%d,290 v-84 q0,-20 14,-22 h40 q14,2 14,22 v84 Z" % (x + 30), "#3a6a8a", 5, 4, 0.3, 0.25, "".join(E(x + 44 + q * 14, 210 + z * 16, 3, 3, "#5a90b0") for q in range(4) for z in range(4))) + V("M%d,290 v-84 q0,-20 14,-22 h40 q14,2 14,22 v84 Z" % (x + 190), "#3a6a8a", 5, 4, 0.3, 0.25, "".join(E(x + 204 + q * 14, 210 + z * 16, 3, 3, "#5a90b0") for q in range(4) for z in range(4)))
    b += S("M0,44 H%d" % W, "#e8c040", 5) + S("M0,43 H%d" % W, "#fff0a0", 1.2) + "".join(S("M%d,0 V300" % x, "#e8c040", 5) + S("M%d,0 V300" % (x - 1.4), "#fff0a0", 1.2) for x in (150, 450)) + F(0, 286, W, 70, "#3a3a3c")
    A.layer("p_bus", W, b, "key")
