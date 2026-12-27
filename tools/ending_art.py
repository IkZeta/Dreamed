"""Arte del final solitario: Kroker de perfil en cada edad (por piezas, con rodillas y codos), la
gente que se cruza y los decorados en varias capas de profundidad. La escena mide 640 x 360, pero el
plano va muy cerca: se pinta a D veces ese tamaño, para que de cerca cada píxel del dibujo sea uno de
la vista. SVG sin suavizar, contorno de tinta y tramado de Bayer.
Art for the lonely ending: Kroker in profile at every age (in parts, with knees and elbows), the
passers-by and the sets in several depth layers. The scene measures 640 x 360, but the shot is very
close: it's painted at D times that size, so that up close each drawn pixel is one of the view's.
Unsmoothed SVG, an ink outline and Bayer dithering.

Uso / Usage:  python3 tools/ending_art.py [nombres / names...]
Escribe / Writes: assets/ending/*.png  y / and  scripts/endings/ending_parts.gd
"""
import io
import math
import os
import random
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "ending")
INK = "#15121c"
D = 2.5       # píxeles del dibujo por unidad de la escena / drawn pixels per scene unit
ART = {}      # nombre -> (x, y, w, h, svg, clase) / name -> (x, y, w, h, svg, kind)
_uid = [0]


def uid():
    _uid[0] += 1
    return _uid[0]


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, k):
    a, b = rgb(a), rgb(b)
    return "#%02x%02x%02x" % tuple(int(round(p + (q - p) * k)) for p, q in zip(a, b))


def dk(c, k=0.3):
    return mix(c, "#0a0812", k)


def lt(c, k=0.2):
    return mix(c, "#fff4e4", k)


def F(x, y, w, h, c, o=1):
    return "<rect x='%.1f' y='%.1f' width='%.1f' height='%.1f' fill='%s'%s/>" % (x, y, w, h, c, "" if o == 1 else " opacity='%.2f'" % o)


def P(d, c, o=1, extra=""):
    return "<path d='%s' fill='%s'%s %s/>" % (d, c, "" if o == 1 else " opacity='%.2f'" % o, extra)


def S(d, c, w=1.0, o=1):
    return "<path d='%s' fill='none' stroke='%s' stroke-width='%.1f' stroke-linecap='round' stroke-linejoin='round'%s/>" % (d, c, w, "" if o == 1 else " opacity='%.2f'" % o)


def E(cx, cy, rx, ry, c, o=1):
    return "<ellipse cx='%.1f' cy='%.1f' rx='%.1f' ry='%.1f' fill='%s'%s/>" % (cx, cy, rx, ry, c, "" if o == 1 else " opacity='%.2f'" % o)


def clip(d, inner):
    i = uid()
    return "<defs><clipPath id='c%d'><path d='%s'/></clipPath></defs><g clip-path='url(#c%d)'>%s</g>" % (i, d, i, inner)


BIG = "M-3000,-3000 L3000,-3000 L3000,3000 L-3000,3000 Z "


def V(d, c, dx=3, dy=2, sh=0.34, hi=0.2, inner=""):
    """Volumen: base, sombra por detrás y por abajo, filo de luz por delante y contenido recortado
    Volume: base, shadow at the back and below, a lit edge at the front and clipped content"""
    o = P(d, c) + clip(d, inner + P(BIG + d, dk(c, sh), 1, "transform='translate(%.1f,%.1f)' fill-rule='evenodd'" % (dx, -dy))
                       + P(BIG + d, lt(c, hi), 0.8, "transform='translate(-1.2,1.2)' fill-rule='evenodd'"))
    return o


def grad(stops, x1=0, y1=0, x2=0, y2=1, units="objectBoundingBox"):
    i = uid()
    s = "".join("<stop offset='%.2f' stop-color='%s' stop-opacity='%.2f'/>" % (o, c, a) for o, c, a in stops)
    return "<defs><linearGradient id='g%d' x1='%g' y1='%g' x2='%g' y2='%g' gradientUnits='%s'>%s</linearGradient></defs>" % (i, x1, y1, x2, y2, units, s), "url(#g%d)" % i


def GR(x, y, w, h, stops, horizontal=False):
    d, u = grad(stops, 0, 0, 1 if horizontal else 0, 0 if horizontal else 1)
    return d + "<rect x='%g' y='%g' width='%g' height='%g' fill='%s'/>" % (x, y, w, h, u)


def GLOW(cx, cy, rx, ry, c, a):
    i = uid()
    return ("<defs><radialGradient id='r%d'><stop offset='0' stop-color='%s' stop-opacity='%.2f'/><stop offset='1' stop-color='%s' stop-opacity='0'/></radialGradient></defs>"
            "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='url(#r%d)'/>") % (i, c, a, c, cx, cy, rx, ry, i)


def scale(d, kx, ky=None, ox=0, oy=0):
    """Escala una ruta escrita en unidades relativas / Scales a path written in relative units"""
    import re
    ky = kx if ky is None else ky
    return re.sub(r"(-?\d*\.?\d+),(-?\d*\.?\d+)", lambda m: "%.2f,%.2f" % (float(m.group(1)) * kx + ox, float(m.group(2)) * ky + oy), d)


def part(name, x, y, w, h, body):
    """Pieza de personaje: el origen (0,0) es su articulación / Character part: the origin (0,0) is its joint"""
    ART[name] = (x, y, w, h, body, "part")


def layer(name, w, body, kind="opaque", y=20, h=250):
    ART[name] = (0, y, w, h, body, kind)


# --- Kroker de perfil / Kroker in profile --------------------------------------------------

SKIN = "#e9c6b0"
FACE = ("M-0.55,0.75 C-0.95,0.45 -1.0,-0.4 -0.7,-0.75 C-0.35,-1.1 0.4,-1.08 0.72,-0.7 C0.9,-0.48 0.93,-0.25 0.91,-0.06 "
        "L1.05,0.17 Q1.04,0.27 0.92,0.28 C0.95,0.4 0.94,0.5 0.87,0.57 C0.87,0.78 0.6,0.92 0.3,0.92 C0.0,0.95 -0.3,0.92 -0.55,0.75 Z")

# edad: radio, estirón vertical, pelo, piel, y rasgos / age: radius, vertical stretch, hair, skin and features
HEADS = {
    "kidpj": dict(r=36, sy=1.0, hair="#17151f", style="kid", blush=1, bed=1),
    "kid": dict(r=36, sy=1.0, hair="#17151f", style="kid", blush=1),
    "kidwet": dict(r=36, sy=1.0, hair="#121019", style="wet", blush=1, nog=1),
    "teen": dict(r=32, sy=1.03, hair="#191722", style="teen", acne=1),
    "suit": dict(r=28, sy=1.08, hair="#1c1a26", style="neat", bags=1),
    "forty": dict(r=28, sy=1.08, hair="#34323e", style="neat", bags=1, stubble=1, lines=1, temple="#7c7a86"),
    "mid": dict(r=27.5, sy=1.08, hair="#6c6a76", style="thin", bags=1, stubble=1, lines=2, temple="#a4a2ae"),
    "old": dict(r=27, sy=1.06, hair="#d4d2da", style="bald", bags=1, lines=3, moustache=1),
}

