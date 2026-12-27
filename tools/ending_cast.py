"""Reparto de los finales de cada amigo: las otras vidas de Kroker y los propios amigos, de perfil.
Lo llama tools/ending_art.py antes de pintar.
Cast for each friend's ending: Kroker's other lives and the friends themselves, in profile. Called
by tools/ending_art.py before painting.
"""
import math
import random


def cast(A):
    F, P, S, E, V, clip, scale = A.F, A.P, A.S, A.E, A.V, A.clip, A.scale
    dk, lt, mix, INK = A.dk, A.lt, A.mix, A.INK
    H, B = A.HEADS, A.BODY

    # ---------------------------------------------------------------- Gorros y barbas / Hats and beards
    def beanie(c):
        def f(r, ry):
            q = lambda d: scale(d, r, ry)
            dome = q("M-1.06,-0.06 C-1.2,-0.9 -0.6,-1.34 0.1,-1.34 C0.7,-1.32 1.02,-0.9 1.0,-0.4 Z")
            band = q("M-1.12,-0.3 C-0.6,-0.16 0.4,-0.36 1.02,-0.66 L1.04,-0.34 C0.5,-0.06 -0.5,0.14 -1.08,0.02 Z")
            ribs = "".join(S(q("M%g,-1.4 Q%g,-0.8 %g,0.1" % (x * 0.5, x * 1.05, x)), dk(c, 0.22), 1) for x in [i * 0.17 - 1.02 for i in range(13)])
            return V(dome, c, 3, 2, 0.34, 0.2, ribs) + V(band, lt(c, 0.07), 2, 2, 0.34, 0.25, "".join(S(q("M%g,-0.8 l0,1" % x), dk(c, 0.3), 1) for x in [i * 0.1 - 1.1 for i in range(23)])) + S(band, dk(c, 0.6), 0.8)
        return f

    def cap(c, brim=None, back=False, badge="#e8c050"):
        def f(r, ry):
            q = lambda d: scale(d, r, ry)
            brim_ = brim or c
            dome = q("M-1.04,-0.18 C-1.14,-0.9 -0.6,-1.3 0.06,-1.3 C0.66,-1.3 0.98,-0.96 0.98,-0.5 C0.4,-0.34 -0.4,-0.16 -1.04,-0.18 Z")
            o = ""
            if back:
                o += V(q("M-0.9,-0.34 C-1.3,-0.4 -1.62,-0.2 -1.7,0.02 C-1.4,0.06 -1.1,0.0 -0.9,-0.12 Z"), brim_, 2, 2)
            o += V(dome, c, 3, 2, 0.36, 0.2, S(q("M-0.1,-1.32 Q-0.5,-0.8 -0.5,-0.16 M0.02,-1.32 Q0.5,-0.9 0.5,-0.3"), dk(c, 0.4), 1)) + E(0.02 * r, -1.31 * ry, 2.2, 1.6, dk(c, 0.2))
            if not back:
                o += V(q("M0.4,-0.56 C0.9,-0.7 1.4,-0.58 1.62,-0.36 C1.3,-0.36 0.9,-0.34 0.5,-0.34 Z"), brim_, 2, 1.4, 0.4, 0.25)
            return o + P(q("M0.62,-0.92 l0.12,0.06 l0.02,0.16 l-0.12,0.1 l-0.12,-0.08 l0,-0.16 Z"), badge)
        return f

    def cook_hat(r, ry):
        q = lambda d: scale(d, r, ry)
        o = V(q("M-0.94,-0.62 C-1.16,-1.5 -0.96,-1.86 -0.5,-1.84 C-0.2,-2.06 0.3,-2.06 0.5,-1.84 C0.92,-1.84 1.0,-1.5 0.84,-0.86 Z"), "#e4e2ee", 4, 3, 0.2, 0.4, "".join(S(q("M%g,-1.8 Q%g,-1.3 %g,-0.7" % (x * 1.1, x, x * 0.96)), "#b8b4cc", 1.2) for x in (-0.6, -0.3, 0.04, 0.36, 0.64)))
        return o + V(q("M-1.0,-0.36 C-0.4,-0.46 0.4,-0.62 0.94,-0.82 L0.92,-1.08 C0.4,-0.88 -0.4,-0.72 -1.0,-0.66 Z"), "#f0eef6", 2, 2, 0.2, 0.4) + S(q("M-1.0,-0.36 C-0.4,-0.46 0.4,-0.62 0.94,-0.82"), "#8a86a0", 0.9)

    def fire_helmet(r, ry):
        q = lambda d: scale(d, r, ry)
        o = V(q("M-1.0,-0.2 C-1.14,-1.0 -0.6,-1.44 0.06,-1.44 C0.7,-1.44 1.04,-1.0 1.0,-0.46 Z"), "#c8483a", 4, 3, 0.36, 0.3, S(q("M-0.9,-0.8 Q0.0,-1.3 0.94,-0.9"), "#e8d060", 2.4))
        o += V(q("M-0.16,-1.4 C-0.5,-1.66 0.4,-1.7 0.52,-1.3 L0.4,-0.6 L0.16,-0.6 Z"), "#a83a30", 2, 2)
        o += V(q("M-1.3,0.08 C-1.2,-0.2 -0.6,-0.24 0.0,-0.34 C0.6,-0.44 1.0,-0.6 1.34,-0.5 C1.3,-0.34 0.8,-0.3 0.4,-0.2 C-0.2,-0.06 -0.8,0.06 -1.3,0.08 Z"), "#d85a48", 2, 1.6, 0.4, 0.3)
        return o + V(q("M0.6,-1.02 L0.9,-0.96 L0.92,-0.6 L0.72,-0.44 L0.56,-0.6 Z"), "#e8c050", 1, 1) + S(q("M0.7,-0.9 v0.34 M0.84,-0.9 l-0.12,0.16 l0.14,0.18"), "#7a4a20", 1.2)

    def headset(r, ry):
        q = lambda d: scale(d, r, ry)
        return (S(q("M-0.12,0.1 C-0.34,-0.7 -0.2,-1.3 0.06,-1.28"), "#1a1822", 5) + S(q("M-0.15,0.0 C-0.34,-0.7 -0.2,-1.22 0.04,-1.24"), "#5a5670", 1.4)
                + V(q("M-0.36,-0.2 C-0.36,-0.36 0.14,-0.36 0.16,-0.16 L0.16,0.36 C0.14,0.52 -0.34,0.52 -0.36,0.36 Z"), "#2c2a38", 2, 2, 0.35, 0.3) + E(-0.1 * r, 0.1 * ry, 0.13 * r, 0.16 * r, "#48e0c0") + E(-0.1 * r, 0.1 * ry, 0.07 * r, 0.09 * r, "#1a4a48")
                + S(q("M0.0,0.42 Q0.3,0.86 0.8,0.8"), "#1a1822", 2.4) + E(0.84 * r, 0.8 * ry, 0.1 * r, 0.07 * r, "#1a1822"))

    def phones(r, ry):            # cascos de música / music headphones
        q = lambda d: scale(d, r, ry)
        return (S(q("M-0.1,0.1 C-0.34,-0.7 -0.24,-1.34 0.02,-1.34"), "#7a1a28", 5.4) + S(q("M-0.13,0.0 C-0.34,-0.7 -0.24,-1.28 0.0,-1.3"), "#f0707e", 1.5)
                + V(q("M-0.36,-0.2 C-0.36,-0.38 0.14,-0.38 0.16,-0.16 L0.16,0.36 C0.14,0.54 -0.34,0.54 -0.36,0.36 Z"), "#c83a48", 2, 2, 0.35, 0.35) + E(-0.1 * r, 0.1 * ry, 0.15 * r, 0.18 * r, "#2a2030") + E(-0.1 * r, 0.1 * ry, 0.08 * r, 0.1 * r, "#e8c050"))

    def beard(tip, w=0.34, col=None, n=9, moust=True):
        def f(r, ry, hair):
            c = col or hair
            L = lambda b_, m, t, z, sh=0.0: A.lock(r, ry, b_, m, t, z, c, sh)
            o = ""
            for i in range(n):
                k = i / (n - 1)
                x0, y0 = -0.3 + 1.12 * k, 0.42 + 0.3 * math.sin(math.pi * k * 0.9) - (0.1 if k > 0.9 else 0)
                x1 = -0.2 + 1.0 * k + 0.05
                y1 = 0.9 + tip * math.sin(math.pi * (0.2 + 0.62 * k))
                o += L((x0, y0), (x0 - 0.04, (y0 + y1) / 2), (x1, y1), w, 0.15 if i % 3 == 1 else 0)
            o += S(scale("M0.88,0.57 Q0.79,0.55 0.71,0.6", r, ry), "#4a2e2c", 1.3)
            if moust:
                o += L((0.94, 0.36), (0.8, 0.36), (0.5, 0.64), 0.22) + L((0.96, 0.38), (0.9, 0.42), (0.74, 0.58), 0.18)
            return o
        return f

    # ---------------------------------------------------------------- Ropa / Clothes
    def belly(T, w, k):
        """Perfil con tripa / Profile with a belly"""
        return scale("M-0.46,0.1 C-0.52,-0.25 -0.6,-0.62 -0.5,-0.82 C-0.45,-0.96 -0.32,-1.0 -0.2,-1.02 L0.12,-1.02 C0.34,-0.94 %g,-0.66 %g,-0.3 C%g,-0.06 %g,0.06 0.4,0.1 Z" % (0.44 + k * 0.5, 0.46 + k, 0.46 + k, 0.44 + k * 0.6), w, T)

    def leather(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        b = P(tx("M-0.1,-1.02 L0.14,-1.02 C0.34,-0.94 0.46,-0.62 0.42,0.06 L0.2,0.06 Z"), "#8a8a94") + V(tx("M-0.44,0.08 C-0.48,-0.25 -0.57,-0.62 -0.5,-0.84 C-0.45,-0.97 -0.32,-1.0 -0.2,-1.02 L0.06,-1.0 C0.24,-0.76 0.36,-0.46 0.36,0.08 Z"), top, 4, 2, 0.4, 0.3, c["folds"] + S(tx("M-0.46,-0.72 Q-0.2,-0.84 0.16,-0.76"), lt(top, 0.16), 1.2) + S(tx("M-0.4,-0.6 Q-0.5,-0.3 -0.36,0.0"), lt(top, 0.22), 2))
        b += S(tx("M0.07,-0.98 C0.25,-0.76 0.36,-0.46 0.37,0.06"), "#b8bcc8", 1.6) + F(-0.44 * w, 0, 0.8 * w, 4, dk(top, 0.4)) + V(tx("M-0.02,-0.3 L0.2,-0.38 L0.21,-0.32 L-0.01,-0.24 Z"), "#a8acb8", 1, 1)
        n0, n1, ny = c["n0"], c["n1"], c["ny"]
        col = "M%g,%g Q%g,%g %g,%g L%g,%g L%g,%g Q%g,%g %g,%g Z" % (n0 - 3, ny - 9, 0, ny - 2, n1 + 1, ny - 5, n1 + 7, ny + 11, n1 - 4, ny + 7, 0, ny + 8, n0 - 7, ny + 4)
        b += V(col, lt(top, 0.08), 2, 2, 0.35, 0.35) + S(col, dk(top, 0.6), 0.8) + "".join(E(x, ny + 5 + i % 2, 1.2, 1.2, "#c8ccd8") for i, x in enumerate((n0 - 3, n0 + 1, n0 + 5)))
        return b, c["y1"]

    def jumpsuit(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        b = V(c["shape"], top, 4, 2, 0.32, 0.2, c["folds"] + S(tx("M0.2,-1.0 Q0.38,-0.6 0.36,0.1"), dk(top, 0.35), 1.4))
        b += c["collar"](lt(top, 0.08), 5, 9)
        b += F(0.02 * w, -T * 0.62, 0.3 * w, 8, "#e8e0d0") + "".join(F(0.05 * w + i * 2.4, -T * 0.62 + 2, 1.4, 4, INK) for i in range(4)) + E(0.36 * w, -T * 0.4, 1.3, 1.3, dk(top, 0.5)) + E(0.36 * w, -T * 0.2, 1.3, 1.3, dk(top, 0.5))
        return b, c["y1"]

    def tee(k, art=""):
        def f(c):
            T, w, top = c["T"], c["w"], c["top"]
            sh = belly(T, w, k)
            b = V(sh, top, 4, 3, 0.3, 0.18, c["folds"] + art.replace("@", "") + (S(scale("M0.1,-0.1 Q%g,0.06 %g,-0.12" % (0.3 + k, 0.44 + k), w, T), dk(top, 0.35), 1.4) if k > 0.1 else ""))
            n0, n1, ny = c["n0"], c["n1"], c["ny"]
            b += V("M%g,%g Q%g,%g %g,%g L%g,%g Q%g,%g %g,%g Z" % (n0 - 1, ny - 3, 0, ny + 3, n1 + 1, ny - 1, n1 + 3, ny + 3, 0, ny + 8, n0 - 4, ny + 2), dk(top, 0.25), 1, 1)
            return b, c["y1"]
        return f

    def bathrobe(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        sh = belly(T, w, 0.34)
        b = P(sh, "#b8b2a8") + clip(sh, E(0.6 * w, -T * 0.4, 5, 4, "#a08a68") + E(0.68 * w, -T * 0.2, 3, 3, "#a08a68"))
        rb = tx("M-0.46,0.12 C-0.52,-0.25 -0.6,-0.62 -0.5,-0.82 C-0.45,-0.96 -0.32,-1.0 -0.2,-1.02 L0.04,-1.0 C0.3,-0.74 0.56,-0.4 0.5,0.12 Z")
        b += V(rb, top, 4, 3, 0.34, 0.2, "".join(F(-w, y, 2 * w, 2, dk(top, 0.2)) for y in range(int(-T * 1.1), 10, 9)) + "".join(F(x, -T * 1.2, 2, T * 1.5, lt(top, 0.08)) for x in range(int(-w), int(w), 11)) + c["folds"])
        n0, n1, ny = c["n0"], c["n1"], c["ny"]
        roll = "M%g,%g Q%g,%g %g,%g C%g,%g %g,%g %g,%g L%g,%g C%g,%g %g,%g %g,%g Q%g,%g %g,%g Z" % (n0 - 3, ny - 5, 0, ny + 3, n1 + 1, ny - 2, w * 0.4, ny + T * 0.2, w * 0.62, ny + T * 0.6, w * 0.56, ny + T * 1.05, w * 0.44, ny + T * 1.05, w * 0.48, ny + T * 0.6, w * 0.26, ny + T * 0.28, n1 - 6, ny + 8, 0, ny + 10, n0 - 5, ny + 4)
        return b + V(roll, dk(top, 0.22), 2, 2, 0.3, 0.3) + S(roll, dk(top, 0.6), 0.8), c["y1"]

    def bomber(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        b = P(tx("M-0.1,-1.02 L0.14,-1.02 C0.36,-0.94 0.5,-0.62 0.46,0.06 L0.2,0.06 Z"), "#1a1822")
        n1, ny = c["n1"], c["ny"]
        b += V(tx("M-0.46,0.08 C-0.54,-0.25 -0.62,-0.62 -0.52,-0.84 C-0.45,-0.97 -0.32,-1.0 -0.2,-1.02 L0.04,-1.0 C0.24,-0.76 0.4,-0.46 0.38,0.08 Z"), top, 5, 3, 0.36, 0.3, c["folds"] + S(tx("M-0.5,-0.7 Q-0.3,-0.5 -0.4,-0.1"), lt(top, 0.4), 3) + S(tx("M-0.1,-0.6 Q0.04,-0.4 0.0,-0.14"), lt(top, 0.3), 2) + P(tx("M-0.24,-0.62 l0.05,0.1 l0.12,0.02 l-0.09,0.08 l0.03,0.12 l-0.11,-0.06 l-0.11,0.06 l0.03,-0.12 l-0.09,-0.08 l0.12,-0.02 Z"), "#e8c050"))
        b += F(-0.46 * w, 0, 0.86 * w, 5, "#e8c050") + "".join(F(x, 0, 1, 5, "#a8842c") for x in range(int(-0.46 * w), int(0.4 * w), 3))
        b += "".join(E(n1 - 1 + math.sin(i * 0.5) * 4 + i * 1.1, ny + 6 + i * 2.5, 1.9, 1.7, "#a8842c") + E(n1 - 1.4 + math.sin(i * 0.5) * 4 + i * 1.1, ny + 5.4 + i * 2.5, 1.2, 1.1, "#ffe08a") for i in range(8)) + V("M%g,%g h6 v5 h-2 v4 h-2 v-4 h-2 Z" % (n1 + 5, ny + 26), "#e8c050", 1, 1)
        fur = random.Random(4)
        n0 = c["n0"]
        return b + "".join(E(n0 - 5 + i * 3.3, ny - 2 + 3.5 * math.sin(i * 0.4) + fur.uniform(-1.5, 1.5), 4.2, 4.6, fur.choice(["#e8e0ec", "#d4c8dc", "#f4eef6"])) for i in range(int((n1 - n0 + 9) / 3.3))) + S("M%g,%g Q0,%g %g,%g" % (n0 - 7, ny + 3, ny + 9, n1 + 4, ny + 5), "#a89ab4", 1), c["y1"]

    def jersey(num, stripe, c2):
        def f(c):
            T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
            inn = ("".join(F(x, -T * 1.1, 6, T * 1.4, stripe) for x in range(int(-w * 0.6), int(w * 0.6), 13)) if stripe else "") + c["folds"]
            b = V(c["shape"], top, 4, 2, 0.28, 0.25, inn) + F(-0.44 * w, 1, 0.88 * w, 3, c2)
            n0, n1, ny = c["n0"], c["n1"], c["ny"]
            b += V("M%g,%g Q%g,%g %g,%g L%g,%g L%g,%g Q%g,%g %g,%g Z" % (n0, ny - 4, 0, ny + 2, n1, ny - 2, n1 + 4, ny + 8, n1 - 3, ny + 4, 0, ny + 7, n0 - 4, ny + 2), c2, 1, 1)
            for j, ch in enumerate(num):
                x = 0.1 * w + j * 6.5
                b += {"1": F(x + 1.5, -T * 0.6, 2.6, 15, c2), "0": F(x, -T * 0.6, 5.4, 15, c2) + F(x + 1.8, -T * 0.6 + 2.6, 1.8, 9.8, top), "9": F(x, -T * 0.6, 5.4, 15, c2) + F(x + 1.8, -T * 0.6 + 2.4, 1.8, 3.6, top) + F(x, -T * 0.6 + 8.4, 3.4, 4, top)}[ch]
            return b, c["y1"]
        return f

    def tracksuit(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        b = V(c["shape"], top, 4, 2, 0.32, 0.22, c["folds"] + S(tx("M0.1,-1.0 Q0.32,-0.6 0.3,0.1"), "#d8dce4", 1.4) + P(tx("M-0.6,-0.7 Q0.0,-0.5 0.5,-0.66 L0.5,-0.54 Q0.0,-0.38 -0.6,-0.58 Z"), "#d8dce4"))
        n0, n1, ny = c["n0"], c["n1"], c["ny"]
        col = "M%g,%g Q%g,%g %g,%g L%g,%g Q%g,%g %g,%g Z" % (n0 - 1, ny - 8, 0, ny - 2, n1 + 1, ny - 6, n1 + 4, ny + 5, 0, ny + 8, n0 - 5, ny + 4)
        return b + V(col, lt(top, 0.1), 2, 2, 0.3, 0.3) + S(col, dk(top, 0.5), 0.8) + F(-0.44 * w, 1, 0.88 * w, 4, dk(top, 0.3)), c["y1"]

    def firecoat(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        band = lambda y: P(tx("M-0.7,%g Q0.0,%g 0.6,%g L0.6,%g Q0.0,%g -0.7,%g Z" % (y, y + 0.1, y, y + 0.12, y + 0.22, y + 0.12)), "#e8d850") + S(tx("M-0.7,%g Q0.0,%g 0.6,%g" % (y + 0.06, y + 0.16, y + 0.06)), "#f8f4d8", 2)
        b = V(c["shape"], top, 4, 2, 0.34, 0.25, c["folds"] + band(-0.58) + band(-0.14) + S(tx("M0.18,-1.0 Q0.36,-0.6 0.34,0.1"), dk(top, 0.5), 1.4) + "".join(F(0.26 * w, y * T, 5, 3, "#a8acb4") for y in (-0.76, -0.36)))
        n0, n1, ny = c["n0"], c["n1"], c["ny"]
        col = "M%g,%g Q%g,%g %g,%g L%g,%g Q%g,%g %g,%g Z" % (n0 - 3, ny - 9, 0, ny - 2, n1 + 2, ny - 7, n1 + 6, ny + 6, 0, ny + 9, n0 - 7, ny + 5)
        tank = V("M%g,%g q-13,-2 -14,8 v%g q1,8 14,6 Z" % (-0.44 * w, -T * 0.86, T * 0.6), "#d8b83a", 3, 3, 0.35, 0.3, F(-0.44 * w - 16, -T * 0.6, 20, 3, "#8a7424"))
        return ("" if c["name"] == "offduty" else tank) + b + V(col, lt(top, 0.1), 2, 2, 0.3, 0.3) + S(col, dk(top, 0.6), 0.8), c["y1"]

    def parka(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        b = V(c["shape"], top, 4, 2, 0.3, 0.2, c["folds"])
        vest = tx("M-0.46,0.0 C-0.48,-0.25 -0.57,-0.62 -0.5,-0.84 L-0.3,-0.98 L0.1,-0.98 C0.3,-0.9 0.46,-0.6 0.43,0.0 Z")
        b += V(vest, "#d86a3a", 3, 2, 0.28, 0.25, P(tx("M-0.7,-0.5 H0.6 V-0.38 H-0.7 Z M-0.7,-0.2 H0.6 V-0.08 H-0.7 Z"), "#f0ecd0") + S(tx("M0.2,-1.0 Q0.38,-0.6 0.36,0.1"), "#8a3a1a", 1.4)) + V(tx("M0.0,-0.8 c0.08,-0.1 0.2,-0.02 0.1,0.1 l-0.1,0.09 l-0.1,-0.09 c-0.1,-0.12 0.02,-0.2 0.1,-0.1 Z"), "#f4f0e0", 0.6, 0.6)
        n0, n1, ny = c["n0"], c["n1"], c["ny"]
        fur = random.Random(7)
        return b + "".join(E(n0 - 6 + i * 3.2, ny + 1 + 3.5 * math.sin(i * 0.4) + fur.uniform(-1.4, 1.4), 4.4, 4.6, fur.choice(["#a88a6a", "#8a6c50", "#c0a486"])) for i in range(int((n1 - n0 + 11) / 3.2))), c["y1"]

    def cookwear(pin=False):
        def f(c):
            T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
            b = V(c["shape"], top, 4, 2, 0.2, 0.4, c["folds"] + S(tx("M0.14,-1.0 Q0.24,-0.6 0.2,0.0"), "#a8a4bc", 1.2))
            b += "".join(E(x * w, y * T, 1.5, 1.5, "#4a4658") for y in (-0.7, -0.5, -0.3) for x in (0.18, 0.36))
            ap = tx("M-0.5,-0.18 Q0.0,-0.1 0.48,-0.2 L0.5,0.4 L-0.5,0.4 Z")
            b += V(ap, "#4a78c0", 2, 2, 0.25, 0.2, "".join(F(x, -T * 0.3, 3, T, "#dce4f4") for x in range(int(-w * 0.6), int(w * 0.6), 7))) + S(tx("M-0.5,-0.18 Q0.0,-0.1 0.48,-0.2"), "#dce4f4", 2.4)
            n0, n1, ny = c["n0"], c["n1"], c["ny"]
            sc = "M%g,%g Q%g,%g %g,%g L%g,%g Q%g,%g %g,%g Z" % (n0 - 1, ny - 6, 0, ny, n1 + 1, ny - 4, n1 + 4, ny + 5, 0, ny + 9, n0 - 4, ny + 3)
            kn = "M%g,%g l8,5 l-2,10 l-6,-4 l-3,6 l-4,-9 Z" % (n1 - 1, ny + 3)
            b += V(kn, "#c83a48", 1.4, 1.4) + V(sc, "#d84a56", 2, 2, 0.3, 0.3) + S(sc, "#7a1f2c", 0.8)
            return b, T * 0.36
        return f

    def cape_over(base, col, emblem=None):
        """Capa anudada al cuello, por detrás / A cape tied at the neck, behind"""
        def f(c):
            b, y1 = base(c)
            T, w = c["T"], c["w"]
            cp = scale("M-0.3,-1.0 C-0.9,-1.02 -1.06,-0.5 -1.3,0.3 L-0.36,0.3 Z", w, T)
            tie = "M%g,%g Q0,%g %g,%g L%g,%g Q0,%g %g,%g Z" % (c["n0"] - 3, c["ny"] - 4, c["ny"] + 4, c["n1"] + 2, c["ny"] + 1, c["n1"] + 3, c["ny"] + 6, c["ny"] + 11, c["n0"] - 5, c["ny"] + 4)
            return V(cp, col, 4, 3, 0.34, 0.25, "".join(S(scale("M-0.4,-0.96 Q%g,-0.4 %g,0.3" % (x * 0.7, x), w, T), dk(col, 0.35), 2) for x in (-1.1, -0.88, -0.66))) + b + V(tie, col, 1.5, 1.5, 0.3, 0.3) + S(tie, dk(col, 0.55), 0.8), y1
        return f

    def pjwear(c):
        w, T = c["w"], c["T"]
        st = "".join(F(x, -T * 1.1, 3, T * 1.3, "#e6e0ee") for x in [(-w * 0.55) + i * 8.5 for i in range(6)])
        return V(c["shape"], c["top"], 3, 2, 0.3, 0.15, st + c["folds"]), c["y1"]

    def sweater(c):
        T, w, top = c["T"], c["w"], c["top"]
        b = V(c["shape"], top, 4, 3, 0.34, 0.22, "".join(F(-w, y, 2 * w, 1, dk(top, 0.14)) for y in range(int(-T), 6, 4)) + c["folds"])
        n0, n1, ny = c["n0"], c["n1"], c["ny"]
        b += F(-0.44 * w, 0, 0.88 * w, 5, dk(top, 0.3)) + "".join(F(-0.44 * w + i * 3, 0, 1, 5, dk(top, 0.5)) for i in range(int(0.88 * w / 3)))
        return b + V("M%g,%g Q0,%g %g,%g L%g,%g Q0,%g %g,%g Z" % (n0 - 1, ny - 4, ny + 3, n1 + 1, ny - 2, n1 + 3, ny + 4, ny + 9, n0 - 5, ny + 3), dk(top, 0.14), 1.5, 1.5, 0.3, 0.3), c["y1"]

    def key_shirt(c):
        b, y1 = tee(0.0)(c)
        n1, ny, w, T = c["n1"], c["ny"], c["w"], c["T"]
        b += "".join(E(n1 - 3 + i * 1.5, ny + 5 + i * 2.3, 1.7, 1.6, "#a8842c") + E(n1 - 3.4 + i * 1.5, ny + 4.5 + i * 2.3, 1.1, 1, "#ffe08a") for i in range(6))
        return b + S("M%g,%g v16 m0,-4 h4 m-4,4 h5" % (0.26 * w, -T * 0.5), "#e8c050", 2.2) + E(0.26 * w, -T * 0.54, 3.4, 3.4, "#e8c050") + E(0.26 * w, -T * 0.54, 1.3, 1.3, c["top"]), y1

    def hero_suit(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        b = V(c["shape"], top, 4, 2, 0.36, 0.35, c["folds"]) + E(0.26 * w, -T * 0.62, 6.4, 7.4, "#a8842c") + E(0.26 * w, -T * 0.62, 5.2, 6.2, "#f0cc50") + S("M%g,%g v7 M%g,%g l-4,3.5 l4,3.5" % (0.26 * w - 2, -T * 0.62 - 3.5, 0.26 * w + 2.4, -T * 0.62 - 3.5), "#3a2470", 1.8)
        return b + F(-0.46 * w, -3, 0.92 * w, 6, "#e8c050"), c["y1"]

    # ---------------------------------------------------------------- Kroker, según con quién / Kroker, depending on whom
    adult = dict(T=74, w=38, A=(33, 37), L=(43, 41), aw=14, lw=17)
    teen = dict(T=60, w=36, A=(27, 31), L=(35, 33), aw=14, lw=17)
    kid = dict(T=44, w=36, A=(20, 24), L=(23, 21), aw=13, lw=16)
    old = dict(T=68, w=42, A=(30, 34), L=(39, 37), aw=16, lw=18)
    K = "#1c1a26"

    def add(n, h, b):
        H[n] = h
        B[n] = b
    add("kidsmile", dict(r=36, sy=1.0, hair="#17151f", style="kid", blush=1, smile=1, neck=4), dict(B["kid"]))
    # Stolk: mala vida / a bad life
    add("tagger", dict(smile=1, r=32, sy=1.03, hair="#191722", style="teen", acne=1, neck=6), dict(teen, top="#2c2c38", bot="#2a2c3c", kind="hoodie", shoe="#d8d4d0"))
    add("thug", dict(r=28, sy=1.08, hair=K, style="neat", bags=1, stubble=1, scar=1, neck=7), dict(adult, top="#2a2830", bot="#26283a", kind="suit2", shoe="#1a1618", wear=leather))
    add("con", dict(r=28, sy=1.08, hair="#3a3844", style="buzz", bags=1, stubble=1, scar=1, neck=7), dict(adult, w=40, top="#d8783a", bot="#d8783a", kind="con", shoe="#d8d4d0", wear=jumpsuit))
    add("conold", dict(r=27, sy=1.08, hair="#a8a6b0", style="buzz", bags=1, stubble=1, scar=1, lines=3, neck=5), dict(old, top="#c0743e", bot="#c0743e", kind="con", shoe="#d8d4d0", wear=jumpsuit))
    add("hollow", dict(r=31, sy=1.02, hair="#b4b2be", style="long", bags=1, lines=3, neck=2, beard=beard(0.56, 0.34)), dict(adult, T=68, w=54, A=(31, 35), aw=17, top="#6a4646", bot="#4a4a54", kind="tee", shoe="#5a7aa0", wear=bathrobe))
    # Mr. Ad: sin salir de casa / never leaving home
    add("gamer", dict(r=32, sy=1.03, hair="#191722", style="teen", acne=1, hat=headset, neck=6), dict(teen, top="#3a3a4c", bot="#4a4a5a", kind="tee", shoe="#5a7aa0", short=1, wear=tee(0.05)))
    add("shutin", dict(r=30, sy=1.04, hair="#262430", style="long", bags=1, neck=4, beard=beard(0.12, 0.3)), dict(adult, T=72, w=46, top="#6a7a70", bot="#4a4a54", kind="tee", shoe="#5a7aa0", short=1, wear=tee(0.2)))
    add("recluse", dict(r=31, sy=1.02, hair="#6a6874", style="long", bags=1, lines=2, neck=2, beard=beard(0.42, 0.34)), dict(adult, T=70, w=52, A=(31, 35), aw=17, top="#7a4a4a", bot="#4a4a54", kind="tee", shoe="#5a7aa0", wear=bathrobe))
    # Lil Key: la música / music
    add("mc", dict(smile=1, r=32, sy=1.03, hair="#191722", style="teen", acne=1, hat=phones, neck=6), dict(teen, top="#c84a5a", bot="#26283a", kind="hoodie", shoe="#e8e4e0"))
    add("star", dict(r=28, sy=1.08, hair="#d8c8e8", style="neat", shades=1, neck=7), dict(adult, w=40, top="#6a3aa8", bot="#1c1a26", kind="star", shoe="#e8e4e0", cuff="#e8c050", wear=bomber))
    add("fallen", dict(r=28, sy=1.08, hair="#8a7c98", style="long", bags=1, stubble=1, lines=2, neck=6), dict(adult, w=38, top="#4e3a74", bot="#1c1a26", kind="star", shoe="#a8a4a0", cuff="#8a7436", wear=bomber))
    add("crooner", dict(r=27, sy=1.06, hair="#b8b6c2", style="tail", bags=1, stubble=1, lines=3, neck=5), dict(old, w=40, top="#4a3e66", bot="#26242e", kind="star", shoe="#5a5658", cuff="#7a6a3a", wear=bomber))
    # Svinho: el fútbol / football
    add("striker", dict(smile=1, r=36, sy=1.0, hair="#17151f", style="kid", blush=1, neck=4), dict(kid, top="#f0cc48", bot="#2a50a8", kind="jersey", shoe="#1c1a26", short=1, wear=jersey("10", None, "#2c9a58")))
    add("youth", dict(smile=1, r=32, sy=1.03, hair="#191722", style="teen", acne=1, neck=6), dict(teen, top="#3a8aa8", bot="#e8e4ec", kind="jersey", shoe="#1c1a26", short=1, wear=jersey("9", "#e4ecf4", "#1c3a5a")))
    add("pro", dict(smile=1, r=28, sy=1.08, hair=K, style="neat", neck=7), dict(adult, top="#3a8aa8", bot="#e8e4ec", kind="jersey", shoe="#d8e050", short=1, wear=jersey("9", "#e4ecf4", "#1c3a5a")))
    add("injured", dict(r=28, sy=1.08, hair="#2a2834", style="neat", bags=1, stubble=1, neck=7), dict(adult, w=40, top="#2c4a6a", bot="#2c4a6a", kind="track", shoe="#c8c4c0", wear=tracksuit))
    add("keeper", dict(r=27.5, sy=1.08, hair="#8a8894", style="thin", bags=1, stubble=1, lines=2, temple="#b4b2be", neck=5), dict(old, w=44, top="#4a6a4a", bot="#3a4a3a", kind="track", shoe="#4a3a2a", wear=tracksuit))
    # SuperK: ayudar a los demás / helping others
    add("caped", dict(smile=1, r=36, sy=1.0, hair="#17151f", style="kid", blush=1, bed=1, neck=4), dict(kid, top="#3d5296", bot="#3d5296", kind="pj", shoe="#b8506a", wear=cape_over(pjwear, "#e8743a")))
    add("volunteer", dict(r=32, sy=1.03, hair="#191722", style="teen", neck=5), dict(teen, w=39, top="#4a5668", bot="#3a4058", kind="parka", shoe="#6a4a34", wear=parka))
    add("rescuer", dict(r=28, sy=1.08, hair=K, style="neat", hat=fire_helmet, neck=6), dict(adult, w=42, aw=16, top="#2c3040", bot="#2c3040", kind="fire", shoe="#1a1618", cuff="#e8d850", hand="#4a3a30", wear=firecoat))
    add("medalled", dict(r=28, sy=1.08, hair=K, style="neat", smile=1, hat=fire_helmet, neck=6), dict(B["rescuer"]))
    add("offduty", dict(r=28, sy=1.08, hair="#34323e", style="neat", bags=1, stubble=1, lines=1, temple="#7c7a86", neck=6), dict(adult, w=42, aw=16, top="#2c3040", bot="#2c3040", kind="fire", shoe="#1a1618", cuff="#e8d850", wear=firecoat))
    # El pinche: la cocina / the kitchen
    ck = lambda b_, **k_: dict(b_, top="#dcdae8", bot="#4a4a5a", kind="cook", shoe="#26222c", cuff="#c4c0d4", wear=cookwear(), **k_)
    add("cooklet", dict(r=36, sy=1.0, hair="#17151f", style="kid", blush=1, smile=1, hat=cook_hat, neck=4), ck(kid))
    add("cook1", dict(r=32, sy=1.03, hair="#191722", style="teen", acne=1, hat=cook_hat, neck=6), ck(teen))
    add("cook2", dict(r=28, sy=1.08, hair=K, style="neat", bags=1, hat=cook_hat, neck=7), ck(adult))
    add("cook3", dict(r=28, sy=1.08, hair="#34323e", style="neat", bags=1, stubble=1, lines=1, temple="#7c7a86", hat=cook_hat, neck=6), ck(dict(adult, w=42)))
    add("cook4", dict(r=27.5, sy=1.08, hair="#7c7a86", style="thin", bags=1, stubble=1, lines=2, temple="#a4a2ae", hat=cook_hat, neck=5), ck(dict(old, T=71, w=45)))
    add("cook5", dict(r=27, sy=1.06, hair="#d4d2da", style="bald", bags=1, lines=3, moustache=1, hat=cook_hat, neck=4), ck(old))

    # ---------------------------------------------------------------- Los amigos / The friends
    def two(**k_):
        return dict(k_, two=1)

    def plaster(r, ry, sfx):      # la tirita de siempre / his usual plaster
        return "<g transform='translate(%.1f,%.1f) rotate(-30) scale(0.74)'>%s</g>" % (0.26 * r, 0.42 * ry, V("M-6,-2.6 h12 q2,0 2,2.6 q0,2.6 -2,2.6 h-12 q-2,0 -2,-2.6 q0,-2.6 2,-2.6 Z", "#ecc88a", 1, 1) + F(-2.2, -2, 4.4, 4, "#f6e4bc"))

    def goatee(r, ry, sfx):
        q = lambda d: scale(d, r, ry)
        return P(q("M0.62,0.8 Q0.76,0.76 0.88,0.76 Q0.92,0.94 0.72,1.03 Q0.58,1.02 0.62,0.8 Z"), "#2a1c20") + shades(r, ry)

    def shades(r, ry):
        q = lambda d: scale(d, r, ry)
        return S(q("M0.4,0.0 L-0.08,0.02"), "#1a1822", 2) + V(q("M0.4,-0.1 L0.9,-0.12 L0.88,0.16 Q0.66,0.32 0.46,0.2 Z"), "#1a1826", 1, 1, 0.2, 0.5) + S(q("M0.52,0.12 L0.62,-0.04"), "#a8b8e0", 1.6)

    def mask(r, ry, sfx):
        q = lambda d: scale(d, r, ry)
        eye = S(q("M0.5,0.12 Q0.62,0.0 0.76,0.1"), "#f8f4ff", 2) if sfx in ("_blink", "_laugh") else P(q("M0.48,0.06 Q0.62,-0.06 0.8,0.02 Q0.76,0.2 0.56,0.19 Z"), "#f8f4ff")
        return P(q("M-0.3,-0.14 L0.86,-0.2 L0.86,0.02 L0.96,0.22 L0.8,0.28 L0.42,0.3 L0.12,0.1 L-0.3,0.08 Z"), "#221640") + eye

    freck = lambda r, ry, sfx: "".join(F(x * r, y * ry, 1.4, 1.4, "#c8805a") for x, y in ((0.36, 0.34), (0.48, 0.4), (0.3, 0.44), (0.58, 0.34), (0.44, 0.3)))
    add("stolk", two(r=28, sy=1.08, hair="#5a4030", style="buzz", skin="#eec4ac", neck=6, mouth="smirk", heavy=0.6, extra=plaster, brow="M0.36,-0.24 Q0.56,-0.26 0.84,-0.1", broww=3, shape=dict(chin=1.3, jaw=1.7, nose=0.9)), dict(adult, T=70, w=50, A=(32, 36), L=(39, 37), aw=18, top="#a83440", bot="#34406a", kind="sweat", shoe="#e8e4ec", wear=sweater))
    add("stolkold", two(r=27, sy=1.08, hair="#9a948e", style="buzz", lines=2, stubble=1, skin="#e0bca8", neck=5, mouth="down", heavy=1.0, shape=dict(chin=1.3, jaw=1.7, nose=1.1)), dict(adult, T=68, w=48, L=(38, 36), aw=17, top="#c0743e", bot="#c0743e", kind="con", shoe="#d8d4d0", wear=jumpsuit))
    add("svinho", two(r=26.5, sy=1.08, hair="#1e1622", style="afro", skin="#b87a50", neck=9, mouth="smile", brow="M0.38,-0.22 Q0.58,-0.36 0.84,-0.24", shape=dict(chin=0.8, jaw=0.7, nose=1.0)), dict(adult, T=68, w=36, L=(41, 39), top="#f0cc48", bot="#2a50a8", kind="jersey", shoe="#1c1a26", short=1, wear=jersey("10", None, "#2c9a58")))
    add("lilkey", two(r=27.5, sy=1.08, hair="#1a1620", style="buzz", skin="#c08050", neck=8, mouth="smirk", extra=goatee, over=cap("#1c1e2c", None, True), shape=dict(chin=1.0, jaw=1.1, nose=1.1)), dict(adult, T=70, w=42, aw=15, top="#d8344a", bot="#1c1e2c", kind="key", shoe="#f0ece4", wear=key_shirt))
    add("superk", two(r=28, sy=1.1, hair="#5e4030", style="short", skin="#f0c4a6", neck=8, mouth="smile", extra=mask, shape=dict(chin=1.7, jaw=1.5, nose=0.9)), dict(adult, T=74, w=46, aw=17, top="#5a34a8", bot="#4a2a90", kind="hero", shoe="#e8c050", cuff="#e8c050", hand="#e8c050", wear=cape_over(hero_suit, "#f07a3a")))
    add("pinche", two(r=27.5, sy=1.06, hair="#c0602c", style="short", skin="#f4c8b0", neck=7, mouth="smile", blush=1, extra=freck, over=cook_hat, shape=dict(chin=0.7, jaw=0.8, nose=0.8)), dict(adult, T=68, w=38, L=(39, 37), top="#e4e2f0", bot="#d8d6e4", kind="cook", shoe="#2a2632", cuff="#c4c0d4", wear=cookwear()))

    # ---------------------------------------------------------------- La gente, con cara / The people, with faces
    def bun(c):
        return lambda r, ry: ""
    skins = ("#eac4ae", "#c89068", "#8a5a40", "#f2d2bc", "#d8a884", "#a87050")
    kids = (("a", "kid", "#7a4a2a", 0, "#4a9a78"), ("b", "teen", "#2a2230", 2, "#e0a040"), ("c", "short", "#c88a3a", 3, "#5a78c8"), ("d", "tail", "#5a3426", 1, "#c8587a"))
    for n_, st, hr, sk_, col in kids:
        add("kid_" + n_, two(r=30, sy=1.0, hair=hr, style=st, skin=skins[sk_], neck=4, blush=1, shape=dict(chin=0.3, jaw=0.7, nose=0.55)), dict(kid, aw=12, top=col, bot="#4a5270", kind="tee", shoe="#e0dcd8", short=1, wear=tee(0.0)))
    teens = (("a", "short", "#3a2a26", 1, "#5a6ab0", sweater), ("b", "tail", "#8a4a2a", 3, "#3a8a80", sweater), ("c", "afro", "#241a1e", 2, "#c87840", tracksuit), ("d", "teen", "#c8a050", 0, "#8a4a78", sweater))
    for n_, st, hr, sk_, col, wr in teens:
        add("teen_" + n_, two(r=27, sy=1.05, hair=hr, style=st, skin=skins[sk_], neck=6, hat_=0, shape=dict(chin=0.7, jaw=0.8, nose=0.9)), dict(teen, top=col, bot="#3a4260", kind="sweat", shoe="#d8d4d0", wear=wr))
    adults = (("a", "neat", "#3a2c28", 0, "#4a5a7a", sweater, 0), ("b", "tail", "#5a3a2a", 4, "#9a4a4a", tracksuit, 0), ("c", "short", "#2a2226", 2, "#4a7a5a", sweater, 1), ("d", "buzz", "#6a5a4e", 5, "#8a7a4a", tracksuit, 1), ("e", "bald", "#c8c4cc", 3, "#6a5a7a", sweater, 2), ("f", "neat", "#9a5a32", 3, "#3a7a94", tracksuit, 0))
    for n_, st, hr, sk_, col, wr, ln in adults:
        add("man_" + n_, two(r=26, sy=1.08, hair=hr, style=st, skin=skins[sk_], neck=7, lines=ln, stubble=1 if n_ == "d" else 0, mouth="flat" if ln else "smile", shape=dict(chin=1.0, jaw=1.1, nose=1.1)), dict(adult, w=40, top=col, bot="#34384c", kind="sweat", shoe="#2a2428", wear=wr))

    # ---------------------------------------------------------------- Uniformes / Uniforms
    def police_cap(r, ry):
        q = lambda d: scale(d, r, ry)
        o = V(q("M-1.0,-0.5 C-1.3,-1.06 -0.8,-1.36 -0.1,-1.36 C0.6,-1.4 1.24,-1.24 1.16,-0.94 L0.92,-0.62 Z"), "#26304e", 3, 2, 0.34, 0.25)
        o += V(q("M-0.98,-0.34 C-0.3,-0.4 0.5,-0.5 0.94,-0.62 L0.94,-0.84 C0.4,-0.74 -0.4,-0.62 -1.0,-0.58 Z"), "#141828", 1, 1)
        return o + V(q("M0.5,-0.56 L0.94,-0.62 C1.2,-0.56 1.36,-0.42 1.34,-0.3 C1.1,-0.36 0.8,-0.38 0.5,-0.4 Z"), "#10121e", 1, 1, 0.2, 0.5) + V(q("M0.66,-1.16 l0.12,0.08 l0,0.18 l-0.12,0.1 l-0.12,-0.1 l0,-0.18 Z"), "#e8c050", 1, 1)

    def uniform(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        b = V(c["shape"], top, 4, 2, 0.32, 0.22, c["folds"] + S(tx("M0.18,-1.0 Q0.36,-0.6 0.34,0.1"), dk(top, 0.5), 1.4)) + c["collar"](lt(top, 0.08), 5, 9)
        b += V("M%g,%g l3,2.4 l0,4.6 l-3,3 l-3,-3 l0,-4.6 Z" % (0.26 * w, -T * 0.68), "#e8c050", 1, 1) + V(tx("M-0.04,-0.46 h0.3 v0.17 h-0.3 Z"), lt(top, 0.06), 1, 1)
        return b + F(-0.46 * w, -4, 0.92 * w, 7, "#14141c") + F(0.24 * w, -4, 6, 7, "#c8ccd4") + V("M%g,-5 h9 v13 h-9 Z" % (-0.2 * w), "#1e1e28", 1, 1), c["y1"]

    def waistcoat(c):
        T, w, tx, top = c["T"], c["w"], c["tx"], c["top"]
        b = V(c["shape"], top, 4, 2, 0.2, 0.4, c["folds"]) + c["collar"]("#f4f2f8", 5, 9)
        b += V(tx("M-0.46,0.04 C-0.48,-0.25 -0.57,-0.62 -0.46,-0.82 L-0.26,-0.96 L-0.02,-0.96 C0.02,-0.7 0.16,-0.6 0.24,-0.46 L0.44,-0.5 L0.44,0.04 Z"), "#2a2834", 3, 2, 0.3, 0.3) + "".join(E(0.32 * w, y * T, 1.4, 1.4, "#c8b070") for y in (-0.36, -0.2, -0.04))
        n1, ny = c["n1"], c["ny"]
        return b + V("M%g,%g l7,-3.4 v9 l-7,-3 l-6,3 v-8 Z" % (n1 + 1, ny + 5), "#a83440", 1, 1), c["y1"]

    stern = "M0.36,-0.26 Q0.56,-0.24 0.84,-0.08"
    for n_, sk_, st, hr in (("cop_a", 0, "short", "#4a3426"), ("cop_b", 5, "buzz", "#1e181c")):
        add(n_, two(r=26, sy=1.08, hair=hr, style=st, skin=skins[sk_], neck=7, mouth="flat", heavy=0.4, brow=stern, broww=2.8, over=police_cap, shape=dict(chin=1.4, jaw=1.5, nose=1.1)), dict(adult, w=44, aw=16, top="#34466e", bot="#26304e", kind="sweat", shoe="#14121a", wear=uniform))
    for n_, sk_, st, hr, nm in (("rival_a", 1, "short", "#2a2024", "1"), ("rival_b", 3, "buzz", "#a87840", "19"), ("rival_c", 2, "neat", "#1c161a", "90")):
        add(n_, two(r=26, sy=1.08, hair=hr, style=st, skin=skins[sk_], neck=7, mouth="down", heavy=0.2, brow=stern, broww=2.8, shape=dict(chin=1.2, jaw=1.2, nose=1.0)), dict(adult, w=40, top="#c83a48", bot="#f0ece8", kind="jersey", shoe="#e8e4e0", short=1, wear=jersey(nm, None, "#f4f0e8")))
    for n_, sk_, st, hr in (("waiter_a", 4, "neat", "#2a2226"), ("waiter_b", 0, "tail", "#7a3a24")):
        add(n_, two(r=26, sy=1.08, hair=hr, style=st, skin=skins[sk_], neck=7, mouth="flat", shape=dict(chin=0.9, jaw=1.0, nose=1.0)), dict(adult, top="#ece8f0", bot="#2a2834", kind="sweat", shoe="#14121a", cuff="#ffffff", wear=waistcoat))
    add("boss", two(r=28, sy=1.06, hair="#5a3a2a", style="neat", skin="#e8a890", neck=4, mouth="down", lines=1, brow=stern, broww=3.4, over=cook_hat, extra=lambda r, ry, sfx: V(scale("M0.98,0.4 C0.86,0.36 0.6,0.4 0.46,0.56 C0.62,0.6 0.84,0.56 0.96,0.52 Z", r, ry), "#5a3a2a", 1, 1), shape=dict(chin=1.2, jaw=1.9, nose=1.4)), dict(adult, w=52, aw=18, top="#e8e4ee", bot="#3a3a4a", kind="cook", shoe="#26222c", cuff="#c4c0d4", wear=cookwear()))

    # Mr. Ad: un robot hecho de anuncios / a robot made of adverts
    def ad_head(n, r):
        for sfx in ("", "_sleep"):
            b = S("M-6,-46 q-8,-8 -4,-16", "#8a90a8", 2.4) + E(-9, -64, 4, 4, "#d83a4a") + E(-10, -65, 1.4, 1.4, "#ffb0b0")
            box = "M-24,-44 h50 v52 h-50 Z"
            b += V(box, "#6a7088", 5, 4, 0.34, 0.3, F(-24, -8, 50, 1.4, "#4a4e64") + "".join(E(x, y, 1.4, 1.4, "#c8ccdc") for x, y in ((-20, -40), (22, -40), (-20, 4), (22, 4)))) + V("M-6,-44 h22 v13 h-22 Z", "#f0b848", 1, 1, 0.2, 0.3) + F(-2, -39, 14, 2.4, "#c83a48")
            b += V("M6,-28 h20 v15 h-20 Z", "#14121e", 1, 1, 0.2, 0.1) + (F(9, -21, 14, 2, "#f0d048") if sfx else S("M20,-25 q-7,-2 -7,2 q0,3 5,3 q3,1 1,4 q-3,2 -7,0 M16.4,-27 v13", "#ffe060", 1.8))
            b += V("M8,-5 h18 v9 h-18 Z", "#4a4e64", 1, 1) + "".join(F(10 + i * 4, -4, 1.6, 7, "#c8ccdc") for i in range(4)) + S("M-10,8 v10 M2,8 q-4,5 0,10", "#d83a4a", 1.8) + S("M8,8 v10", "#48a0f0", 1.8)
            A.part("head_" + n + sfx, -30, -72, 62, 94, "<g transform='translate(0,-14)'>%s</g>" % b)

    def ad_body(c):
        T, w = c["T"], c["w"]
        bx = "M%g,%g h%g v%g h%g Z" % (-w * 0.62, -T, w * 1.2, T * 1.06, -w * 1.2)
        b = V(bx, "#6a7088", 6, 5, 0.34, 0.3, "".join(F(-w * 0.62, y, w * 1.2, 1, "#5a5f76") for y in (-T * 0.86, -T * 0.1)))
        b += V("M%g,%g h%g v%g h%g Z" % (-w * 0.1, -T * 0.8, w * 0.66, T * 0.38, -w * 0.66), "#0e1a2a", 1, 1, 0.1, 0.2) + S("M%g,%g l10,-12" % (w * 0.14, -T * 0.5), "#e8f4ff", 1.6)
        b += V("M%g,%g h16 v11 h-16 Z" % (-w * 0.5, -T * 0.34), "#f0b848", 1, 1) + "".join(F(-w * 0.5 + 2, -T * 0.34 + 2 + i * 3, 11 - i * 2, 1.2, "#8a5a1a") for i in range(3)) + P("M%g,%g h15 v9 l-3,-2 l-3,3 l-4,-3 l-5,2 Z" % (w * 0.1, -T * 0.32), "#f05a9a") + E(-w * 0.3, -T * 0.92, 2, 2, "#c8ccdc")
        flag = S("M%g,%g V%g" % (-w * 0.52, -T * 0.9, -T * 1.9), "#d8d0ec", 2.4)
        return flag + b, c["y1"]
    H["ad"] = dict(r=30, sy=1.0, hair="#000000", style="none", neck=6, own=ad_head, skin="#5a5f76")
    B["ad"] = dict(adult, T=66, w=46, L=(38, 36), aw=13, top="#48b0b8", bot="#5a5f76", kind="ad", shoe="#4a4e64", hand="#c8ccdc", cuff="#3a8a92", wear=ad_body)
