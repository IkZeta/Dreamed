"""Perfiles con mandíbula, cuello y expresión para los amigos y la gente de los finales; manos en varias
posturas; y las bocas abiertas de Kroker. Lo llama tools/ending_art.py.
Profiles with a jaw, a neck and an expression for the endings' friends and people; hands in several
poses; and Kroker's open mouths. Called by tools/ending_art.py.
"""
import random


def faces(A):
    F, P, S, E, V, clip, scale = A.F, A.P, A.S, A.E, A.V, A.clip, A.scale
    dk, lt, mix, INK = A.dk, A.lt, A.mix, A.INK

    def profile(nose=1.0, chin=1.0, jaw=1.0):
        """Frente, nariz, labios, barbilla y mandíbula hasta la oreja / Forehead, nose, lips, chin and jaw up to the ear"""
        n, c, j = 0.14 * nose, 0.1 * chin, 0.12 * jaw
        return ("M-0.5,0.74 C-0.94,0.46 -1.0,-0.36 -0.72,-0.76 C-0.4,-1.1 0.38,-1.08 0.68,-0.74 C0.82,-0.56 0.86,-0.38 0.85,-0.2 "
                "C0.82,-0.12 0.82,-0.06 0.84,0.0 L%.3f,0.24 C%.3f,0.33 %.3f,0.37 0.9,0.37 L0.86,0.4 C0.93,0.44 0.94,0.49 0.9,0.525 "
                "L0.86,0.54 C0.92,0.56 0.92,0.63 0.86,0.665 C0.82,0.7 0.83,0.73 %.3f,0.78 C%.3f,0.94 0.72,1.02 0.54,1.02 "
                "C0.3,1.02 0.08,%.3f -0.1,%.3f L-0.5,0.86 Z") % (0.87 + n, 0.93 + n, 0.88 + n, 0.78 + c, 0.8 + c, 0.86 + j, 0.7 + j)

    def head2(name, r, sy, skin, hair, style, look=None, lines=0, blush=0, stubble=0, extra=None, over=None, brow=None, neck=6, heavy=0.0, soft=0, shape=None, **k):
        ry = r * sy
        q = lambda d: scale(d, r, ry)
        look = look or {}
        for sfx in ("", "_blink", "_laugh", "_sad"):
            b = V(q(profile(**(shape or {}))), skin, 4, 3, 0.2, 0.25)
            # sombra bajo el pómulo y la mandíbula / shade under the cheekbone and the jaw
            b += clip(q(profile(**(shape or {}))), P(q("M-0.1,0.7 C0.12,0.86 0.34,0.92 0.56,0.92 C0.7,0.92 0.8,0.88 0.88,0.76 L0.9,1.1 L-0.2,1.1 Z"), dk(skin, 0.16), 0.55))
            if blush or sfx == "_laugh":
                b += E(0.5 * r, 0.4 * ry, 0.15 * r, 0.09 * ry, mix(skin, "#d8605a", 0.42), 0.8)
            if stubble:
                rng = random.Random(4)
                for _ in range(90):
                    x, y = rng.uniform(-0.05, 0.86), rng.uniform(0.6, 0.98)
                    if y > 0.62 + 0.3 * max(0, 0.4 - x) * 0 and y < 1.0 - 0.5 * max(0, 0.3 - x):
                        b += F(x * r, y * ry, 1, 1, dk(skin, 0.28))
            if lines:
                b += S(q("M0.74,0.34 Q0.62,0.46 0.62,0.6"), dk(skin, 0.3), 1) + S(q("M0.3,0.1 L0.4,0.14 M0.3,0.18 L0.38,0.2"), dk(skin, 0.28), 1)
                if lines > 1:
                    b += S(q("M0.36,-0.56 L0.76,-0.5 M0.44,-0.42 L0.8,-0.38"), dk(skin, 0.2), 1)
            # Oreja / Ear
            b += V(q("M-0.24,0.02 C-0.24,-0.15 0.03,-0.17 0.06,0.03 C0.08,0.18 -0.02,0.36 -0.12,0.36 C-0.2,0.34 -0.17,0.24 -0.22,0.17 Z"), skin, 1, 1) + S(q("M-0.14,0.0 Q0.0,0.02 -0.05,0.2 M-0.14,0.12 l0.06,0.04"), dk(skin, 0.36), 1)
            # Ojo / Eye
            if sfx == "_blink":
                b += S(q("M0.46,0.1 Q0.6,0.2 0.76,0.11"), INK, 1.6)
            elif sfx == "_laugh":      # achinado de reírse / squinting with laughter
                b += S(q("M0.44,0.14 Q0.6,-0.04 0.76,0.12"), INK, 1.9) + S(q("M0.36,0.04 L0.44,0.1"), dk(skin, 0.4), 1)
            else:
                lid = 0.05 + heavy * 0.08 + (0.04 if sfx == "_sad" else 0)
                b += P(q("M0.44,0.1 Q0.56,-0.06 0.78,0.02 Q0.8,0.14 0.72,0.21 Q0.56,0.24 0.44,0.1 Z"), "#fbf6f0")
                b += E(0.68 * r, 0.09 * ry, 0.075 * r, 0.105 * ry, k.get("iris", "#4a3020")) + E(0.7 * r, 0.09 * ry, 0.045 * r, 0.065 * ry, INK) + E(0.67 * r, 0.045 * ry, 0.022 * r, 0.026 * ry, "#ffffff")
                b += P(q("M0.42,%.2f Q0.56,-0.12 0.8,-0.04 L0.8,%.2f Q0.58,%.2f 0.42,0.12 Z" % (0.06, lid - 0.02, lid - 0.05)), mix(skin, dk(skin, 0.3), 0.6)) + S(q("M0.42,0.1 Q0.58,%.2f 0.8,%.2f" % (lid - 0.08, lid - 0.02)), INK, 1.5)
                b += S(q("M0.5,0.25 Q0.6,0.29 0.7,0.25"), dk(skin, 0.24), 1)
            # Ceja / Brow
            bw = {"": brow or "M0.38,-0.2 Q0.58,-0.32 0.84,-0.2", "_blink": brow or "M0.38,-0.2 Q0.58,-0.32 0.84,-0.2", "_laugh": "M0.36,-0.24 Q0.58,-0.44 0.84,-0.28", "_sad": "M0.38,-0.14 Q0.6,-0.24 0.82,-0.36"}[sfx]
            b += S(q(bw), k.get("browc", dk(hair, 0.1)), k.get("broww", 2.4))
            # Ventana de la nariz y boca / Nostril and mouth
            b += S(q("M0.86,0.33 Q0.82,0.27 0.8,0.33"), dk(skin, 0.42), 1.1)
            lip = mix(skin, "#a03c3c", 0.5)
            if sfx == "_laugh":
                b += P(q("M0.91,0.47 L0.56,0.42 C0.52,0.62 0.64,0.8 0.86,0.74 L0.89,0.66 Z"), "#4a1620") + P(q("M0.9,0.47 L0.57,0.425 L0.58,0.5 L0.89,0.55 Z"), "#fbf6f0") + E(0.72 * r, 0.71 * ry, 0.11 * r, 0.05 * ry, "#c85a5e") + S(q("M0.54,0.36 Q0.46,0.5 0.56,0.7"), dk(skin, 0.32), 1.2) + S(q("M0.91,0.47 L0.56,0.42 C0.52,0.62 0.64,0.8 0.86,0.74"), INK, 1.1)
            elif sfx == "_sad":
                b += S(q("M0.88,0.54 Q0.76,0.5 0.66,0.6"), dk(skin, 0.6), 1.5) + S(q("M0.88,0.6 L0.8,0.615"), lip, 1.4)
            else:
                m = k.get("mouth", "smile")
                d = {"smile": "M0.88,0.54 Q0.76,0.62 0.6,0.48", "smirk": "M0.88,0.54 Q0.74,0.58 0.62,0.44", "flat": "M0.88,0.54 L0.66,0.545", "down": "M0.88,0.54 Q0.76,0.52 0.66,0.6"}[m]
                b += S(q(d), dk(skin, 0.62), 1.5) + (S(q("M0.58,0.42 Q0.54,0.48 0.58,0.54"), dk(skin, 0.3), 1.1) if m in ("smile", "smirk") else "") + S(q("M0.87,0.61 L0.78,0.63"), lip, 1.4)
            if extra:
                b += extra(r, ry, sfx)
            b += A.hairdo(r, ry, hair, style, k)
            if over:
                b += over(r, ry)
            nx, ny = -0.16 * r, 1.0 * ry + neck
            A.part("head_" + name + sfx, -1.75 * r - nx, -2.3 * ry - ny, 3.6 * r, 3.6 * ry, "<g transform='translate(%.2f,%.2f)'>%s</g>" % (-nx, -ny, b))

    # ---------------------------------------------------------------- Las manos / The hands
    def hands(key, sk):
        gap = dk(sk, 0.42)
        fin = lambda pts, w=2.9: "".join(S(d, gap, w + 0.9) + S(d, sk, w) for d in pts)
        relax = V("M-4,-2 C-5.2,2 -5,5 -4,7.4 L3.6,7.6 C4.8,4.6 4.4,1.6 3.6,-2 Z", sk, 1.6, 1, 0.2, 0.2) + fin(("M-2.8,6.4 Q-3.4,9.6 -1.6,11.6", "M-0.6,7 Q-0.8,10.6 0.9,12.4", "M1.6,7 Q1.8,10.4 2.8,11.6")) + fin(("M3.2,2 Q5.8,4.6 5.2,8.4",), 2.8)
        fist = V("M-4,-2 C-5.8,1.6 -6,6.4 -4,8.8 C-1.6,10.8 3.2,10.6 5,8.8 C6.6,6.6 5.6,1.4 3.6,-2 Z", sk, 1.8, 1, 0.22, 0.2) + S("M-2.6,5.4 V9.6 M0,5.6 V10.2 M2.6,5.4 V9.8", gap, 1) + fin(("M4.6,2.4 Q5.6,5 1.4,5.4",), 2.8)
        opn = V("M-4,-2 C-5.2,2 -5,5 -4.2,8 L3.8,8 C4.8,5 4.4,1.6 3.6,-2 Z", sk, 1.6, 1, 0.2, 0.2) + fin(("M-3.2,7 L-4.4,13.4", "M-1.1,7.6 L-1.5,15.2", "M1.1,7.6 L1.5,15", "M3,7 L4.2,12.8")) + fin(("M3.2,2.4 Q6.6,3.6 8.2,7.6",), 2.9)
        for n, b in (("relax", relax), ("fist", fist), ("open", opn)):
            A.part("hand_%s_%s" % (n, key), -10, -4, 22, 24, b)

    # ---------------------------------------------------------------- Bocas de Kroker / Kroker's mouths
    def mouths(n, h):
        r, ry = h["r"], h["r"] * h["sy"]
        q = lambda d: scale(d, r, ry)
        sk = mix(h.get("skin", A.SKIN), "#c8b0a8", 0.35 * h.get("lines", 0) / 3)
        nx, ny = -0.16 * r, 1.0 * ry + h.get("neck", A.NECK.get(n, 5))
        wipe = E(0.77 * r, 0.575 * ry, 0.125 * r, 0.075 * ry, sk)
        ms = {"sing": P(q("M0.93,0.42 L0.68,0.46 C0.58,0.56 0.62,0.76 0.78,0.78 L0.86,0.72 L0.9,0.6 Z"), "#4a1620") + P(q("M0.93,0.42 L0.69,0.46 L0.68,0.51 L0.925,0.49 Z"), "#fbf6f0") + E(0.75 * r, 0.71 * ry, 0.08 * r, 0.045 * ry, "#c85a5e") + S(q("M0.93,0.42 L0.68,0.46 C0.58,0.56 0.62,0.76 0.78,0.78 L0.86,0.72"), INK, 1.1),
              "ooh": E(0.83 * r, 0.57 * ry, 0.075 * r, 0.085 * ry, "#4a1620") + S(q("M0.9,0.49 Q0.74,0.46 0.75,0.58 Q0.76,0.68 0.88,0.65"), INK, 1.1),
              "laugh": P(q("M0.92,0.44 L0.56,0.42 C0.52,0.62 0.66,0.76 0.84,0.72 L0.89,0.62 Z"), "#4a1620") + P(q("M0.92,0.44 L0.57,0.42 L0.57,0.49 L0.91,0.52 Z"), "#fbf6f0") + E(0.72 * r, 0.68 * ry, 0.1 * r, 0.04 * ry, "#c85a5e") + S(q("M0.92,0.44 L0.56,0.42 C0.52,0.62 0.66,0.76 0.84,0.72"), INK, 1.1) + S(q("M0.52,0.38 Q0.46,0.48 0.52,0.6"), dk(sk, 0.3), 1),
              "grit": P(q("M0.91,0.5 L0.64,0.52 L0.66,0.66 L0.88,0.62 Z"), "#f4ece4") + S(q("M0.91,0.5 L0.64,0.52 L0.66,0.66 L0.88,0.62 M0.9,0.56 L0.65,0.59"), INK, 1)}
        for m, b in ms.items():
            A.ART["mouth_%s_%s" % (m, n)] = (0.3 * r - nx, 0.3 * ry - ny, 0.7 * r, 0.6 * ry, "<g transform='translate(%.2f,%.2f)'>%s</g>" % (-nx, -ny, wipe + b), "clear")

    return head2, hands, mouths