HAIRS = {
    "wet": "M-0.6,0.62 C-1.0,0.3 -1.04,-0.5 -0.74,-0.84 C-0.4,-1.12 0.42,-1.12 0.8,-0.76 C0.96,-0.58 1.0,-0.3 0.94,0.0 L0.86,0.1 L0.8,-0.2 L0.7,0.04 L0.6,-0.24 L0.46,0.0 L0.36,-0.28 L0.14,-0.2 L0.06,0.3 L-0.02,0.44 L-0.08,0.12 L-0.2,0.24 L-0.28,0.7 L-0.36,0.5 L-0.44,0.84 L-0.52,0.6 Z",
    "kid": "M-0.62,0.46 C-1.14,0.1 -1.16,-0.55 -0.8,-0.94 C-0.42,-1.3 0.45,-1.27 0.86,-0.84 C1.04,-0.64 1.07,-0.38 1.0,-0.08 L0.88,-0.32 L0.77,-0.02 L0.6,-0.34 L0.45,-0.06 L0.28,-0.36 L0.1,-0.16 L0.03,0.02 L-0.06,-0.08 L-0.16,0.1 L-0.3,-0.02 L-0.32,0.34 L-0.44,0.3 L-0.5,0.5 Z",
    "teen": "M-0.66,0.82 C-1.2,0.5 -1.2,-0.6 -0.82,-0.98 C-0.42,-1.34 0.5,-1.3 0.92,-0.84 C1.14,-0.56 1.16,-0.16 1.04,0.16 L0.94,-0.1 L0.82,0.2 L0.68,-0.16 L0.52,0.1 L0.34,-0.26 L0.16,0.06 L0.08,0.34 L-0.02,0.1 L-0.12,0.3 L-0.26,0.1 L-0.3,0.62 L-0.42,0.5 L-0.5,0.86 Z",
    "neat": "M-0.6,0.4 C-1.06,0.1 -1.08,-0.5 -0.76,-0.86 C-0.4,-1.2 0.4,-1.24 0.84,-0.86 C0.98,-0.72 0.98,-0.56 0.9,-0.44 C0.7,-0.6 0.4,-0.58 0.12,-0.46 L0.08,-0.1 L0.02,0.14 L-0.08,0.02 L-0.26,-0.04 L-0.34,0.26 L-0.46,0.36 Z",
    "thin": "M-0.6,0.42 C-1.02,0.1 -1.04,-0.45 -0.74,-0.8 C-0.42,-1.08 0.1,-1.12 0.46,-0.98 C0.56,-0.9 0.5,-0.82 0.36,-0.78 C0.16,-0.72 0.08,-0.56 0.06,-0.4 L0.06,-0.08 L0.0,0.14 L-0.1,0.02 L-0.26,-0.04 L-0.34,0.28 L-0.46,0.38 Z",
    "bald": "M-0.58,0.56 C-1.02,0.3 -1.08,-0.2 -0.88,-0.5 C-0.76,-0.62 -0.6,-0.6 -0.5,-0.44 C-0.4,-0.3 -0.2,-0.3 -0.02,-0.26 L0.04,-0.06 L-0.02,0.12 L-0.1,0.02 L-0.24,0.0 L-0.3,0.34 L-0.42,0.42 L-0.46,0.6 Z",
}


def lock(r, ry, base, ctrl, tip, w, c, shine=0.0, at=(0.3, 0.52)):
    """Un mechón: nace ancho, se curva y acaba en punta, con su sombra por debajo y su reflejo
    A lock of hair: it starts wide, curves and ends in a point, with a shadow below and its shine"""
    def pt(t):
        u = 1 - t
        x, y = (u * u * base[i] + 2 * u * t * ctrl[i] + t * t * tip[i] for i in (0, 1))
        dx, dy = (2 * u * (ctrl[i] - base[i]) + 2 * t * (tip[i] - ctrl[i]) for i in (0, 1))
        n = math.hypot(dx, dy) or 1
        return x, y, -dy / n, dx / n
    def strip(t0, t1, k0, k1, taper=False):
        up, dn = [], []
        for i in range(13):
            f = i / 12
            t = t0 + (t1 - t0) * f
            x, y, nx, ny = pt(t)
            h = w * (1 - t) ** 0.62 * (0.8 + 0.5 * math.sin(math.pi * min(1, t * 1.25)))
            e = math.sin(math.pi * f) if taper else 1
            m = (k0 + k1) / 2
            up.append("%.2f,%.2f" % ((x + nx * h * (m + (k0 - m) * e)) * r, (y + ny * h * (m + (k0 - m) * e)) * ry))
            dn.append("%.2f,%.2f" % ((x + nx * h * (m + (k1 - m) * e)) * r, (y + ny * h * (m + (k1 - m) * e)) * ry))
        return "M" + " L".join(up + dn[::-1]) + " Z"
    o = P(strip(0, 1, -0.62, 0.62), dk(c, 0.62)) + P(strip(0, 1, -0.5, 0.5), c)
    o += P(strip(0.12, 1, 0.12, 0.5), dk(c, 0.34)) + P(strip(0.15, 0.8, -0.42, -0.28, True), lt(c, 0.09))
    if shine:
        o += P(strip(at[0] - 0.12, at[1] + 0.12, -0.36, 0.0, True), mix(c, "#5a68b4", shine * 0.6)) + P(strip(at[0], at[1] - 0.02, -0.28, -0.12, True), mix(c, "#8494dc", shine * 0.75))
    return o


SKULL = "M-0.52,0.4 C-1.0,0.2 -1.12,-0.4 -0.84,-0.8 C-0.5,-1.2 0.36,-1.22 0.76,-0.84 C0.96,-0.64 0.98,-0.46 0.92,-0.36 C0.6,-0.5 0.3,-0.4 0.1,-0.3 L0.02,-0.02 L-0.26,0.02 L-0.34,0.3 Z"


