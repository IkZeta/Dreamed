"""Arte del final solitario: Kroker de perfil en cada edad (por piezas, con rodillas y codos), la
gente que se cruza y los decorados en varias capas de profundidad. Se pinta directamente a la
resolución de la escena (640 x 360) con SVG sin suavizar, contorno de tinta y tramado de Bayer.
Art for the lonely ending: Kroker in profile at every age (in parts, with knees and elbows), the
passers-by and the sets in several depth layers. Painted straight at the scene's resolution
(640 x 360) with unsmoothed SVG, an ink outline and Bayer dithering.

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


def layer(name, w, body, kind="opaque", y=0, h=360):
    ART[name] = (0, y, w, h, body, kind)


# --- Kroker de perfil / Kroker in profile --------------------------------------------------

SKIN = "#e9c6b0"
FACE = ("M-0.55,0.75 C-0.95,0.45 -1.0,-0.4 -0.7,-0.75 C-0.35,-1.1 0.4,-1.08 0.72,-0.7 C0.9,-0.48 0.93,-0.25 0.91,-0.06 "
        "L1.05,0.17 Q1.04,0.27 0.92,0.28 C0.95,0.4 0.94,0.5 0.87,0.57 C0.87,0.78 0.6,0.92 0.3,0.92 C0.0,0.95 -0.3,0.92 -0.55,0.75 Z")

# edad: radio, estirón vertical, pelo, piel, y rasgos / age: radius, vertical stretch, hair, skin and features
HEADS = {
    "kidpj": dict(r=36, sy=1.0, hair="#17151f", style="kid", blush=1, bed=1),
    "kid": dict(r=36, sy=1.0, hair="#17151f", style="kid", blush=1),
    "teen": dict(r=32, sy=1.03, hair="#191722", style="teen", acne=1),
    "suit": dict(r=28, sy=1.08, hair="#1c1a26", style="neat", bags=1),
    "forty": dict(r=28, sy=1.08, hair="#34323e", style="neat", bags=1, stubble=1, lines=1, temple="#7c7a86"),
    "mid": dict(r=27.5, sy=1.08, hair="#6c6a76", style="thin", bags=1, stubble=1, lines=2, temple="#a4a2ae"),
    "old": dict(r=27, sy=1.06, hair="#d4d2da", style="bald", bags=1, lines=3, moustache=1),
}

HAIRS = {
    "kid": "M-0.62,0.46 C-1.14,0.1 -1.16,-0.55 -0.8,-0.94 C-0.42,-1.3 0.45,-1.27 0.86,-0.84 C1.04,-0.64 1.07,-0.38 1.0,-0.08 L0.88,-0.32 L0.77,-0.02 L0.6,-0.34 L0.45,-0.06 L0.28,-0.36 L0.1,-0.16 L0.03,0.02 L-0.06,-0.08 L-0.16,0.1 L-0.3,-0.02 L-0.32,0.34 L-0.44,0.3 L-0.5,0.5 Z",
    "teen": "M-0.66,0.82 C-1.2,0.5 -1.2,-0.6 -0.82,-0.98 C-0.42,-1.34 0.5,-1.3 0.92,-0.84 C1.14,-0.56 1.16,-0.16 1.04,0.16 L0.94,-0.1 L0.82,0.2 L0.68,-0.16 L0.52,0.1 L0.34,-0.26 L0.16,0.06 L0.08,0.34 L-0.02,0.1 L-0.12,0.3 L-0.26,0.1 L-0.3,0.62 L-0.42,0.5 L-0.5,0.86 Z",
    "neat": "M-0.6,0.4 C-1.06,0.1 -1.08,-0.5 -0.76,-0.86 C-0.4,-1.2 0.4,-1.24 0.84,-0.86 C0.98,-0.72 0.98,-0.56 0.9,-0.44 C0.7,-0.6 0.4,-0.58 0.12,-0.46 L0.08,-0.1 L0.02,0.14 L-0.08,0.02 L-0.26,-0.04 L-0.34,0.26 L-0.46,0.36 Z",
    "thin": "M-0.6,0.42 C-1.02,0.1 -1.04,-0.45 -0.74,-0.8 C-0.42,-1.08 0.1,-1.12 0.46,-0.98 C0.56,-0.9 0.5,-0.82 0.36,-0.78 C0.16,-0.72 0.08,-0.56 0.06,-0.4 L0.06,-0.08 L0.0,0.14 L-0.1,0.02 L-0.26,-0.04 L-0.34,0.28 L-0.46,0.38 Z",
    "bald": "M-0.58,0.56 C-1.02,0.3 -1.08,-0.2 -0.88,-0.5 C-0.76,-0.62 -0.6,-0.6 -0.5,-0.44 C-0.4,-0.3 -0.2,-0.3 -0.02,-0.26 L0.04,-0.06 L-0.02,0.12 L-0.1,0.02 L-0.24,0.0 L-0.3,0.34 L-0.42,0.42 L-0.46,0.6 Z",
}


def head(name, r, sy, hair, style, blink, **k):
    ry = r * sy
    q = lambda d: scale(d, r, ry)
    sk = mix(SKIN, "#c8b0a8", 0.35 * k.get("lines", 0) / 3)
    b = V(q("M-0.52,0.4 L-0.46,1.3 L0.16,1.3 L0.2,0.7 Z"), dk(sk, 0.16), 2, 4)
    b += V(q(FACE), sk, 4, 3, 0.2, 0.25)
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
        b += S(q("M0.36,-0.66 L0.76,-0.6"), dk(sk, 0.22), 1) + S(q("M0.18,0.22 L0.3,0.24"), dk(sk, 0.25), 1) + S(q("M0.3,0.6 Q0.36,0.74 0.5,0.82"), dk(sk, 0.25), 1) + S(q("M-0.1,0.86 L0.12,1.06"), dk(sk, 0.3), 1)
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
        b += P(q("M0.5,0.1 Q0.66,-0.06 0.84,0.11 Q0.66,0.1 0.5,0.13 Z"), dk(sk, 0.2)) + S(q("M0.52,0.12 Q0.66,0.06 0.82,0.13"), INK, 1)
    # Ceja caída / Sloping brow
    brow = k.get("temple", hair) if style != "bald" else "#c4c2cc"
    b += S(q("M0.46,-0.14 Q0.62,-0.27 0.84,-0.3"), brow if style in ("bald", "thin") else hair, 2.2 if style == "bald" else 1.6)
    # Boca hacia abajo / Downturned mouth
    if k.get("moustache"):
        b += V(q("M0.96,0.3 C0.84,0.28 0.62,0.36 0.5,0.62 C0.66,0.62 0.86,0.6 0.95,0.5 Z"), hair, 1, 2)
        b += S(q("M0.86,0.64 Q0.78,0.62 0.7,0.68"), "#7a4650", 1)
    else:
        b += S(q("M0.88,0.55 Q0.76,0.53 0.65,0.65"), "#85485a", 1.4)
    # Pelo, con mechones y brillo / Hair, with strands and shine
    hd = q(HAIRS[style])
    strands = ""
    rng = random.Random(9)
    for i in range(16):
        a = -2.9 + i * 0.17
        x0, y0 = math.cos(a) * 1.04, math.sin(a) * 1.1
        strands += S(q("M%.3f,%.3f Q%.3f,%.3f %.3f,%.3f" % (x0 * 0.35 - 0.1, y0 * 0.45 - 0.35, x0 * 0.8, y0 * 0.86, x0 + rng.uniform(-0.1, 0.1), y0 * 0.7 + 0.3)), lt(hair, 0.1) if i % 2 else dk(hair, 0.4), 1)
    shine = S(q("M-0.62,-0.62 Q-0.2,-0.98 0.34,-0.92"), mix(hair, "#7f8ad8", 0.42), 2.6) + S(q("M-0.72,-0.4 Q-0.6,-0.6 -0.5,-0.68"), mix(hair, "#7f8ad8", 0.3), 1.6)
    b += V(hd, hair, 3, 2, 0.4, 0.05, strands + (shine if style != "bald" else ""))
    if style == "kid":
        b += V(q("M-0.3,-1.08 C-0.42,-1.4 -0.1,-1.5 0.14,-1.4 C0.0,-1.32 0.0,-1.2 0.1,-1.08 Z"), hair, 1, 1, 0.3, 0.05)
        if k.get("bed"):
            b += P(q("M-0.86,-0.7 L-1.16,-0.92 L-0.7,-0.92 Z M-0.96,-0.2 L-1.24,-0.26 L-1.0,-0.44 Z"), hair)
    if k.get("temple") and style != "bald":
        b += clip(hd, P(q("M-0.6,0.5 L-0.7,-0.1 Q-0.3,-0.24 0.1,-0.24 L0.1,0.3 Z"), k["temple"], 0.85))
    if style == "bald":
        b += S(q("M0.1,-0.92 Q0.42,-0.92 0.6,-0.72"), lt(sk, 0.5), 2)
    # Gafas redondas / Round glasses
    fr = "#2b2945"
    b += S(q("M0.36,0.03 L-0.06,0.05"), fr, 1.6)
    b += "<ellipse cx='%.1f' cy='%.1f' rx='%.1f' ry='%.1f' fill='#cfe0f0' fill-opacity='0.2' stroke='%s' stroke-width='2'/>" % (0.65 * r, 0.08 * ry, 0.28 * r, 0.28 * r, fr)
    b += S(q("M0.93,0.02 Q1.0,-0.02 1.04,0.0"), fr, 1.4) + S("M%.1f,%.1f q3,-4 0,-9" % (1.06 * r, 0.24 * ry), fr, 1.4)
    b += S("M%.1f,%.1f l%.1f,%.1f" % (0.52 * r, 0.16 * ry, 0.13 * r, -0.16 * r), "#ffffff", 1.2, 0.8)
    nx, ny = -0.16 * r, 1.0 * ry
    part("head_" + name + ("_blink" if blink else ""), -1.45 * r - nx, -1.7 * ry - ny, 2.8 * r, 3.1 * ry, "<g transform='translate(%.2f,%.2f)'>%s</g>" % (-nx, -ny, b))


# --- Cuerpos / Bodies ---
# T torso, w fondo, A brazo y antebrazo, L muslo, espinilla / T torso, w depth, A arm and forearm, L thigh, shin
BODY = {
    "kidpj": dict(T=44, w=36, A=(20, 24), L=(23, 21), aw=13, lw=16, top="#3d5296", bot="#3d5296", kind="pj", shoe="#b8506a"),
    "kid": dict(T=44, w=36, A=(20, 24), L=(23, 21), aw=13, lw=16, top="#7a3f48", bot="#4a4a66", kind="school", shoe="#3a2c2c"),
    "teen": dict(T=60, w=36, A=(27, 31), L=(35, 33), aw=14, lw=17, top="#55606e", bot="#3a4058", kind="hoodie", shoe="#b8b4b0"),
    "suit": dict(T=74, w=38, A=(33, 37), L=(43, 41), aw=14, lw=17, top="#343a52", bot="#2e3348", kind="suit", shoe="#221a1e"),
    "forty": dict(T=74, w=42, A=(33, 37), L=(43, 41), aw=15, lw=18, top="#4a4654", bot="#38343e", kind="suit", shoe="#221a1e"),
    "mid": dict(T=72, w=46, A=(32, 36), L=(42, 40), aw=16, lw=18, top="#6e5c4c", bot="#45404a", kind="cardigan", shoe="#3a2c26"),
    "old": dict(T=68, w=44, A=(30, 34), L=(39, 37), aw=16, lw=18, top="#4c4a4c", bot="#3a3838", kind="coat", shoe="#1e1a1c"),
}


def body(name, T, w, A, L, aw, lw, top, bot, kind, shoe):
    tx = lambda d: scale(d, w, T)
    shape = tx("M-0.42,0.06 C-0.6,-0.35 -0.66,-0.8 -0.3,-1.04 L0.2,-1.04 C0.44,-0.86 0.5,-0.4 0.44,0.06 Z")
    if kind in ("mid", "cardigan"):
        shape = tx("M-0.42,0.08 C-0.58,-0.35 -0.64,-0.8 -0.3,-1.04 L0.18,-1.04 C0.4,-0.86 0.62,-0.4 0.5,0.08 Z")
    folds = S(tx("M0.3,-0.2 Q0.0,-0.12 -0.3,-0.22"), dk(top, 0.3), 1) + S(tx("M0.36,-0.08 Q0.0,0.0 -0.34,-0.1"), dk(top, 0.3), 1) + S(tx("M-0.4,-0.6 Q-0.2,-0.5 -0.1,-0.34"), dk(top, 0.25), 1)
    b = ""
    y0, y1 = -T * 1.35, T * 0.2
    if kind == "pj":
        st = "".join(F(x, -T * 1.1, 3, T * 1.3, "#e6e0ee") for x in np.arange(-w * 0.55, w * 0.6, 8.5))
        b += V(shape, top, 3, 2, 0.3, 0.15, st + folds)
        b += F(-w * 0.44, 1, w * 0.88, 3, "#e6e0ee") + S(tx("M0.2,-1.04 Q0.36,-0.7 0.4,-0.2"), "#e6e0ee", 2)
        for y in (-0.72, -0.46, -0.2):
            b += E(0.36 * w, y * T, 1.5, 1.5, "#f6f0fa")
    elif kind == "school":
        b += V(shape, top, 3, 2, 0.32, 0.18, "".join(F(-w, y, 2 * w, 1, dk(top, 0.18)) for y in np.arange(-T, 4, 3)) + folds)
        b += F(-w * 0.43, 0, w * 0.88, 4, dk(top, 0.25)) + "".join(F(x, 0, 1, 4, dk(top, 0.45)) for x in np.arange(-w * 0.42, w * 0.44, 3))
        b += P(tx("M-0.26,-1.12 L0.26,-1.12 L0.36,-0.92 L0.1,-0.98 L-0.24,-1.0 Z"), "#dcd8d4")
        # Mochila / Backpack
        bag = tx("M-0.5,-0.98 C-1.2,-1.0 -1.3,-0.5 -1.18,-0.02 L-0.5,0.02 C-0.42,-0.4 -0.42,-0.7 -0.5,-0.98 Z")
        b = V(bag, "#39618a", 3, 3, 0.35, 0.25, F(-w * 1.3, -T * 0.42, w, 2, "#264666") + F(-w * 1.3, -T * 0.38, w, T * 0.3, "#325678") + F(-w * 1.0, -T * 0.34, 5, 2, "#c8a860")) + b
        b += S(tx("M-0.34,-0.98 Q0.16,-0.9 0.12,-0.56 Q0.06,-0.3 -0.42,-0.24"), "#264666", 4) + S(tx("M-0.34,-1.0 Q0.18,-0.92 0.13,-0.56"), "#4a7aa8", 1)
        b += V(tx("M-0.96,-0.5 q0.1,0 0.1,0.1 l0,0.16 l-0.2,0 l0,-0.16 q0,-0.1 0.1,-0.1 Z"), "#c8a860", 1, 1)
    elif kind == "hoodie":
        b += V(shape, top, 3, 2, 0.32, 0.18, folds + S(tx("M-0.1,-0.28 L0.16,-0.42 L0.46,-0.4"), dk(top, 0.4), 1.4) + P(tx("M-0.1,-0.28 L0.16,-0.42 L0.5,-0.4 L0.5,-0.08 L-0.12,-0.08 Z"), dk(top, 0.08)))
        b += F(-w * 0.43, 0, w * 0.88, 5, dk(top, 0.25)) + "".join(F(x, 0, 1, 5, dk(top, 0.45)) for x in np.arange(-w * 0.42, w * 0.44, 3))
        b += V(tx("M-0.34,-0.98 C-0.72,-1.0 -0.74,-1.28 -0.4,-1.24 C-0.1,-1.2 0.24,-1.2 0.28,-1.04 C0.26,-0.92 -0.1,-0.86 -0.34,-0.98 Z"), dk(top, 0.08), 2, 2)
        b += S(tx("M0.22,-1.0 Q0.3,-0.86 0.28,-0.72"), "#d8d4d0", 1.2) + S(tx("M0.12,-1.0 Q0.18,-0.88 0.16,-0.76"), "#d8d4d0", 1.2)
        b += S(tx("M-0.3,-1.08 Q0.1,-1.2 0.26,-1.02"), "#1c1a24", 3) + F(0.1 * w, -T * 1.1, 6, 5, "#c04a4a")
    elif kind == "suit":
        hem = tx("M-0.44,0.2 C-0.6,-0.35 -0.66,-0.8 -0.3,-1.04 L0.18,-1.04 C0.42,-0.86 0.46,-0.4 0.4,0.0 L0.34,0.2 Z")
        b += P(tx("M-0.3,-1.12 L0.24,-1.12 L0.42,-0.7 L0.4,-0.3 L0.0,-0.9 Z"), "#d8d4d6")
        b += V(tx("M0.2,-1.02 L0.32,-0.98 L0.42,-0.62 L0.36,-0.48 L0.28,-0.62 Z"), "#7c3a44", 1, 1)
        b += V(hem, top, 3, 2, 0.34, 0.18, folds + S(tx("M-0.42,0.2 L-0.38,-0.1"), dk(top, 0.5), 1.4) + S(tx("M0.02,-0.12 L0.26,-0.14"), dk(top, 0.5), 1.4) + F(0.02 * w, -T * 0.12, w * 0.24, 4, dk(top, 0.15)))
        b += V(tx("M0.02,-1.06 L0.22,-1.0 L0.36,-0.72 L0.38,-0.44 L0.16,-0.74 Z"), lt(top, 0.07), 1, 2) + E(0.33 * w, -T * 0.34, 1.3, 1.3, INK) + E(0.34 * w, -T * 0.16, 1.3, 1.3, INK)
        b += P(tx("M-0.28,-1.14 L0.2,-1.14 L0.26,-1.03 L-0.28,-1.03 Z"), "#e6e2e2")
        y1 = T * 0.3
    elif kind == "cardigan":
        b += P(tx("M-0.3,-1.12 L0.24,-1.12 L0.5,-0.6 L0.52,0.0 L0.2,0.0 Z"), "#9a9486") + clip(tx("M-0.3,-1.12 L0.24,-1.12 L0.5,-0.6 L0.52,0.0 L0.2,0.0 Z"), "".join(F(0.1 * w, y, w * 0.45, 1, "#868072") for y in np.arange(-T, 0, 4)))
        b += V(shape, top, 3, 2, 0.34, 0.2, "".join(F(x, -T * 1.1, 1, T * 1.3, dk(top, 0.16)) for x in np.arange(-w * 0.6, w * 0.6, 4)) + folds)
        b += P(tx("M0.2,-1.0 Q0.44,-0.7 0.5,0.04 L0.6,0.04 L0.6,-1.0 Z"), "#9a9486", 0.0)
        b += S(tx("M0.16,-1.04 Q0.36,-0.76 0.44,-0.5 Q0.5,-0.2 0.46,0.06"), dk(top, 0.3), 3)
        for y in (-0.44, -0.22, -0.02):
            b += E(0.45 * w, y * T, 1.6, 1.6, "#c8b090")
        b += F(-0.1 * w, -T * 0.26, w * 0.34, 2, dk(top, 0.4)) + F(-0.1 * w, -T * 0.24, w * 0.34, T * 0.2, dk(top, 0.08)) + F(-w * 0.44, 2, w * 0.94, 4, dk(top, 0.25))
    else:   # abrigo de viejo, con bufanda / old man's overcoat, with a scarf
        coat = tx("M-0.5,0.62 C-0.62,0.1 -0.72,-0.7 -0.32,-1.04 L0.2,-1.04 C0.46,-0.8 0.5,-0.2 0.5,0.6 Z")
        hb = "".join(S("M%.1f,%.1f l4,5" % (x + (int(y / 7) % 2) * 5, y), lt(top, 0.1), 1) for y in np.arange(-T * 1.05, T * 0.6, 7) for x in np.arange(-w * 0.8, w * 0.6, 10))
        b += V(coat, top, 4, 2, 0.36, 0.18, hb + folds + S(tx("M-0.2,0.6 L-0.14,0.1"), dk(top, 0.5), 1.4) + S(tx("M0.3,0.62 L0.32,-0.6"), dk(top, 0.45), 1.4))
        b += F(-0.04 * w, -T * 0.06, w * 0.3, 3, dk(top, 0.4)) + E(0.38 * w, -T * 0.4, 1.8, 1.8, INK) + E(0.4 * w, -T * 0.12, 1.8, 1.8, INK) + E(0.4 * w, T * 0.16, 1.8, 1.8, INK)
        b += V(tx("M-0.4,-1.02 C-0.44,-1.26 0.24,-1.3 0.36,-1.08 C0.38,-0.94 -0.2,-0.88 -0.4,-1.02 Z"), "#7a5048", 2, 2, 0.35, 0.2, "".join(F(x, -T * 1.3, 2, T * 0.5, "#946a5c") for x in range(-20, 20, 6)))
        b += V(tx("M0.1,-0.98 L0.3,-0.98 L0.36,-0.56 L0.14,-0.54 Z"), "#7a5048", 2, 1, 0.35, 0.2, "".join(F(0, y, 30, 2, "#946a5c") for y in np.arange(-T, 0, 6)))
        y1 = T * 0.72
    part("torso_" + name, -w * 1.45, y0, w * 2.2, y1 - y0, b)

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
    sk = SKIN if name != "old" else "#d8bcae"
    hand = "M%g,%g C%g,%g %g,%g %g,%g L%g,%g C%g,%g %g,%g %g,%g Z" % (-aw * 0.3, cuff - 1, -aw * 0.44, cuff + 5, -aw * 0.36, a2 + 1, -aw * 0.06, a2 + 3, aw * 0.16, a2 + 2, aw * 0.4, a2 - 2, aw * 0.36, cuff + 4, aw * 0.3, cuff - 1)
    b = V(hand, sk, 1.6, 1, 0.24, 0.2, S("M%g,%g L%g,%g" % (-aw * 0.08, a2 - 4, -aw * 0.06, a2 + 2), dk(sk, 0.3), 1) + S("M%g,%g L%g,%g" % (aw * 0.12, a2 - 4, aw * 0.12, a2 + 1), dk(sk, 0.3), 1))
    b += V("M%g,%g Q%g,%g %g,%g L%g,%g Z" % (aw * 0.2, cuff + 2, aw * 0.58, cuff + 6, aw * 0.42, cuff + 10, aw * 0.14, cuff + 7), sk, 1, 1)
    if kind == "suit":
        b += F(-aw * 0.36, cuff - 1, aw * 0.72, 3, "#dcd8da")
    b += V(fo, top, 2.4, 1, 0.3, 0.2, F(-1.5, -10, 3, a2, "#e6e0ee") if kind == "pj" else S("M%g,%g Q0,%g %g,%g" % (-aw * 0.4, cuff * 0.4, cuff * 0.5, aw * 0.4, cuff * 0.36), dk(top, 0.28), 1))
    b += F(-aw * 0.38, cuff - 3, aw * 0.76, 3, {"pj": "#e6e0ee"}.get(kind, dk(top, 0.25)))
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
    for n, h in HEADS.items():
        head(n, blink=False, **h)
        head(n, blink=True, **h)
    for n, b in BODY.items():
        body(n, **b)
    # Maletín y bastón / Briefcase and cane
    b = S("M-6,2 Q-6,-5 0,-5 Q6,-5 6,2", "#2a1c18", 2.4) + V("M-20,2 L20,2 L21,28 L-21,28 Z", "#5a3a2a", 3, 2, 0.35, 0.25, F(-24, 12, 50, 1.4, "#3a241a")) + F(-3, 9, 6, 6, "#c8a050") + F(-14, 9, 4, 5, "#3a241a") + F(10, 9, 4, 5, "#3a241a")
    part("case", -25, -9, 50, 41, b)
    # Gente: cabezas sin cara, tres peinados / People: faceless heads, three hairstyles
    for i, (h, r) in enumerate((("neat", 28), ("teen", 29), ("bun", 28))):
        q = lambda d: scale(d, r, r * 1.05)
        b = P(q("M-0.52,0.4 L-0.46,1.3 L0.16,1.3 L0.2,0.7 Z"), "#5a5a66") + P(q(FACE), "#767684")
        b += P(q(HAIRS["neat" if h == "bun" else h]), "#34343e")
        if h == "bun":
            b += E(-0.95 * r, -0.62 * r, 0.42 * r, 0.42 * r, "#34343e") + P(q("M-0.7,0.3 L-0.9,-0.6 L-0.2,-0.4 L-0.3,0.2 Z"), "#34343e")
        nx, ny = -0.16 * r, 1.05 * r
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
        pg = br.new_page(device_scale_factor=1)
        for n, (x, y, w, h, body_, kind) in ART.items():
            if kind == "part":
                x, y = math.floor(x) - 1, math.floor(y) - 1
                w, h = math.ceil(w) + 3, math.ceil(h) + 3
                pivots[n] = (x, y)
            if names and n not in names:
                continue
            pg.set_viewport_size({"width": int(w), "height": int(h)})
            pg.set_content("<body style='margin:0;background:transparent'><svg xmlns='http://www.w3.org/2000/svg' width='%d' height='%d' viewBox='%d %d %d %d' shape-rendering='crispEdges' style='display:block'>%s</svg></body>" % (w, h, x, y, w, h, body_))
            a = np.array(Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA"))
            if kind == "part":
                a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
                a = outline(a)
            elif kind == "opaque":
                a[..., 3] = 255
                a = dither(a)
            elif kind == "cut":       # recorte con contorno / cut-out with an outline
                a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
                a = outline(dither(a))
            elif kind == "clear":     # transparente, sin contorno / transparent, no outline
                a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
                a = dither(a)
            elif kind.startswith("hole:"):   # opaco con un hueco (la ventana) / opaque with a hole (the window)
                a[..., 3] = 255
                a = dither(a)
                hx, hy, hw, hh, m = (int(v) for v in kind[5:].split(","))
                a[hy + m:hy + hh - m, hx + m:hx + hw - m, 3] = 0
                cx, cy = hx + hw // 2, hy + hh // 2
                fr = rgb("#8a8696") + (255,)
                a[hy + m:hy + hh - m, cx - 2:cx + 2] = fr
                a[cy - 2:cy + 2, hx + m:hx + hw - m] = fr
            Image.fromarray(a).save(os.path.join(OUT, n + ".png"))
        br.close()
    with open(os.path.join(ROOT, "scripts", "endings", "ending_parts.gd"), "w") as f:
        f.write("class_name EndingParts\n## Generado por tools/ending_art.py: no editar a mano.\n## Generated by tools/ending_art.py: do not edit by hand.\n"
                "## Dónde queda la esquina de cada pieza respecto a su articulación / Where each part's corner sits relative to its joint\n\nconst AT := {\n")
        for n in sorted(pivots):
            f.write('\t"%s": Vector2(%d, %d),\n' % ((n,) + pivots[n]))
        f.write("}\n\n## Medidas del esqueleto de cada edad: torso, brazo, antebrazo, muslo, espinilla\n## Skeleton measurements for each age: torso, arm, forearm, thigh, shin\nconst BONES := {\n")
        for n, b in BODY.items():
            f.write('\t"%s": [%g, %g, %g, %g, %g],\n' % (n, b["T"], b["A"][0], b["A"][1], b["L"][0], b["L"][1]))
        f.write("}\n")


hero()
if __name__ == "__main__":
    try:
        import ending_sets
        ending_sets.build(sys.modules[__name__])
    except ImportError:
        pass
    render(sys.argv[1:] or None)