def hairdo(r, ry, hair, style, k):
    """El pelo, mechón a mechón: nuca, lado, flequillo y remolino / The hair, lock by lock: nape, side, fringe and cowlick"""
    q = lambda d: scale(d, r, ry)
    L = lambda b, c, t, w, sh=0.0, col=None, at=(0.3, 0.52): lock(r, ry, b, c, t, w, col or hair, sh, at)
    o = ""
    if style in ("kid", "teen", "wet"):
        o += P(q(SKULL), dk(hair, 0.3))
    if style == "kid":
        # nuca despeinada / tousled nape
        for t, c, w in (((-0.5, 0.66), (-0.92, 0.1), 0.34), ((-0.78, 0.62), (-1.02, 0.0), 0.34), ((-1.06, 0.42), (-1.02, -0.2), 0.34), ((-1.26, 0.12), (-1.0, -0.4), 0.34), ((-1.24, -0.28), (-0.98, -0.62), 0.32)):
            o += L((-0.5, -0.82), c, t, w)
        # por encima de la oreja / over the ear
        for t, c, w, sh in (((-0.44, 0.44), (-0.86, -0.4), 0.42, 0), ((-0.25, 0.28), (-0.66, -0.5), 0.4, 0.5), ((-0.02, 0.12), (-0.4, -0.56), 0.36, 0.55)):
            o += L((-0.28, -1.0), c, t, w, sh)
        # flequillo / fringe
        for t, c, w, sh in (((1.04, -0.12), (1.04, -0.86), 0.34, 0), ((0.84, -0.06), (0.92, -0.86), 0.38, 0.3), ((0.62, -0.16), (0.72, -0.9), 0.38, 0.5), ((0.4, -0.02), (0.5, -0.86), 0.38, 0.6), ((0.17, -0.1), (0.18, -0.8), 0.36, 0.6)):
            o += L((-0.22, -1.04), c, t, w, sh, None, (0.4, 0.62))
        # remolino / cowlick
        o += L((-0.34, -1.0), (-0.62, -1.3), (-0.86, -1.18), 0.24) + L((-0.12, -1.0), (-0.32, -1.5), (0.16, -1.54), 0.3, 0.35) + L((0.06, -1.04), (0.06, -1.34), (0.42, -1.32), 0.22)
    elif style == "teen":
        for t, c, w in (((-0.42, 0.98), (-0.96, 0.1), 0.34), ((-0.7, 0.98), (-1.06, 0.1), 0.36), ((-0.98, 0.84), (-1.12, 0.0), 0.36), ((-1.2, 0.5), (-1.08, -0.3), 0.36), ((-1.24, 0.06), (-1.02, -0.56), 0.34)):
            o += L((-0.4, -0.92), c, t, w)
        for t, c, w, sh in (((-0.5, 0.74), (-0.98, -0.3), 0.42, 0), ((-0.3, 0.6), (-0.82, -0.42), 0.42, 0.5), ((-0.1, 0.42), (-0.6, -0.5), 0.4, 0.55), ((0.08, 0.3), (-0.3, -0.56), 0.36, 0.5)):
            o += L((-0.16, -1.04), c, t, w, sh)
        for t, c, w, sh in (((1.06, 0.12), (1.16, -0.86), 0.34, 0), ((0.88, 0.2), (1.02, -0.9), 0.4, 0.35), ((0.66, 0.02), (0.82, -0.92), 0.4, 0.5), ((0.42, 0.14), (0.58, -0.9), 0.4, 0.6), ((0.22, 0.04), (0.26, -0.82), 0.36, 0.55)):
            o += L((-0.12, -1.06), c, t, w, sh, None, (0.36, 0.56))
        if not k.get("hat"):
            o += L((-0.2, -1.04), (-0.4, -1.3), (-0.62, -1.24), 0.2) + L((0.0, -1.06), (0.0, -1.32), (0.34, -1.3), 0.2)
    elif style == "wet":      # pegado a la cabeza, en puntas que gotean / stuck to his head, in dripping points
        for t, c, w in (((-0.46, 0.86), (-0.98, 0.0), 0.3), ((-0.68, 0.9), (-1.04, 0.0), 0.32), ((-0.88, 0.7), (-1.06, -0.1), 0.34), ((-0.98, 0.4), (-1.04, -0.4), 0.34)):
            o += L((-0.4, -0.86), c, t, w, 0.4, None, (0.4, 0.75))
        for t, c, w in (((-0.34, 0.6), (-0.9, -0.3), 0.36), ((-0.2, 0.42), (-0.7, -0.4), 0.36), ((0.02, 0.36), (-0.4, -0.5), 0.34)):
            o += L((-0.2, -0.98), c, t, w, 0.75, None, (0.3, 0.7))
        for t, c, w in (((0.98, 0.0), (1.02, -0.76), 0.3), ((0.86, 0.12), (0.9, -0.8), 0.32), ((0.68, -0.06), (0.74, -0.84), 0.34), ((0.48, 0.1), (0.54, -0.84), 0.34), ((0.26, 0.02), (0.24, -0.8), 0.34)):
            o += L((-0.16, -1.0), c, t, w, 0.75, None, (0.34, 0.72))
    elif style in ("neat", "thin"):
        hd = q(HAIRS[style])
        gray = k.get("temple")
        o += P(hd, dk(hair, 0.35))
        inner = ""
        # peinado hacia atrás, con raya / combed back, with a parting
        rows = (((-0.52, 0.5), (-0.6, -0.1), (0.04, -0.3)), ((-0.7, 0.4), (-0.74, -0.24), (0.1, -0.42)), ((-0.92, 0.2), (-0.8, -0.44), (0.3, -0.54)), ((-1.04, -0.08), (-0.8, -0.66), (0.5, -0.64)), ((-1.06, -0.4), (-0.7, -0.92), (0.7, -0.72)), ((-0.86, -0.74), (-0.3, -1.16), (0.84, -0.8)))
        if style == "thin":
            rows = tuple((t, c, (min(b[0], 0.34), b[1] - 0.1)) for t, c, b in rows)
        for i, (t, c, bs) in enumerate(rows):
            col = gray if gray and i < 2 else (mix(hair, gray, 0.4) if gray and i == 2 else hair)
            inner += L(bs, c, t, 0.36, (0.5 if i > 1 else 0.2), col, (0.2, 0.5))
        o += clip(hd, inner)
        o += L((-0.1, -0.44), (0.04, -0.2), (-0.03, 0.2), 0.17, 0, gray or hair)      # patilla / sideburn
        if style == "neat":       # el tupé / the quiff
            o += L((0.1, -0.86), (0.7, -1.34), (1.0, -0.62), 0.42, 0.5, None, (0.25, 0.55)) + L((0.0, -0.8), (0.5, -1.06), (0.86, -0.56), 0.3, 0.3, None, (0.3, 0.6))
    elif style == "none":
        pass
    elif style == "buzz":         # rapado / shaved
        hd = q("M-0.6,0.36 C-0.98,0.1 -1.0,-0.42 -0.74,-0.78 C-0.4,-1.1 0.36,-1.12 0.76,-0.76 C0.88,-0.64 0.9,-0.52 0.86,-0.42 C0.6,-0.56 0.3,-0.5 0.12,-0.4 L0.06,-0.04 L-0.04,0.12 L-0.1,0.0 L-0.26,-0.02 L-0.34,0.24 Z")
        rng = random.Random(3)
        o += P(hd, hair) + clip(hd, "".join(F(rng.uniform(-1, 0.95) * r, rng.uniform(-1.1, 0.4) * ry, 0.9, 0.9, rng.choice([lt(hair, 0.2), dk(hair, 0.35)])) for _ in range(420)) + S(q("M-0.62,-0.6 Q-0.2,-0.98 0.3,-0.92"), lt(hair, 0.16), 3))
    elif style == "afro":
        rng = random.Random(6)
        for i in range(74):
            a, d = rng.uniform(-3.7, 0.12), rng.uniform(0.55, 1.12)
            x, y, z = math.cos(a) * d * 1.14 - 0.08, math.sin(a) * d * 1.12 - 0.36, rng.uniform(0.17, 0.27)
            if y > -0.34 and x > 0.1:
                continue
            o += E(x * r, y * ry, z * r, z * r, dk(hair, 0.4)) + E(x * r - 0.8, y * ry - 1.0, z * r * 0.86, z * r * 0.82, hair) + (S("M%.1f,%.1f q2,-3 4,-1" % (x * r - 2, y * ry - 1), mix(hair, "#8a7cc8", 0.4), 1) if rng.random() < 0.4 else "")
    elif style == "short":        # corto con flequillo levantado / short with a raised fringe
        o += P(q(SKULL), dk(hair, 0.3))
        for t, c, bs, w in (((-0.5, 0.42), (-0.86, -0.1), (-0.3, -0.7), 0.4), ((-0.86, 0.3), (-1.0, -0.2), (-0.4, -0.8), 0.4), ((-1.06, -0.04), (-0.96, -0.5), (-0.4, -0.9), 0.38), ((-0.3, 0.26), (-0.6, -0.4), (-0.1, -0.9), 0.4), ((-0.02, 0.1), (-0.3, -0.4), (0.1, -0.9), 0.34)):
            o += L(bs, c, t, w, 0.3)
        for t, c, w in (((1.06, -0.66), (0.8, -1.3), 0.4), ((1.0, -0.94), (0.6, -1.36), 0.4), ((0.76, -1.24), (0.4, -1.3), 0.36), ((0.8, -0.46), (0.6, -0.9), 0.32)):
            o += L((-0.2, -0.86), c, t, w, 0.45)
    elif style == "long":         # greñas de no salir de casa / the mop of someone who never goes out
        o += P(q(SKULL), dk(hair, 0.3))
        for t, c, w in (((-0.34, 1.3), (-1.0, 0.2), 0.36), ((-0.62, 1.36), (-1.12, 0.2), 0.38), ((-0.92, 1.2), (-1.2, 0.1), 0.38), ((-1.14, 0.86), (-1.18, -0.1), 0.38), ((-1.26, 0.4), (-1.06, -0.5), 0.36)):
            o += L((-0.4, -0.92), c, t, w)
        for t, c, w, sh in (((-0.48, 1.06), (-1.0, -0.2), 0.44, 0), ((-0.26, 0.86), (-0.86, -0.3), 0.44, 0.35), ((-0.06, 0.6), (-0.62, -0.4), 0.42, 0.4), ((0.1, 0.34), (-0.3, -0.5), 0.36, 0.3)):
            o += L((-0.1, -1.04), c, t, w, sh)
        for t, c, w, sh in (((0.98, -0.1), (1.0, -0.96), 0.32, 0), ((0.74, -0.2), (0.86, -0.96), 0.36, 0.3), ((0.4, -0.1), (0.56, -0.92), 0.38, 0.4)):
            o += L((-0.06, -1.06), c, t, w, sh)
    elif style == "tail":         # coleta / ponytail
        hd = q(HAIRS["neat"])
        o += L((-0.8, -0.3), (-1.5, -0.2), (-1.3, 0.9), 0.4, 0.3) + L((-0.8, -0.3), (-1.3, 0.0), (-1.06, 0.86), 0.34, 0.2) + P(hd, dk(hair, 0.35))
        o += clip(hd, "".join(L(b_, c, t, 0.36, 0.3) for t, c, b_ in (((-0.98, -0.2), (-0.7, 0.1), (0.06, -0.24)), ((-0.98, -0.26), (-0.6, -0.4), (0.2, -0.46)), ((-0.98, -0.32), (-0.6, -0.8), (0.5, -0.64)), ((-0.96, -0.4), (-0.4, -1.16), (0.8, -0.76)))))
        o += E(-0.94 * r, -0.28 * ry, 0.13 * r, 0.17 * r, "#3a2a34")
    else:                         # calva con pelo a los lados / bald, with hair on the sides
        for t, c, bs, w in (((-0.5, 0.66), (-0.8, 0.3), (-0.62, -0.3), 0.32), ((-0.76, 0.6), (-1.0, 0.2), (-0.74, -0.36), 0.32), ((-1.04, 0.36), (-1.06, 0.0), (-0.8, -0.42), 0.3), ((-1.16, 0.06), (-1.06, -0.24), (-0.78, -0.48), 0.26),
                            ((-0.38, 0.42), (-0.68, 0.1), (-0.5, -0.32), 0.32), ((-0.24, 0.24), (-0.5, 0.0), (-0.36, -0.3), 0.28), ((-0.02, 0.14), (-0.22, -0.1), (-0.2, -0.28), 0.22)):
            o += L(bs, c, t, w)
        o += S(q("M0.1,-0.92 Q0.42,-0.92 0.6,-0.72"), "#f6e4d6", 2)
    return o


def arm_look(n, b):
    """Cómo se pinta el brazo: ancho, manga, piel, puño y si va en manga corta / How the arm is painted: width, sleeve, skin, cuff and whether it's short-sleeved"""
    kind, top = b["kind"], b["top"]
    h = HEADS[n]
    sk = b.get("hand", "#d8bcae" if n == "old" else mix(h.get("skin", SKIN), "#c8b0a8", 0.35 * h.get("lines", 0) / 3))
    return b["aw"], top, sk, b.get("cuff", {"pj": "#e6e0ee", "robe": "#a8b4d0", "suit": "#dcd8da"}.get(kind, dk(top, 0.25))), 1 if b.get("short") else 0, "#e6e0ee" if kind == "pj" else ""


NECK = {"kidpj": 4, "kid": 4, "kidwet": 4, "teen": 6, "suit": 7, "forty": 6, "mid": 5, "old": 4}     # cuánto cuello asoma / how much neck shows


def head(name, r, sy, hair, style, blink, bare=False, **k):
    nk = k.get("neck", NECK.get(name, 5))
    nog = k.get("nog")          # nunca lleva gafas / never wears glasses
    bare = bare or nog
    ry = r * sy
    q = lambda d: scale(d, r, ry)
    sk = mix(k.get("skin", SKIN), "#c8b0a8", 0.35 * k.get("lines", 0) / 3)
    b = V(q(FACE), sk, 4, 3, 0.2, 0.25)
    if k.get("blush"):
        b += E(0.46 * r, 0.44 * ry, 0.17 * r, 0.1 * ry, "#dd9a98", 0.75)
    if k.get("acne"):
        for x, y in ((0.3, 0.5), (0.42, 0.62), (0.5, 0.42)):
            b += F(x * r, y * ry, 1, 1, "#c88880")
    if k.get("stubble"):
        rng = random.Random(4)
        for _ in range(60):
            a = rng.uniform(-0.3, 0.86)
            y = rng.uniform(0.56, 0.88)
            if y < 0.9 - 0.9 * max(0, a - 0.42) - 0.3 * max(0, 0.0 - a):
                b += F(a * r, y * ry, 1, 1, dk(sk, 0.3))
    n = k.get("lines", 0)
    if n:
        b += S(q("M0.72,0.36 Q0.62,0.46 0.6,0.6"), dk(sk, 0.3), 1)
    if n > 1:
        b += S(q("M0.5,-0.5 L0.82,-0.46"), dk(sk, 0.22), 1) + S(q("M0.2,0.12 L0.32,0.16"), dk(sk, 0.25), 1)
    if n > 2:
        b += S(q("M0.36,-0.66 L0.76,-0.6"), dk(sk, 0.22), 1) + S(q("M0.18,0.22 L0.3,0.24"), dk(sk, 0.25), 1) + S(q("M0.3,0.6 Q0.36,0.74 0.5,0.82"), dk(sk, 0.25), 1)
    if k.get("bags"):
        b += S(q("M0.52,0.32 Q0.62,0.38 0.74,0.32"), dk(sk, 0.32), 1)
    # Oreja / Ear
    b += V(q("M-0.24,0.0 C-0.22,-0.14 0.02,-0.14 0.04,0.04 C0.06,0.2 -0.02,0.38 -0.12,0.38 C-0.2,0.36 -0.16,0.24 -0.22,0.16 Z"), sk, 1, 1) + S(q("M-0.12,0.02 Q-0.02,0.1 -0.08,0.24"), dk(sk, 0.35), 1)
    # Ojo mirando al suelo, o cerrado / Eye looking at the ground, or shut
    ey = 0.14 * ry
    if blink:
        b += S(q("M0.54,0.14 Q0.66,0.24 0.8,0.17"), INK, 1.4)
    else:
        b += P(q("M0.52,0.1 Q0.66,0.02 0.82,0.12 Q0.76,0.26 0.64,0.26 Q0.55,0.22 0.52,0.1 Z"), "#f4ede6") + P(q("M0.64,0.12 L0.78,0.13 Q0.76,0.26 0.68,0.26 Z"), INK)
        b += P(q("M0.48,0.12 Q0.6,-0.06 0.84,0.0 L0.84,0.08 Q0.66,0.08 0.49,0.18 Z"), dk(sk, 0.2)) + S(q("M0.49,0.18 Q0.64,0.08 0.84,0.07"), INK, 1)
    # Ceja caída / Sloping brow
    brow = k.get("temple", hair) if style != "bald" else "#c4c2cc"
    b += S(q("M0.42,-0.1 Q0.58,-0.27 0.84,-0.36"), brow if style in ("bald", "thin") else hair, 2.2 if style == "bald" else 1.6)
    # Boca hacia abajo / Downturned mouth
    if k.get("moustache"):
        b += V(q("M0.96,0.3 C0.84,0.28 0.62,0.36 0.5,0.62 C0.66,0.62 0.86,0.6 0.95,0.5 Z"), hair, 1, 2)
        b += S(q("M0.86,0.66 Q0.79,0.64 0.72,0.68"), dk(sk, 0.6), 1)
    elif k.get("smile"):
        b += S(q("M0.88,0.56 Q0.8,0.62 0.69,0.54"), dk(sk, 0.62), 1.2)
    else:
        b += S(q("M0.88,0.57 Q0.79,0.54 0.7,0.6"), dk(sk, 0.62), 1.2)
    if k.get("beard"):
        b += k["beard"](r, ry, hair)
    if k.get("scar"):
        b += S(q("M0.3,0.34 L0.52,0.62"), dk(sk, 0.42), 1.6) + "".join(S(q("M%g,%g l0.1,-0.06" % (0.3 + i * 0.06, 0.44 + i * 0.07)), dk(sk, 0.42), 1) for i in range(3))
    b += hairdo(r, ry, hair, style, k)
    if k.get("hat"):
        b += k["hat"](r, ry)
    # Gafas redondas / Round glasses
    fr = "#2b2945"
    if bare:      # durmiendo o en la ducha, sin gafas / asleep or in the shower, without his glasses
        nx, ny = -0.16 * r, 1.0 * ry + nk
        part("head_" + name + ("_sleep" if blink else "" if nog else "_bare"), -1.75 * r - nx, -2.3 * ry - ny, 3.6 * r, 3.5 * ry, "<g transform='translate(%.2f,%.2f)'>%s</g>" % (-nx, -ny, b))
        return
    b += S(q("M0.36,0.03 L-0.06,0.05"), fr, 1.6)
    b += "<ellipse cx='%.1f' cy='%.1f' rx='%.1f' ry='%.1f' fill='%s' fill-opacity='%g' stroke='%s' stroke-width='2'/>" % (0.65 * r, 0.08 * ry, 0.28 * r, 0.28 * r, "#14121e" if k.get("shades") else "#cfe0f0", 1 if k.get("shades") else 0.2, fr)
    b += S(q("M0.93,0.02 Q1.0,-0.02 1.04,0.0"), fr, 1.4) + S("M%.1f,%.1f q3,-4 0,-9" % (1.06 * r, 0.24 * ry), fr, 1.4)
    b += S("M%.1f,%.1f l%.1f,%.1f" % (0.52 * r, 0.16 * ry, 0.13 * r, -0.16 * r), "#ffffff", 1.2, 0.8)
    nx, ny = -0.16 * r, 1.0 * ry + nk
    part("head_" + name + ("_blink" if blink else ""), -1.75 * r - nx, -2.3 * ry - ny, 3.6 * r, 3.5 * ry, "<g transform='translate(%.2f,%.2f)'>%s</g>" % (-nx, -ny, b))


# --- Cuerpos / Bodies ---
# T torso, w fondo, A brazo y antebrazo, L muslo, espinilla / T torso, w depth, A arm and forearm, L thigh, shin
BODY = {
    "kidpj": dict(T=44, w=36, A=(20, 24), L=(23, 21), aw=13, lw=16, top="#3d5296", bot="#3d5296", kind="pj", shoe="#b8506a"),
    "kidwet": dict(T=44, w=38, A=(20, 24), L=(23, 21), aw=15, lw=16, top="#d8d4e0", bot="#d8d4e0", kind="robe", shoe="#5a7aa0"),
    "kid": dict(T=44, w=36, A=(20, 24), L=(23, 21), aw=13, lw=16, top="#7a3f48", bot="#4a4a66", kind="school", shoe="#3a2c2c"),
    "teen": dict(T=60, w=36, A=(27, 31), L=(35, 33), aw=14, lw=17, top="#55606e", bot="#3a4058", kind="hoodie", shoe="#b8b4b0"),
    "suit": dict(T=74, w=38, A=(33, 37), L=(43, 41), aw=14, lw=17, top="#343a52", bot="#2e3348", kind="suit", shoe="#221a1e"),
    "forty": dict(T=74, w=42, A=(33, 37), L=(43, 41), aw=15, lw=18, top="#4a4654", bot="#38343e", kind="suit", shoe="#221a1e"),
    "mid": dict(T=72, w=46, A=(32, 36), L=(42, 40), aw=16, lw=18, top="#6e5c4c", bot="#45404a", kind="cardigan", shoe="#3a2c26"),
    "old": dict(T=68, w=44, A=(30, 34), L=(39, 37), aw=16, lw=18, top="#4c4a4c", bot="#3a3838", kind="coat", shoe="#1e1a1c"),
}


def body(name, T, w, A, L, aw, lw, top, bot, kind, shoe, **opt):
    aw *= 1.22
    if T > 50:
        w *= 1.1
    tx = lambda d: scale(d, w, T)
    # Espalda recta, hombro redondo y pecho / Straight back, round shoulder and chest
    shape = tx("M-0.44,0.08 C-0.48,-0.25 -0.56,-0.62 -0.5,-0.82 C-0.45,-0.96 -0.32,-1.0 -0.2,-1.02 L0.12,-1.02 C0.34,-0.96 0.47,-0.62 0.43,0.08 Z")
    if kind == "cardigan":
        shape = tx("M-0.44,0.08 C-0.48,-0.25 -0.56,-0.62 -0.5,-0.82 C-0.45,-0.96 -0.32,-1.0 -0.2,-1.02 L0.12,-1.02 C0.34,-0.96 0.56,-0.5 0.5,0.08 Z")
    folds = "".join(S(tx(d), dk(top, 0.26), 1) for d in ("M0.34,-0.24 Q0.0,-0.16 -0.3,-0.26", "M0.38,-0.1 Q0.0,-0.02 -0.36,-0.12", "M-0.42,-0.66 Q-0.24,-0.56 -0.14,-0.38", "M0.36,-0.62 Q0.24,-0.56 0.16,-0.42"))
    b = ""
    y0, y1 = -T - 22, T * 0.2
    r = HEADS[name]["r"]
    # Boca del cuello: por detrás, por delante y su altura / Neck opening: back, front and its height
    n0, n1, ny = -0.52 * r, 0.27 * r, -T
    # Un cuello de camisa que rodea la garganta / A shirt collar wrapping around the throat
    def collar(c, up=6, tip=9, grow=0.0):
        a, z = n0 - grow, n1 + grow
        band = "M%g,%g Q%g,%g %g,%g L%g,%g Q%g,%g %g,%g Z" % (a, ny - up, (a + z) / 2, ny - up + 5, z, ny - up + 4, z + 1.5, ny + 4, (a + z) / 2, ny + 7, a - 2, ny + 3)
        fold = "M%g,%g Q%g,%g %g,%g L%g,%g L%g,%g Q%g,%g %g,%g Z" % (a, ny - up, (a + z) / 2, ny - up + 5, z, ny - up + 4, z + 3, ny - up + 4 + tip, z - 6, ny + 3, (a + z) / 2 - 2, ny + 4, a - 2.5, ny + 1)
        return P(band, dk(c, 0.3)) + V(fold, c, 1.6, 1.4, 0.2, 0.3) + S(fold, dk(c, 0.45), 0.7)
    if opt.get("wear"):
        b, y1 = opt["wear"](dict(name=name, T=T, w=w, tx=tx, shape=shape, folds=folds, collar=collar, n0=n0, n1=n1, ny=ny, top=top, r=r, y1=y1))
    elif kind == "pj":
        st = "".join(F(x, -T * 1.1, 3, T * 1.3, "#e6e0ee") for x in np.arange(-w * 0.55, w * 0.6, 8.5))
        b += V(shape, top, 3, 2, 0.3, 0.15, st + folds)
        b += F(-w * 0.44, 1, w * 0.88, 3, "#e6e0ee") + S(tx("M0.2,-0.98 Q0.4,-0.7 0.39,0.0"), "#e6e0ee", 2)
        for y in (-0.62, -0.38, -0.14):
            b += E(0.35 * w, y * T, 1.5, 1.5, "#f6f0fa") + E(0.35 * w, y * T, 0.6, 0.6, "#8a86a8")
        b += collar(lt(top, 0.1), 5, 10) + S("M%g,%g L%g,%g L%g,%g" % (n1 + 0.4, ny - 0.6, n1 + 2.4, ny + 8, n1 - 5.6, ny + 2.6), "#e6e0ee", 1.2)
    elif kind == "robe":     # albornoz / bathrobe
        dots = "".join(E(x + (int(y / 4) % 2) * 2.5, y, 0.8, 0.8, dk(top, 0.13)) for y in np.arange(-T * 1.05, 6, 4) for x in np.arange(-w * 0.6, w * 0.6, 5))
        b += V(shape, top, 3, 2, 0.26, 0.4, dots + folds)
        b += F(-w * 0.5, -5, w, 5, "#a8b4d0") + F(-w * 0.5, -5, w, 1, "#d0d8ec")
        roll = "M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g L%g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z" % (n0 - 3, ny - 5, 0, ny + 3, n1 + 2, ny - 2, w * 0.52, ny + T * 0.3, w * 0.42, ny + T * 0.7, w * 0.3, ny + T * 0.68, w * 0.36, ny + T * 0.34, n1 - 5, ny + 7, 0, ny + 10, n0 - 5, ny + 3)
        b += V(roll, "#a8b4d0", 2, 2, 0.22, 0.35) + S(roll, "#6a7494", 0.8)
    elif kind == "school":
        b += V(shape, top, 3, 2, 0.32, 0.18, "".join(F(-w, y, 2 * w, 1, dk(top, 0.18)) for y in np.arange(-T, 4, 3)) + folds)
        b += F(-w * 0.43, 0, w * 0.88, 4, dk(top, 0.25)) + "".join(F(x, 0, 1, 4, dk(top, 0.45)) for x in np.arange(-w * 0.42, w * 0.44, 3))
        b += collar("#dcd8d4", 5, 9) + S("M%g,%g Q%g,%g %g,%g" % (n0 - 4, ny + 5, 0, ny + 9, n1 + 1, ny + 7), dk(top, 0.4), 2)
        # Mochila / Backpack
        bag = tx("M-0.44,-0.92 C-1.12,-0.98 -1.26,-0.5 -1.14,-0.02 L-0.44,0.02 C-0.4,-0.4 -0.4,-0.7 -0.44,-0.92 Z")
        b = V(bag, "#39618a", 3, 3, 0.35, 0.25, F(-w * 1.3, -T * 0.42, w, 2, "#264666") + F(-w * 1.3, -T * 0.38, w, T * 0.3, "#325678") + F(-w * 1.0, -T * 0.34, 5, 2, "#c8a860") + S(tx("M-1.1,-0.6 Q-0.8,-0.76 -0.5,-0.7"), "#5a86b4", 1)) + b
        b += S(tx("M-0.36,-0.9 Q0.18,-0.92 0.16,-0.56 Q0.1,-0.3 -0.42,-0.22"), "#264666", 4.4) + S(tx("M-0.36,-0.93 Q0.2,-0.94 0.17,-0.56"), "#4a7aa8", 1)
        b += V(tx("M-0.9,-0.5 q0.1,0 0.1,0.1 l0,0.16 l-0.2,0 l0,-0.16 q0,-0.1 0.1,-0.1 Z"), "#c8a860", 1, 1)
    elif kind == "hoodie":
        b += V(shape, top, 3, 2, 0.32, 0.18, folds + S(tx("M-0.1,-0.28 L0.16,-0.42 L0.46,-0.4"), dk(top, 0.4), 1.4) + P(tx("M-0.1,-0.28 L0.16,-0.42 L0.5,-0.4 L0.5,-0.08 L-0.12,-0.08 Z"), dk(top, 0.08)))
        b += F(-w * 0.43, 0, w * 0.88, 5, dk(top, 0.25)) + "".join(F(x, 0, 1, 5, dk(top, 0.45)) for x in np.arange(-w * 0.42, w * 0.44, 3))
        # Capucha caída: un rollo por la nuca que se cierra en la garganta / Hood down: a roll at the nape closing at the throat
        hood = "M%g,%g C%g,%g %g,%g %g,%g C%g,%g %g,%g %g,%g C%g,%g %g,%g %g,%g Z" % (n1 + 3, ny - 2, n1 - 4, ny - 1, n0 + 6, ny - 1, n0 - 1, ny - 10, n0 - 13, ny - 9, n0 - 15, ny + 9, n0 - 2, ny + 13, 0, ny + 13, n1 + 3, ny + 10, n1 + 4, ny + 6)
        b += V(hood, lt(top, 0.05), 2.4, 2.4, 0.34, 0.25, S("M%g,%g Q%g,%g %g,%g M%g,%g Q%g,%g %g,%g" % (n0 - 9, ny - 3, n0 - 8, ny + 5, n0 + 2, ny + 9, n0 - 3, ny - 6, n0, ny + 3, 0, ny + 6), dk(top, 0.4), 1)) + S(hood, dk(top, 0.55), 0.8)
        for k in (0, 5):
            b += S("M%g,%g q3,8 1,%g" % (n1 - 1 - k, ny + 8, 15 - k * 0.6), "#d8d4d0", 1.3) + F(n1 - 1 - k, ny + 21 - k * 0.6, 2.2, 3, "#8a8690")
    elif kind == "suit":
        hem = tx("M-0.44,0.2 C-0.5,-0.25 -0.57,-0.62 -0.5,-0.84 C-0.45,-0.97 -0.32,-1.0 -0.2,-1.02 L0.08,-1.0 C0.3,-0.7 0.42,-0.4 0.4,0.0 L0.34,0.2 Z")
        b += P(tx("M-0.1,-1.02 L0.14,-1.02 C0.34,-0.94 0.46,-0.62 0.42,-0.2 L0.2,-0.3 Z"), "#d8d4d6")
        b += V("M%g,%g l4,1 l2,5 l-3,4 l-4,-2 l-1,-5 Z" % (n1 - 1, ny + 1), "#7c3a44", 1, 1) + V("M%g,%g l4,1 L%g,%g L%g,%g L%g,%g Z" % (n1, ny + 9, w * 0.45, -T * 0.6, w * 0.41, -T * 0.34, w * 0.3, -T * 0.5), "#7c3a44", 1, 1, 0.3, 0.2, "".join(S("M%g,%g l14,-9" % (n1 - 2, y), "#a86a70", 1) for y in np.arange(ny + 16, 0, 8)))
        b += V(hem, top, 3, 2, 0.34, 0.18, folds + S(tx("M-0.42,0.2 L-0.38,-0.1"), dk(top, 0.5), 1.4) + "".join(F(x, -T * 1.1, 0.8, T * 1.4, lt(top, 0.07)) for x in np.arange(-w * 0.6, w * 0.5, 5)))
        lap = tx("M-0.02,-1.0 L0.1,-1.0 C0.28,-0.78 0.38,-0.56 0.4,-0.3 L0.24,-0.52 L0.18,-0.7 L0.08,-0.68 Z")
        b += V(lap, lt(top, 0.1), 1.4, 1.6, 0.3, 0.3) + S(lap, dk(top, 0.55), 0.8) + E(0.33 * w, -T * 0.24, 1.4, 1.4, INK) + E(0.34 * w, -T * 0.06, 1.4, 1.4, INK)
        b += collar("#e6e2e2", 7, 9)
        back = "M%g,%g Q%g,%g %g,%g L%g,%g Q%g,%g %g,%g Z" % (n0 - 3, ny - 2, n0 + 6, ny + 4, n1 - 6, ny + 4, n1 - 3, ny + 9, n0 + 4, ny + 11, n0 - 6, ny + 5)
        b += V(back, lt(top, 0.1), 1.4, 1.6, 0.3, 0.3) + S(back, dk(top, 0.55), 0.8)
        y1 = T * 0.3
    elif kind == "cardigan":
        under = tx("M-0.1,-1.02 L0.14,-1.02 C0.36,-0.96 0.6,-0.5 0.54,0.02 L0.2,0.02 Z")
        b += P(under, "#a8a294") + clip(under, "".join(F(-w, y, 2 * w, 1, "#8e887a") for y in np.arange(-T, 4, 4)))
        body_ = tx("M-0.44,0.08 C-0.48,-0.25 -0.56,-0.62 -0.5,-0.82 C-0.45,-0.96 -0.32,-1.0 -0.2,-1.02 L0.06,-1.0 C0.26,-0.76 0.4,-0.46 0.42,0.08 Z")
        b += V(body_, top, 3, 2, 0.34, 0.2, "".join(F(x, -T * 1.1, 1, T * 1.3, dk(top, 0.16)) for x in np.arange(-w * 0.6, w * 0.6, 4)) + folds)
        b += S(tx("M0.04,-0.99 C0.25,-0.76 0.38,-0.46 0.41,0.06"), dk(top, 0.4), 4.4) + S(tx("M0.05,-0.99 C0.26,-0.76 0.39,-0.46 0.42,0.06"), lt(top, 0.06), 2.6)
        for y in (-0.42, -0.2, 0.0):
            b += E(0.39 * w, y * T, 1.7, 1.7, "#c8b090") + E(0.39 * w, y * T, 0.6, 0.6, "#5a4838")
        b += F(-w * 0.44, 2, w * 0.9, 4, dk(top, 0.25))
        b += collar("#c0baa8", 6, 9)
    else:   # abrigo de viejo, con bufanda / old man's overcoat, with a scarf
        coat = tx("M-0.5,0.62 C-0.54,0.1 -0.6,-0.6 -0.52,-0.82 C-0.46,-0.97 -0.32,-1.0 -0.2,-1.02 L0.12,-1.02 C0.36,-0.94 0.5,-0.4 0.5,0.6 Z")
        hb = "".join(S("M%.1f,%.1f l4,5" % (x + (int(y / 7) % 2) * 5, y), lt(top, 0.1), 1) for y in np.arange(-T * 1.05, T * 0.6, 7) for x in np.arange(-w * 0.8, w * 0.6, 10))
        b += V(coat, top, 4, 2, 0.36, 0.18, hb + folds + S(tx("M-0.2,0.6 L-0.14,0.1"), dk(top, 0.5), 1.4) + S(tx("M0.28,0.62 L0.3,-0.7"), dk(top, 0.45), 1.4))
        lap = tx("M0.0,-0.98 L0.22,-0.96 C0.38,-0.8 0.44,-0.6 0.46,-0.42 L0.2,-0.6 L0.14,-0.74 L0.02,-0.76 Z")
        b += V(lap, lt(top, 0.08), 1.6, 1.6, 0.3, 0.3) + S(lap, dk(top, 0.55), 0.8)
        for y in (-0.36, -0.08, 0.2):
            b += E(0.38 * w, y * T, 1.9, 1.9, INK) + E(0.375 * w, y * T - 0.4, 0.8, 0.8, "#6a666a")
        tail = "M%g,%g L%g,%g L%g,%g L%g,%g Z" % (n1 - 6, ny + 4, n1 + 5, ny + 3, w * 0.42, -T * 0.42, w * 0.18, -T * 0.4)
        b += V(tail, "#7a5048", 2, 1, 0.35, 0.2, "".join(F(-10, y, 40, 2, "#9a7264") for y in np.arange(-T, 0, 6))) + S(tail, dk("#7a5048", 0.5), 0.8) + "".join(S("M%g,%g v5" % (w * 0.19 + q * 2.6, -T * 0.4), "#946a5c", 1) for q in range(5))
        wrap = "M%g,%g Q%g,%g %g,%g C%g,%g %g,%g %g,%g Q%g,%g %g,%g C%g,%g %g,%g %g,%g Z" % (n0 - 3, ny - 9, 0, ny - 3, n1 + 3, ny - 6, n1 + 9, ny - 4, n1 + 9, ny + 6, n1 + 4, ny + 7, 0, ny + 12, n0 - 4, ny + 6, n0 - 11, ny + 4, n0 - 9, ny - 8, n0 - 3, ny - 9)
        b += V(wrap, "#7a5048", 2, 2.4, 0.35, 0.25, "".join(S("M%g,%g q3,8 -1,16" % (x, ny - 10), "#9a7264", 1.6) for x in range(-26, 22, 6)) + S("M%g,%g Q0,%g %g,%g" % (n0 - 8, ny - 1, ny + 6, n1 + 7, ny), dk("#7a5048", 0.4), 1.2)) + S(wrap, dk("#7a5048", 0.55), 0.8)
        y1 = T * 0.72
    part("torso_" + name, -w * 1.75, y0, w * 2.75, y1 - y0, b)
    # La garganta: va por detrás del torso, así el cuello de la ropa la tapa / The throat: it goes behind the torso, so the collar covers it
    sk = mix(HEADS[name].get("skin", SKIN), "#c8b0a8", 0.35 * HEADS[name].get("lines", 0) / 3)
    nk = HEADS[name].get("neck", NECK.get(name, 5))
    th = "M%g,12 C%g,4 %g,%g %g,%g L%g,%g C%g,%g %g,4 %g,12 Z" % (n0 + 2, n0 + 3.5, n0 + 3.5, -nk, n0 + 1, -nk - 0.45 * r, n1, -nk - 0.3 * r, n1 - 3, -nk, n1 - 2.5, n1 - 1)
    b = V(th, dk(sk, 0.12), 2.5, 2, 0.24, 0.1, E(n1 * 0.5, -nk - 1, 0.6 * r, 5, dk(sk, 0.34)) + ("".join(S("M%g,%g Q%g,%g %g,%g" % (n1 - 9 + q * 4, -nk + 2, n1 - 8 + q * 4, 2, n1 - 7 + q * 3, 8), dk(sk, 0.32), 1) for q in range(2)) if HEADS[name].get("lines", 0) > 1 else ""))
    part("neck_" + name, n0 - 2, -nk - 0.5 * r, n1 - n0 + 6, nk + 0.5 * r + 14, b)

    # Brazos / Arms
    a1, a2 = A
    up = "M%g,-3 Q%g,%g %g,%g L%g,%g Q%g,%g %g,-3 Q0,%g %g,-3 Z" % (-aw * 0.5, -aw * 0.62, a1 * 0.5, -aw * 0.42, a1 + 2, aw * 0.42, a1 + 2, aw * 0.56, a1 * 0.5, aw * 0.5, -aw * 0.72, -aw * 0.5)
    ins = ""
    if kind == "pj":
        ins = F(-1.5, -10, 3, a1 + 20, "#e6e0ee")
    ins += S("M%g,%g Q0,%g %g,%g" % (-aw * 0.4, a1 * 0.7, a1 * 0.84, aw * 0.4, a1 * 0.72), dk(top, 0.3), 1)
    part("arm_" + name, -aw, -aw, aw * 2, a1 + aw + 6, V(up, top, 2.4, 1, 0.3, 0.2, ins))
    cuff = a2 * 0.66
    fo = "M%g,-3 Q%g,%g %g,%g L%g,%g Q%g,%g %g,-3 Z" % (-aw * 0.42, -aw * 0.5, cuff * 0.5, -aw * 0.36, cuff, aw * 0.36, cuff, aw * 0.46, cuff * 0.5, aw * 0.42)
    sk = opt.get("hand", HEADS[name].get("skin", SKIN) if name != "old" else "#d8bcae")
    if opt.get("short"):         # manga corta: el antebrazo, al aire / short sleeves: bare forearm
        top = sk
    hand = "M%g,%g C%g,%g %g,%g %g,%g L%g,%g C%g,%g %g,%g %g,%g Z" % (-aw * 0.3, cuff - 1, -aw * 0.44, cuff + 5, -aw * 0.36, a2 + 1, -aw * 0.06, a2 + 3, aw * 0.16, a2 + 2, aw * 0.4, a2 - 2, aw * 0.36, cuff + 4, aw * 0.3, cuff - 1)
    b = V(hand, sk, 1.6, 1, 0.24, 0.2, S("M%g,%g L%g,%g" % (-aw * 0.08, a2 - 4, -aw * 0.06, a2 + 2), dk(sk, 0.3), 1) + S("M%g,%g L%g,%g" % (aw * 0.12, a2 - 4, aw * 0.12, a2 + 1), dk(sk, 0.3), 1))
    b += V("M%g,%g Q%g,%g %g,%g L%g,%g Z" % (aw * 0.2, cuff + 2, aw * 0.58, cuff + 6, aw * 0.42, cuff + 10, aw * 0.14, cuff + 7), sk, 1, 1)
    if kind == "suit":
        b += F(-aw * 0.36, cuff - 1, aw * 0.72, 3, "#dcd8da")
    b += V(fo, top, 2.4, 1, 0.3, 0.2, F(-1.5, -10, 3, a2, "#e6e0ee") if kind == "pj" else S("M%g,%g Q0,%g %g,%g" % (-aw * 0.4, cuff * 0.4, cuff * 0.5, aw * 0.4, cuff * 0.36), dk(top, 0.28), 1))
    b += F(-aw * 0.38, cuff - 3, aw * 0.76, 3, opt.get("cuff", {"pj": "#e6e0ee", "robe": "#a8b4d0"}.get(kind, dk(top, 0.0 if opt.get("short") else 0.25))))
    part("fore_" + name, -aw, -6, aw * 2, a2 + 14, b)

    # Piernas / Legs
    l1, l2 = L
    th = "M%g,-5 Q%g,%g %g,%g L%g,%g Q%g,%g %g,-5 Z" % (-lw * 0.6, -lw * 0.62, l1 * 0.5, -lw * 0.42, l1 + 3, lw * 0.44, l1 + 3, lw * 0.6, l1 * 0.5, lw * 0.56)
    st = F(-2, -10, 3, l1 + 20, "#e6e0ee") if kind == "pj" else S("M%g,%g Q0,%g %g,%g" % (-lw * 0.4, l1 * 0.8, l1 * 0.9, lw * 0.4, l1 * 0.82), dk(bot, 0.3), 1) + S("M%g,%g L%g,%g" % (lw * 0.1, 0, lw * 0.06, l1), lt(bot, 0.08), 1)
    part("thigh_" + name, -lw, -8, lw * 2, l1 + 14, V(th, bot, 2.6, 1, 0.32, 0.16, st))
    sh = "M%g,-4 Q%g,%g %g,%g L%g,%g Q%g,%g %g,-4 Z" % (-lw * 0.42, -lw * 0.56, l2 * 0.4, -lw * 0.4, l2 - 1, lw * 0.44, l2 - 1, lw * 0.48, l2 * 0.5, lw * 0.44)
    st = F(-2, -10, 3, l2 + 20, "#e6e0ee") if kind == "pj" else S("M%g,%g Q0,%g %g,%g" % (-lw * 0.4, l2 * 0.76, l2 * 0.84, lw * 0.44, l2 * 0.72), dk(bot, 0.35), 1) + S("M%g,%g Q0,%g %g,%g" % (-lw * 0.4, l2 * 0.88, l2 * 0.95, lw * 0.44, l2 * 0.84), dk(bot, 0.35), 1)
    b = V(sh, bot, 2.6, 1, 0.32, 0.16, st)
    if kind == "pj":
        b += F(-lw * 0.42, l2 - 5, lw * 0.88, 4, "#e6e0ee")
    part("shin_" + name, -lw, -7, lw * 2, l2 + 10, b)
    k = lw / 17.0
    sd = scale("M-9,-6 C-11,0 -11,5 -9,7 L17,7 C19,3 15,-1 9,-2 L5,-7 Z", k)
    b = V(sd, shoe, 2, 1, 0.35, 0.35) + F(-10 * k, 5.6 * k, 28 * k, 2.4, dk(shoe, 0.5) if name != "teen" else "#e8e4e0")
    if kind in ("school", "hoodie", "suit"):
        b += S(scale("M4,-3 L8,-5 M7,-1 L11,-3", k), lt(shoe, 0.5) if name != "teen" else "#6a6670", 1)
    if name == "teen":
        b += S(scale("M-6,-2 L2,4 L8,1", k), "#c04a4a", 1.6)
    part("shoe_" + name, -13 * k, -9 * k, 34 * k, 19 * k, b)


def hero():
    import ending_faces
    head2, hands, mouths = ending_faces.faces(sys.modules[__name__])
    for n, h in HEADS.items():
        if h.get("two"):          # perfil con mandíbula / a profile with a jaw
            head2(n, **{a: b for a, b in h.items() if a != "two"})
            continue
        if not h.get("own"):
            mouths(n, h)
        if h.get("own"):          # se dibuja aparte / drawn on its own
            h["own"](n, h["r"])
            continue
        head(n, blink=False, **h)
        head(n, blink=True, **h)
        if n in ("kidpj", "teen", "suit"):
            head(n, blink=True, bare=True, **h)
            head(n, blink=False, bare=True, **h)
    done = {}
    for n, b in BODY.items():
        body(n, **b)
        sk = arm_look(n, b)[2]
        if sk not in done:
            done[sk] = 1
            hands(sk[1:], sk)
    # Maletín y bastón / Briefcase and cane
    b = S("M-6,2 Q-6,-5 0,-5 Q6,-5 6,2", "#2a1c18", 2.4) + V("M-20,2 L20,2 L21,28 L-21,28 Z", "#5a3a2a", 3, 2, 0.35, 0.25, F(-24, 12, 50, 1.4, "#3a241a")) + F(-3, 9, 6, 6, "#c8a050") + F(-14, 9, 4, 5, "#3a241a") + F(10, 9, 4, 5, "#3a241a")
    part("case", -25, -9, 50, 41, b)
    # Las gafas sueltas, con el centro en el cristal / The loose glasses, centred on the lens
    b = S("M-10,-1 L-26,-1 q-3,0 -4,3", "#2b2945", 1.8) + S("M10,-2 q3,-1 5,0", "#2b2945", 1.6) + "<ellipse cx='0' cy='0' rx='10' ry='10' fill='none' stroke='#2b2945' stroke-width='2.2'/>" + S("M-5,3 l5,-6", "#ffffff", 1.3)
    part("glasses", -32, -13, 50, 26, b)
    # El bastón suelto, con el centro en medio de la vara / The loose cane, centred on the middle of the shaft
    b = S("M42,0 L-34,0 C-46,0 -47,15 -36,15 L-31,14", INK, 7.4) + S("M42,0 L-34,0 C-46,0 -47,15 -36,15 L-31,14", "#8a6242", 5) + S("M40,-1.2 L-34,-1.2 C-43,-1 -46,6 -43,11", "#c09468", 1.3) + F(36, -2.6, 7, 5.2, "#2a2428") + F(-25, -2.6, 4, 5.2, "#c8a860")
    part("cane", -50, -6, 98, 28, b)
    # Gente: cabezas sin cara, tres peinados / People: faceless heads, three hairstyles
    for i, (h, r) in enumerate((("neat", 28), ("teen", 29), ("bun", 28))):
        q = lambda d: scale(d, r, r * 1.05)
        b = P(q(FACE), "#767684")
        b += P(q(HAIRS["neat" if h == "bun" else h]), "#34343e")
        if h == "bun":
            b += E(-0.95 * r, -0.62 * r, 0.42 * r, 0.42 * r, "#34343e") + P(q("M-0.7,0.3 L-0.9,-0.6 L-0.2,-0.4 L-0.3,0.2 Z"), "#34343e")
        nx, ny = -0.16 * r, 1.05 * r + 6
        part("head_crowd%d" % i, -1.45 * r - nx, -1.7 * r - ny, 2.8 * r, 3.1 * r, "<g transform='translate(%.2f,%.2f)'>%s</g>" % (-nx, -ny, b))
    b = S("M0,0 L0,-78", "#3a3a44", 2) + V("M-46,-70 Q-40,-104 0,-106 Q40,-104 46,-70 Q38,-78 30,-70 Q22,-78 14,-70 Q7,-78 0,-70 Q-7,-78 -14,-70 Q-22,-78 -30,-70 Q-38,-78 -46,-70 Z", "#4a4a58", 3, 4, 0.35, 0.3) + S("M0,-104 Q-16,-90 -14,-70 M0,-104 Q16,-90 14,-70 M0,-104 L0,-110", "#2c2c36", 1)
    part("umbrella", -50, -112, 100, 116, b)


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47


def dither(a, step=11.0):
    h, w = a.shape[:2]
    th = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None]
    c = a[..., :3].astype(np.float32)
    a[..., :3] = np.clip(np.round(c / step + th * 0.85) * step, 0, 255).astype(np.uint8)
    return a


def outline(a, col=INK):
    solid = a[..., 3] > 0
    grow = np.zeros_like(solid)
    grow[1:] |= solid[:-1]
    grow[:-1] |= solid[1:]
    grow[:, 1:] |= solid[:, :-1]
    grow[:, :-1] |= solid[:, 1:]
    a[grow & ~solid] = rgb(col) + (255,)
    return a


def render(names=None):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)
    pivots = {}
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(device_scale_factor=D)
        for n, (x, y, w, h, body_, kind) in ART.items():
            if kind == "part":        # en múltiplos de 2, para que D dé píxeles enteros / in multiples of 2, so D gives whole pixels
                x, y = math.floor(x / 2) * 2 - 2, math.floor(y / 2) * 2 - 2
                w, h = math.ceil(w / 2) * 2 + 6, math.ceil(h / 2) * 2 + 6
            pivots[n] = (round(x * D), round(y * D))
            if names and n not in names:
                continue
            pg.set_viewport_size({"width": int(w), "height": int(h)})
            pg.set_content("<body style='margin:0;background:transparent'><svg xmlns='http://www.w3.org/2000/svg' width='%d' height='%d' viewBox='%d %d %d %d' shape-rendering='crispEdges' style='display:block'>%s</svg></body>" % (w, h, x, y, w, h, body_))
            a = np.array(Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA"))
            if kind == "part":
                a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
                a = outline(outline(a))
                if n.startswith("arm_"):      # el hombro se funde con el torso: costura suave / the shoulder blends into the torso: a soft seam
                    top = a[:int((4 - y) * D)]
                    ink = (top[..., :3] == rgb(INK)).all(-1) & (top[..., 3] > 0)
                    top[ink] = rgb(dk(BODY[n[4:]]["top"], 0.4)) + (255,)
            elif kind == "opaque":
                a[..., 3] = 255
                a = dither(a)
            elif kind == "cut":       # recorte con contorno / cut-out with an outline
                a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
                a = outline(outline(dither(a)))
            elif kind == "clear":     # transparente, sin contorno / transparent, no outline
                a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
                a = dither(a)
            elif kind == "key":       # opaco, y lo magenta es cristal / opaque, and the magenta is glass
                glass = (a[..., 0] > 240) & (a[..., 1] < 20) & (a[..., 2] > 240)
                a[..., 3] = 255
                a = dither(a)
                a[glass, 3] = 0
            elif kind.startswith("hole:"):   # opaco con un hueco (la ventana) / opaque with a hole (the window)
                a[..., 3] = 255
                a = dither(a)
                hx, hy, hw, hh, m = (int((float(v) - (y if i == 1 else 0)) * D) for i, v in enumerate(kind[5:].split(",")))
                a[hy + m:hy + hh - m, hx + m:hx + hw - m, 3] = 0
                cx, cy = hx + hw // 2, hy + hh // 2
                fr = rgb("#8a8696") + (255,)
                if m:         # con margen, lleva cruceta / with a margin, it gets a crossbar
                    a[hy + m:hy + hh - m, cx - 5:cx + 5] = fr
                    a[cy - 5:cy + 5, hx + m:hx + hw - m] = fr
            Image.fromarray(a).save(os.path.join(OUT, n + ".png"))
        br.close()
    with open(os.path.join(ROOT, "scripts", "endings", "ending_parts.gd"), "w") as f:
        f.write("class_name EndingParts\n## Generado por tools/ending_art.py: no editar a mano.\n## Generated by tools/ending_art.py: do not edit by hand.\n"
                "## Dónde queda la esquina de cada pieza respecto a su articulación, en píxeles del dibujo\n## Where each part's corner sits relative to its joint, in drawn pixels\n\nconst D := %g        # píxeles del dibujo por unidad de la escena / drawn pixels per scene unit\nconst AT := {\n" % D)
        for n in sorted(pivots):
            f.write('\t"%s": Vector2(%d, %d),\n' % ((n,) + pivots[n]))
        f.write("}\n\n## Medidas del esqueleto de cada edad: torso, brazo, antebrazo, muslo, espinilla\n## Skeleton measurements for each age: torso, arm, forearm, thigh, shin\nconst BONES := {\n")
        for n, b in BODY.items():
            f.write('\t"%s": [%g, %g, %g, %g, %g],\n' % (n, b["T"], b["A"][0], b["A"][1], b["L"][0], b["L"][1]))
        f.write("}\n\n## El brazo: ancho, manga, piel, puño, manga corta, raya / The arm: width, sleeve, skin, cuff, short sleeve, stripe\nconst ARM := {\n")
        for n, b in BODY.items():
            aw, top, sk, cuff, short, st = arm_look(n, b)
            f.write('\t"%s": [%g, Color("%s"), Color("%s"), Color("%s"), %s, "%s", "%s"],\n' % (n, aw, top, sk, cuff, "true" if short else "false", sk[1:], st))
        f.write("}\n\n## Radio de la cabeza de cada edad / Each age's head radius\nconst HEAD_R := {\n")
        for n, h in HEADS.items():
            f.write('\t"%s": %g,\n' % (n, h["r"]))
        f.write("}\n")


import ending_cast
ending_cast.cast(sys.modules[__name__])
hero()
if __name__ == "__main__":
    try:
        import ending_sets
        import ending_places
        ending_places.build(sys.modules[__name__], ending_sets.build(sys.modules[__name__]))
    except ImportError as e:
        print(e)
    render(sys.argv[1:] or None)
