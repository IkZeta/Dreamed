"""La Metrópolis (Acto 4): siete estéticas de ciudad. Para cada una se dibuja el fondo de
edificios (1920 x 304, se repite de lado a lado), la calle (1920 x 742), un coche aparcado, una
farola, el rascacielos que se derrumba y su montón de escombros. Y también la furgo de la Unidad
Especial, los policías y los antidisturbios con el uniforme de cada ciudad.
The Metropolis (Act 4): seven city looks. For each one we draw the building backdrop (1920 x 304,
tiles side to side), the street (1920 x 742), a parked car, a street lamp, the skyscraper that
collapses and its pile of rubble. Plus the Special Unit van, the police officers and the riot
police in each city's uniform.

Lo llama tools/make_sprites.py / Called by tools/make_sprites.py
"""
import math
import random

WB = 300          # donde la pared toca el suelo / where the wall meets the floor
FLOOR_H = 742
PERIOD = 1920

# Paleta y motivos de cada estética / Palette and motifs of each look
STYLES = {
    "synthwave": dict(sky=("#1a0b3a", "#7a1e6e", "#ff5fa0"), far="#2a1450", bld=("#24124a", "#341a66", "#4a2a8a"),
                      win=("#5ff2ff", "#ff5fa0", "#ffe36a"), trim="#ff5fa0", road="#1c1236", walk="#2c1c4e", curb="#ff5fa0",
                      line="#5ff2ff", car=("#ff5fa0", "#5ff2ff"), lamp="#5ff2ff", uni=("#1e1f2e", "#ff3aa0", "#5ff2ff"), van=("#1e1f2e", "#ff3aa0")),
    "steampunk": dict(sky=("#3a2418", "#8a5430", "#e0a45a"), far="#5a3a28", bld=("#6a3e28", "#8a5436", "#a86a42"),
                      win=("#ffd27a", "#ffb04a", "#f6e2a0"), trim="#c9961e", road="#5a4636", walk="#7a5e48", curb="#c9961e",
                      line="#c9961e", car=("#8a5436", "#c9961e"), lamp="#ffb04a", uni=("#2a3456", "#c9961e", "#e8e0d0"), van=("#5a3a28", "#c9961e")),
    # Ciudad de merienda: casas de emmental, cheddar y queso azul, tejados de cera roja, aceras de pan
    # de molde, plaza de galleta, calles de chocolate, césped de lechuga, árboles de uvas y fondue
    # Snack city: emmental, cheddar and blue-cheese houses, red-wax roofs, sliced-bread pavements, a
    # cracker plaza, chocolate streets, lettuce lawns, grape trees and fondue
    "cheese": dict(sky=("#8fd0ff", "#c8ecff", "#fff6d0"), far="#f2d35a", bld=("#fbf0d4", "#ffd95e", "#f59a2e"),
                   win=("#6a3a1a", "#8a4a22", "#fff6dc"), trim="#d8382e", road="#e8a85a", walk="#f7e6c0", curb="#b8702e",
                   line="#fff3dc", car=("#d8382e", "#fff1cc"), lamp="#fff0b0", uni=("#f2c94c", "#e0702a", "#fff6e0"), van=("#f2c94c", "#e0702a")),
    "aero": dict(sky=("#2a9fe0", "#8fe0ff", "#f4fdff"), far="#bfe8ff", bld=("#3aa8e8", "#5cc4f2", "#8ad8f8"),
                 win=("#1a7ac8", "#2ad0b0", "#ffffff"), trim="#2cc84a", road="#a8d8f0", walk="#d0ecf8", curb="#2cc84a",
                 line="#ffffff", car=("#4ac0f0", "#ffffff"), lamp="#ffffff", uni=("#f4fbff", "#4ac0f0", "#5fd07a"), van=("#f4fbff", "#4ac0f0")),
    "solarpunk": dict(sky=("#6ac0d8", "#bfe8d8", "#fff0c0"), far="#a8d8b8", bld=("#f2ece0", "#e0d8c8", "#ffffff"),
                      win=("#2a5a8a", "#3a7aa8", "#bfe8ff"), trim="#4fa85a", road="#8aa878", walk="#d8d0b8", curb="#4fa85a",
                      line="#f6e2a0", car=("#4fa85a", "#f6e2a0"), lamp="#f6e2a0", uni=("#3f7a4a", "#f6d993", "#e8f0d8"), van=("#e8f0d8", "#3f7a4a")),
    "dieselpunk": dict(sky=("#1a1014", "#5a2418", "#c86a2a"), far="#2a2024", bld=("#3a2c2c", "#4a3634", "#2e3a3c"),
                       win=("#ffd27a", "#ffb04a", "#fff0c0"), trim="#e0b53a", road="#3a3430", walk="#4e4844", curb="#e0b53a",
                       line="#e0b53a", car=("#5a1e1e", "#c9961e"), lamp="#ffd27a", uni=("#3a3a2e", "#c83a2a", "#c9961e"), van=("#2e2a30", "#c83a2a")),
    "brutalist": dict(sky=("#6a7080", "#9aa0ac", "#c8ccd4"), far="#7a7e88", bld=("#7e7a74", "#928e86", "#a6a198"),
                      win=("#1e2026", "#2a2e38", "#f2c86a"), trim="#f2b632", road="#8a8680", walk="#b2aea6", curb="#f2b632",
                      line="#e8e8e0", car=("#5a6a7a", "#c8c8c4"), lamp="#e8d8a0", uni=("#4a4e58", "#e8e8e0", "#c83a3a"), van=("#4a4e58", "#e8e8e0")),
    # Sueño 20: noir retrofuturista (en el juego se ve casi en blanco y negro, salvo el rojo)
    # Dream 20: retro-futurist noir (in game it shows almost in black and white, except red)
    "noir": dict(sky=("#0a0a10", "#1a1a24", "#3a3a48"), far="#1a1a22", bld=("#2c2a30", "#3c3a42", "#504c54"),
                 win=("#f0d8a0", "#d8bc80", "#fff0c8"), trim="#b8b0a0", road="#18181e", walk="#2e2e36", curb="#8a8478",
                 line="#e0303a", car=("#2a2a30", "#e0303a"), lamp="#ffe8b0", uni=("#26262c", "#e0303a", "#d8d0c0"), van=("#1c1c22", "#e0303a")),
}
ORDER = list(STYLES)


def build(ms):
    flat, rect_d, ellipse_d, mix, light, dark, shaded = ms.flat, ms.rect_d, ms.ellipse_d, ms.mix, ms.light, ms.dark, ms.shaded
    room_add, add = ms.room_add, ms.add

    def R(x, y, w, h, c):
        return "<rect x='%g' y='%g' width='%g' height='%g' fill='%s'/>" % (x, y, w, h, c)

    def C(x, y, r, c):
        return "<circle cx='%g' cy='%g' r='%g' fill='%s'/>" % (x, y, r, c)

    def P(pts, c):
        return "<path d='M%s Z' fill='%s'/>" % (" L".join("%g,%g" % p for p in pts), c)

    def facade(name, st, rng, x, top, w, h, col):
        bottom = top + h
        wins = st["win"]
        b = R(x, top, w, h, col)
        b += R(x, top, 6, h, dark(col, 0.25)) + R(x + w - 6, top, 6, h, light(col, 0.12))
        if name == "synthwave":
            b += "<rect x='%g' y='%g' width='%g' height='%g' fill='none' stroke='%s' stroke-width='3'/>" % (x + 3, top + 3, w - 6, h - 6, rng.choice([st["trim"], wins[0]]))
            for wy in range(int(top + 20), bottom - 40, 26):
                for wx in range(int(x + 16), int(x + w - 24), 24):
                    if rng.random() < 0.6:
                        b += R(wx, wy, 14, 12, rng.choice(wins))
            # Letrero de neón / Neon sign
            sx = x + w / 2 - 40
            b += R(sx, top + 30, 80, 26, "#140a2a") + "<rect x='%g' y='%g' width='80' height='26' fill='none' stroke='%s' stroke-width='3'/>" % (sx, top + 30, wins[1])
            b += R(sx + 10, top + 40, 60, 6, wins[0])
        elif name == "steampunk":
            for by in range(int(top), bottom, 12):
                off = 0 if (by // 12) % 2 else 14
                for bx in range(int(x + off), int(x + w), 28):
                    b += R(bx, by, 2, 12, dark(col, 0.2))
                b += R(x, by, w, 2, dark(col, 0.2))
            for wy in range(int(top + 26), bottom - 50, 46):
                for wx in range(int(x + 22), int(x + w - 40), 46):
                    b += R(wx, wy, 24, 30, "#2a1a14") + R(wx + 3, wy + 3, 18, 24, rng.choice(wins)) + R(wx + 11, wy + 3, 2, 24, "#2a1a14")
            # Tubería con engranaje / Pipe with a gear
            px = x + w - 30
            b += R(px, top - 20, 12, h + 20, st["trim"])
            gx, gy = x + 40, top + 20
            b += C(gx, gy, 18, st["trim"]) + C(gx, gy, 7, dark(st["trim"], 0.4))
            for k in range(8):
                a = k * math.pi / 4
                b += R(gx + math.cos(a) * 20 - 4, gy + math.sin(a) * 20 - 4, 8, 8, st["trim"])
            # Chimenea / Chimney
            b += R(x + w / 2 - 10, top - 40, 20, 40, dark(col, 0.3))
        elif name == "cheese":
            # Tres quesos según el color: azul (vetas), emmental (agujeros limpios) y cheddar (vetas
            # naranjas); ventanas redondeadas con marco de corteza y cortinas, y corteza abajo
            # Three cheeses by colour: blue (veins), emmental (clean holes) and cheddar (orange
            # streaks); rounded windows with rind frames and curtains, and a rind at the bottom
            kind = "blue" if col == st["bld"][0] else ("cheddar" if col == st["bld"][2] else "emmental")
            rind = {"blue": "#e2cfa0", "emmental": "#e6b44a", "cheddar": "#c8701e"}[kind]
            if kind == "blue":
                for i in range(int(w * h / 4400)):
                    vx, vy = rng.uniform(x + 6, x + w - 6), rng.uniform(top + 30, bottom - 20)
                    pts = [(vx, vy)]
                    for k in range(4):
                        vx += rng.uniform(-14, 14)
                        vy += rng.uniform(4, 12)
                        pts.append((vx, vy))
                    d = "M" + " L".join("%g,%g" % q for q in pts)
                    b += "<path d='%s' fill='none' stroke='%s' stroke-width='%g' stroke-linecap='round'/>" % (d, rng.choice(["#6f9fb8", "#5a8aa6", "#89b4c8"]), rng.uniform(2.5, 5))
                    b += C(pts[-1][0], pts[-1][1], rng.uniform(2, 4), "#4f7f98")
            elif kind == "emmental":
                for i in range(int(w * h / 7000)):
                    r = rng.uniform(9, 20)
                    cx, cy = rng.uniform(x + r + 4, x + w - r - 4), rng.uniform(top + r + 30, bottom - r - 24)
                    b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='%s'/>" % (cx, cy, r, r * 0.86, "#e8b43a")
                    b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='%s'/>" % (cx + r * 0.1, cy + r * 0.14, r * 0.78, r * 0.64, "#c8902a")
                    b += "<path d='M%g,%g A%g,%g 0 0 0 %g,%g' fill='none' stroke='%s' stroke-width='3'/>" % (cx - r * 0.8, cy + r * 0.2, r, r * 0.86, cx + r * 0.8, cy + r * 0.2, "#fff2a8")
            else:
                for i in range(int(w * h / 3000)):
                    cx, cy = rng.uniform(x + 8, x + w - 30), rng.uniform(top + 30, bottom - 30)
                    b += "<path d='M%g,%g q%g,%g %g,%g' fill='none' stroke='%s' stroke-width='3' stroke-linecap='round'/>" % (cx, cy, 10, -4, 22, 2, rng.choice(["#e08a22", "#ffb85a"]))
            fr = "#6a3a1a"
            for wy in range(int(top + 56), bottom - 70, 84):
                for wx in range(int(x + 28), int(x + w - 50), 98):
                    b += "<rect x='%g' y='%g' width='44' height='52' rx='22' fill='%s'/>" % (wx - 2, wy - 2, fr)
                    b += "<rect x='%g' y='%g' width='36' height='44' rx='18' fill='%s'/>" % (wx + 2, wy + 2, rng.choice(["#fff6dc", "#ffe9b0", "#cfe8f4"]))
                    b += "<path d='M%g,%g Q%g,%g %g,%g L%g,%g Z' fill='%s'/>" % (wx + 2, wy + 12, wx + 10, wy + 26, wx + 6, wy + 46, wx + 2, wy + 46, "#d8382e")
                    b += "<path d='M%g,%g Q%g,%g %g,%g L%g,%g Z' fill='%s'/>" % (wx + 38, wy + 12, wx + 30, wy + 26, wx + 34, wy + 46, wx + 38, wy + 46, "#d8382e")
                    b += R(wx - 6, wy + 46, 52, 7, "#8a5a2a") + R(wx - 6, wy + 46, 52, 2, "#b07a3a")
                    for k in range(3):
                        b += C(wx + 4 + k * 16, wy + 44, 5, "#5fae4a")
                        b += C(wx + 8 + k * 16, wy + 41, 2.5, "#e8402e")
            b += R(x, bottom - 18, w, 18, rind) + R(x, bottom - 18, w, 3, light(rind, 0.25)) + R(x, top, w, 8, light(col, 0.15))
        elif name == "aero":
            # Muro cortina de cristal con degradado, franjas brillantes, burbujas y remate verde
            # Glass curtain wall with a gradient, glossy bands, bubbles and a green top
            gid = "ag%d" % rng.randint(0, 99999)
            b += ("<defs><linearGradient id='%s' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='%s'/>"
                  "<stop offset='1' stop-color='%s'/></linearGradient></defs>") % (gid, light(col, 0.25), dark(col, 0.2))
            b += "<rect x='%g' y='%g' width='%g' height='%g' fill='url(#%s)'/>" % (x, top, w, h, gid)
            for mx in range(int(x + 40), int(x + w), 52):
                b += R(mx, top, 4, h, "#ffffff")
            for wy in range(int(top + 40), bottom - 20, 44):
                b += R(x, wy, w, 5, "#1a6aa8") + R(x, wy + 5, w, 2, "#ffffff")
            b += "<path d='M%g,%g L%g,%g L%g,%g L%g,%g Z' fill='#ffffff' opacity='0.4'/>" % (x + 10, top, x + 70, top, x + 20, bottom, x - 40, bottom)
            b += "<path d='M%g,%g L%g,%g L%g,%g L%g,%g Z' fill='#ffffff' opacity='0.25'/>" % (x + 120, top, x + 140, top, x + 90, bottom, x + 70, bottom)
            for i in range(3):
                bx, by, r = rng.uniform(x + 20, x + w - 20), rng.uniform(top + 30, bottom - 40), rng.uniform(8, 16)
                b += "<circle cx='%g' cy='%g' r='%g' fill='#ffffff' opacity='0.25' stroke='#ffffff' stroke-width='2'/>" % (bx, by, r)
                b += C(bx - r * 0.35, by - r * 0.35, r * 0.25, "#ffffff")
            b += "<rect x='%g' y='%g' width='%g' height='18' rx='9' fill='%s'/>" % (x + 6, top + 2, w - 12, st["trim"])
            b += "<rect x='%g' y='%g' width='%g' height='5' rx='3' fill='#c8ffd0'/>" % (x + 16, top + 5, w - 32)
        elif name == "solarpunk":
            # Estuco cálido, ventanas en arco con marco de madera y cristal turquesa, balcones de
            # listones con macetas de barro y plantas que cuelgan, y un jardín vertical en un lado
            # Warm stucco, arched windows with wooden frames and teal glass, slatted balconies with
            # clay pots and trailing plants, and a vertical garden down one side
            wood, glass = "#9a6a42", "#5fb8c8"
            for wy in range(int(top + 34), bottom - 60, 76):
                for wx in range(int(x + 30), int(x + w - 50), 70):
                    b += "<rect x='%g' y='%g' width='34' height='46' rx='17' fill='%s'/>" % (wx - 3, wy - 3, wood)
                    b += "<rect x='%g' y='%g' width='28' height='40' rx='14' fill='%s'/>" % (wx, wy, glass)
                    b += "<path d='M%g,%g L%g,%g' stroke='#c8f0f4' stroke-width='3'/>" % (wx + 6, wy + 30, wx + 18, wy + 8)
                    b += R(wx + 13, wy, 2, 40, wood)
                    if rng.random() < 0.6:
                        b += R(wx - 8, wy + 42, 44, 5, wood) + "".join(R(wx - 6 + k * 8, wy + 47, 3, 12, dark(wood, 0.15)) for k in range(6))
                        b += R(wx - 8, wy + 58, 44, 3, wood)
                        for k in range(2):
                            px = wx + 2 + k * 22
                            b += P([(px - 5, wy + 34), (px + 5, wy + 34), (px + 4, wy + 42), (px - 4, wy + 42)], "#c8784a")
                            b += C(px, wy + 31, 6, rng.choice(["#4fa85a", "#5fb86a"])) + C(px + 2, wy + 29, 2.5, rng.choice(["#ff8f8f", "#ffd060", "#ffffff"]))
                            for t in range(3):
                                b += C(px - 3 + t, wy + 44 + t * 7, 3.5, "#3f9a4a")
            gx = x + (8 if rng.random() < 0.5 else w - 26)
            for gy in range(int(top + 20), bottom - 24, 10):
                b += C(gx + 8 + math.sin(gy * 0.2) * 3, gy, 7, rng.choice(["#3f9a4a", "#4fa85a", "#6ab86a"]))
                if rng.random() < 0.15:
                    b += C(gx + 8, gy, 2.5, rng.choice(["#ffb0c8", "#fff0a0"]))
            b += R(x, bottom - 16, w, 16, "#d8c8a8") + R(x, bottom - 16, w, 3, "#efe4cc")
            # Placas solares / Solar panels
            for px in range(int(x + 10), int(x + w - 40), 44):
                b += P([(px, top), (px + 36, top), (px + 44, top - 16), (px + 8, top - 16)], "#2a4a8a")
                b += "<path d='M%g,%g L%g,%g' stroke='#8fb8f0' stroke-width='2'/>" % (px + 4, top - 8, px + 40, top - 8)
        elif name == "dieselpunk":
            # Art déco: zócalo de piedra crema, pilastras con remate dorado, ventanas altas con luz cálida,
            # sol naciente dorado arriba y estandartes rojos colgando
            # Art deco: cream stone base, pilasters with gold caps, tall warmly lit windows, a gold rising
            # sun on top and red banners hanging
            gold, cream, red = st["trim"], "#d8c8a8", "#b8302a"
            for fx in range(int(x + 12), int(x + w), 42):
                b += R(fx, top + 34, 10, h - 34, light(col, 0.16)) + R(fx, top + 34, 3, h - 34, light(col, 0.3))
                b += R(fx - 2, top + 28, 14, 8, gold)
            for wy in range(int(top + 52), bottom - 40, 44):
                for wx in range(int(x + 26), int(x + w - 20), 42):
                    lit = rng.random() < 0.7
                    b += R(wx, wy, 22, 32, "#1a1210") + R(wx + 2, wy + 2, 18, 28, rng.choice(st["win"]) if lit else "#2a2220")
                    b += R(wx + 10, wy + 2, 2, 28, "#1a1210") + R(wx + 2, wy + 14, 18, 2, "#1a1210")
                    if lit:
                        b += R(wx + 3, wy + 3, 6, 10, "#fff8e0")
            # Banda superior con abanico dorado / Top band with a gold fan
            b += R(x, top, w, 28, dark(col, 0.25)) + R(x, top + 24, w, 4, gold) + R(x, top, w, 3, gold)
            cx = x + w / 2
            for k in range(9):
                a = math.pi + math.pi * (k + 0.5) / 9
                b += "<path d='M%g,%g L%g,%g' stroke='%s' stroke-width='4'/>" % (cx, top + 24, cx + math.cos(a) * 22, top + 24 + math.sin(a) * 20, gold)
            b += C(cx, top + 24, 8, gold)
            # Estandarte rojo con insignia / Red banner with an emblem
            if rng.random() < 0.7:
                bx = x + rng.choice([40, w - 70])
                b += P([(bx, top + 32), (bx + 30, top + 32), (bx + 30, top + 120), (bx + 15, top + 108), (bx, top + 120)], red)
                b += R(bx, top + 32, 30, 4, gold) + C(bx + 15, top + 62, 8, gold) + C(bx + 15, top + 62, 4, red)
            b += R(x, bottom - 22, w, 22, cream) + R(x, bottom - 22, w, 3, "#f0e4c8") + R(x, bottom - 6, w, 6, dark(cream, 0.3))
        elif name == "noir":
            # Art déco retrofuturista: escalonado, ojos de buey, ventanales con persianas venecianas,
            # aletas cromadas y un rótulo de neón rojo vertical
            # Retro-futurist art deco: setbacks, portholes, tall windows with venetian blinds, chrome
            # fins and a vertical red neon sign
            chrome = "#c8c4cc"
            for fx in range(int(x + 8), int(x + w), 62):
                b += R(fx, top, 6, h, light(col, 0.12)) + R(fx + 6, top, 2, h, dark(col, 0.3))
            for wy in range(int(top + 46), bottom - 40, 52):
                for wx in range(int(x + 22), int(x + w - 30), 62):
                    lit = rng.random() < 0.55
                    b += R(wx, wy, 34, 38, "#0e0e12")
                    if lit:
                        b += R(wx + 2, wy + 2, 30, 34, rng.choice(st["win"]))
                        for k in range(4):
                            b += R(wx + 2, wy + 6 + k * 8, 30, 3, "#6a5a40")
                    else:
                        b += R(wx + 2, wy + 2, 30, 34, "#1c1c24") + R(wx + 4, wy + 4, 8, 14, "#3a3a46")
            # Ojos de buey arriba / Portholes on top
            for px in range(int(x + 30), int(x + w - 20), 62):
                b += C(px, top + 24, 11, chrome) + C(px, top + 24, 7, "#101016")
                b += C(px - 2, top + 22, 2.5, "#fff0c8")
            # Rótulo de neón vertical / Vertical neon sign
            if rng.random() < 0.6:
                sx = x + rng.choice([14, w - 40])
                b += R(sx, top + 40, 26, 130, "#0e0e12") + R(sx + 3, top + 43, 20, 124, "#2a0a0e")
                for k in range(5):
                    b += R(sx + 7, top + 52 + k * 24, 12, 14, "#e0303a") + R(sx + 9, top + 54 + k * 24, 8, 3, "#ff9a9a")
            b += R(x, top, w, 10, chrome) + R(x, top + 10, w, 3, dark(col, 0.4))
            b += R(x, bottom - 18, w, 18, dark(col, 0.25)) + R(x, bottom - 18, w, 3, chrome)
        elif name == "brutalist":
            # Hormigón con tablas de encofrado y agujeros de los latiguillos / Concrete with board marks and tie holes
            for by in range(int(top), bottom, 16):
                b += R(x, by, w, 2, dark(col, 0.1))
                for bx in range(int(x + 12), int(x + w), 40):
                    b += R(bx + (by // 16 % 2) * 20, by + 6, 3, 3, dark(col, 0.25))
            # Costillas verticales y ventanas muy hundidas, con su sombra / Vertical ribs and deep-set windows with their shadow
            for wy in range(int(top + 34), bottom - 50, 62):
                for wx in range(int(x + 22), int(x + w - 40), 56):
                    b += R(wx - 6, wy - 6, 42, 42, light(col, 0.12))
                    b += R(wx, wy, 30, 30, "#16181e")
                    b += R(wx, wy, 30, 9, "#0c0d10") + R(wx, wy, 6, 30, "#0c0d10")
                    if rng.random() < 0.3:
                        b += R(wx + 8, wy + 12, 18, 14, st["win"][2])
                    b += R(wx - 8, wy + 36, 46, 8, light(col, 0.2)) + R(wx - 8, wy + 44, 46, 3, dark(col, 0.35))
                    if rng.random() < 0.25:
                        for k in range(4):
                            b += C(wx - 4 + k * 12, wy + 46 + (k % 2) * 6, 5, rng.choice(["#4a7a3a", "#5a8a4a"]))
            for rx in range(int(x), int(x + w), 125):
                b += R(rx, top, 10, h, dark(col, 0.18)) + R(rx + 10, top, 3, h, light(col, 0.1))
            # Paneles de balcón de colores (bloque soviético), musgo al pie y una pintada
            # Coloured balcony panels (Soviet block style), moss at the foot and a tag
            for wy in range(int(top + 34), bottom - 50, 62):
                for wx in range(int(x + 22), int(x + w - 40), 56):
                    if rng.random() < 0.3:
                        pc = rng.choice(["#e8a23a", "#d8603a", "#4a9aa8", "#c8c03a"])
                        b += R(wx - 8, wy + 30, 46, 14, pc) + R(wx - 8, wy + 30, 46, 3, light(pc, 0.25)) + R(wx - 8, wy + 44, 46, 3, dark(pc, 0.4))
            for mx in range(int(x), int(x + w), 14):
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='#5a7a4a' opacity='0.55'/>" % (mx + rng.uniform(0, 8), bottom - rng.uniform(2, 8), rng.uniform(5, 10), rng.uniform(3, 7))
            if rng.random() < 0.7:
                gx, gy = rng.uniform(x + 20, x + w - 90), bottom - rng.uniform(22, 40)
                tag = rng.choice(["#e8407a", "#3ab0e8", "#f2d03a", "#7ae05a"])
                b += "<path d='M%g,%g q8,-14 16,0 t16,0 q6,-10 14,-2 l10,-8 q6,8 0,12 l14,0' fill='none' stroke='#1a1a1e' stroke-width='7' stroke-linecap='round'/>" % (gx, gy)
                b += "<path d='M%g,%g q8,-14 16,0 t16,0 q6,-10 14,-2 l10,-8 q6,8 0,12 l14,0' fill='none' stroke='%s' stroke-width='4' stroke-linecap='round'/>" % (gx, gy, tag)
            # Señalética amarilla pintada y voladizo / Painted yellow signage and an overhang
            b += R(x, top + 6, w, 22, light(col, 0.1)) + R(x, top + 28, w, 5, dark(col, 0.35))
            b += R(x + 14, top + 12, 40, 10, st["trim"]) + R(x + 60, top + 12, 10, 10, "#c83a3a")
        return b

    def tower(name, st, rng):
        """El rascacielos que se cae: vestíbulo con marquesina abajo, cuerpo con su cara lateral en
        sombra y un remate propio de cada ciudad arriba (cúpula, aguja, cuña, jardín...).
        The skyscraper that falls: a lobby with a canopy at the bottom, a body with its side face in
        shade and each city's own crown on top (dome, spire, wedge, garden...)."""
        col = st["bld"][1]
        trim, wins = st["trim"], st["win"]
        x, w = -78, 140
        top, bottom = -470, -64
        b = "<ellipse cx='10' cy='0' rx='96' ry='16' fill='#000000' opacity='0.3'/>"
        # Cara lateral (da volumen) / Side face (gives volume)
        b += P([(x + w, top), (x + w + 18, top + 12), (x + w + 18, 0), (x + w, 0)], dark(col, 0.38))
        for wy in range(top + 30, bottom - 10, 34):
            b += P([(x + w + 4, wy), (x + w + 14, wy + 6), (x + w + 14, wy + 18), (x + w + 4, wy + 12)], dark(wins[0], 0.45))
        b += facade(name, st, rng, x, top, w, bottom - top, col)
        # Vestíbulo: base oscura, cristalera y marquesina / Lobby: dark base, glazing and a canopy
        base = dark(col, 0.3) if name != "cheese" else "#c8902a"
        b += R(x - 6, bottom, w + 12, 64, base) + R(x - 6, bottom, w + 12, 4, light(base, 0.25))
        b += R(x + 20, bottom + 14, w - 40, 50, "#1a1e2a") + R(x + 24, bottom + 18, w - 48, 46, light(wins[0], 0.15))
        b += R(x + w / 2 - 2, bottom + 18, 4, 46, "#1a1e2a") + R(x + 24, bottom + 18, w - 48, 6, "#ffffff")
        b += P([(x + 6, bottom + 8), (x + w - 6, bottom + 8), (x + w + 4, bottom + 16), (x - 4, bottom + 16)], trim)
        cx = x + w / 2
        # Remate de cada ciudad / Each city's crown
        if name == "synthwave":
            for k, (ww, hh) in enumerate(((120, 30), (90, 30), (60, 30))):
                yy = top - 30 * (k + 1)
                b += R(cx - ww / 2, yy, ww, hh, dark(col, 0.1 * k)) + R(cx - ww / 2, yy, ww, 4, trim)
                b += R(cx - ww / 2 + 8, yy + 12, ww - 16, 5, wins[0])
            b += R(cx - 3, top - 150, 6, 60, "#2a1c4e") + C(cx, top - 152, 7, wins[1]) + C(cx, top - 152, 14, wins[1]).replace("/>", " opacity='0.3'/>")
        elif name == "steampunk":
            b += R(cx - 64, top - 22, 128, 22, dark(col, 0.2)) + R(cx - 64, top - 22, 128, 4, trim)
            b += "<path d='M%g,%g A60,64 0 0 1 %g,%g Z' fill='%s'/>" % (cx - 58, top - 22, cx + 58, top - 22, "#4f8a7a")
            b += "<path d='M%g,%g A44,48 0 0 1 %g,%g' fill='none' stroke='%s' stroke-width='5'/>" % (cx - 40, top - 26, cx + 40, top - 26, "#6fb0a0")
            b += C(cx, top - 46, 20, "#f4ead0") + C(cx, top - 46, 20, "none").replace("fill='none'", "fill='none' stroke='%s' stroke-width='4'" % trim)
            b += "<path d='M%g,%g L%g,%g M%g,%g L%g,%g' stroke='#2a1a14' stroke-width='3'/>" % (cx, top - 46, cx, top - 60, cx, top - 46, cx + 10, top - 42)
            b += R(cx - 3, top - 124, 6, 40, trim) + C(cx, top - 126, 6, trim)
        elif name == "cheese":
            b += P([(cx - 74, top), (cx + 74, top), (cx + 74, top - 24), (cx - 50, top - 120)], "#ffc83a")
            b += P([(cx - 74, top), (cx + 74, top), (cx + 74, top - 10), (cx - 74, top - 10)], "#e0a020")
            for (hx, hy, r) in ((cx - 20, top - 50, 12), (cx + 30, top - 30, 9), (cx - 46, top - 22, 7)):
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='#d8a020'/>" % (hx, hy, r, r * 0.8)
            b += R(cx + 50, top - 70, 5, 46, "#7a4520") + P([(cx + 55, top - 70), (cx + 80, top - 62), (cx + 55, top - 54)], "#c8402a")
        elif name == "aero":
            b += "<path d='M%g,%g A74,74 0 0 1 %g,%g Z' fill='%s' opacity='0.9'/>" % (cx - 72, top, cx + 72, top, "#9fe0ff")
            b += "<path d='M%g,%g A54,54 0 0 1 %g,%g' fill='none' stroke='#ffffff' stroke-width='6' opacity='0.8'/>" % (cx - 52, top - 6, cx + 2, top - 60)
            b += "<path d='M%g,%g Q%g,%g %g,%g Q%g,%g %g,%g Z' fill='%s'/>" % (cx + 10, top - 70, cx + 60, top - 140, cx + 20, top - 160, cx - 10, top - 120, cx + 10, top - 70, trim)
            b += "<path d='M%g,%g Q%g,%g %g,%g' fill='none' stroke='#c8ffd0' stroke-width='3'/>" % (cx + 12, top - 76, cx + 30, top - 120, cx + 22, top - 150)
        elif name == "solarpunk":
            b += R(cx - 72, top - 16, 144, 16, "#8a6a4a") + R(cx - 72, top - 16, 144, 4, "#4fa85a")
            for (tx, r) in ((cx - 40, 26), (cx + 4, 32), (cx + 46, 22)):
                b += C(tx, top - 34, r, "#3f9a4a") + C(tx - r * 0.3, top - 40, r * 0.45, "#7fcf7a")
            b += R(cx + 52, top - 140, 4, 100, "#e8f0d8")
            for a in (0, 120, 240):
                ra = math.radians(a - 90)
                b += "<path d='M%g,%g L%g,%g' stroke='#ffffff' stroke-width='5' stroke-linecap='round'/>" % (cx + 54, top - 142, cx + 54 + math.cos(ra) * 30, top - 142 + math.sin(ra) * 30)
            b += C(cx + 54, top - 142, 5, "#cfd8c8")
        elif name in ("dieselpunk", "noir"):
            gold = trim if name == "dieselpunk" else "#c8c4cc"
            for k, ww in enumerate((120, 92, 64, 38)):
                yy = top - 24 * (k + 1)
                b += R(cx - ww / 2, yy, ww, 24, light(col, 0.05 * k)) + R(cx - ww / 2, yy, ww, 3, gold)
                for fx in range(int(cx - ww / 2 + 8), int(cx + ww / 2 - 6), 14):
                    b += R(fx, yy + 7, 5, 12, dark(wins[0], 0.1) if (fx // 14) % 2 else "#1a1210")
            b += P([(cx - 10, top - 96), (cx + 10, top - 96), (cx, top - 170)], gold)
            b += C(cx, top - 172, 6, "#e0303a" if name == "noir" else "#ffd27a")
        else:   # brutalist
            for (bx, bw, bh) in ((cx - 70, 70, 40), (cx - 10, 80, 64), (cx - 52, 44, 92)):
                b += R(bx, top - bh, bw, bh, light(col, 0.06)) + R(bx, top - bh, bw, 6, light(col, 0.2)) + R(bx + bw - 8, top - bh, 8, bh, dark(col, 0.2))
            b += R(cx + 24, top - 120, 5, 56, "#4a4e58") + R(cx + 14, top - 104, 26, 4, "#4a4e58") + C(cx + 26, top - 122, 5, "#c83a3a")
        return b

    def car(name, st, k):
        """Coche aparcado visto de lado, con forma de cada ciudad / Parked car seen from the side, in each city's shape"""
        body = st["car"][k]
        glass = "#bfe8ff" if name not in ("noir", "dieselpunk") else "#3a4050"
        b = "<ellipse cx='4' cy='2' rx='92' ry='12' fill='#000000' opacity='0.35'/>"
        if name in ("steampunk", "dieselpunk", "noir"):
            # Clásico de morro largo con guardabarros redondos / Long-nosed classic with round fenders
            b += shaded("M-86,-20 Q-88,-42 -64,-44 L-30,-46 Q-20,-74 10,-74 L40,-72 Q54,-70 62,-46 L80,-42 Q90,-38 88,-20 Z", body, rim=0.35)
            b += P([(-14, -48), (-4, -68), (14, -68), (14, -48)], glass) + P([(20, -48), (20, -68), (36, -66), (50, -48)], glass)
            b += "<path d='M-80,-24 Q-60,-52 -36,-24 M30,-24 Q54,-52 78,-24' fill='none' stroke='%s' stroke-width='6'/>" % dark(body, 0.35)
            b += R(-86, -26, 174, 5, st["car"][1 - k] if name == "dieselpunk" else "#c8c4cc")
        elif name == "cheese":
            b += shaded("M-84,-18 Q-86,-56 -40,-58 L50,-58 Q86,-56 84,-18 Z", body, rim=0.35)
            b += "<ellipse cx='-20' cy='-38' rx='10' ry='7' fill='%s'/><ellipse cx='30' cy='-30' rx='7' ry='5' fill='%s'/>" % (dark(body, 0.2), dark(body, 0.2))
            b += P([(-50, -58), (-30, -82), (34, -82), (54, -58)], glass) + R(0, -82, 4, 24, body)
        elif name == "aero":
            b += shaded("M-86,-20 Q-90,-50 -50,-54 Q-20,-86 30,-84 Q78,-80 88,-40 L88,-20 Z", body, rim=0.5)
            b += "<path d='M-34,-56 Q-10,-80 30,-78 Q60,-74 70,-54 Z' fill='%s'/>" % glass
            b += "<path d='M-30,-60 Q-10,-76 20,-76' fill='none' stroke='#ffffff' stroke-width='4'/>"
        elif name == "solarpunk":
            b += shaded("M-80,-20 L-80,-60 Q-80,-78 -60,-78 L60,-78 Q80,-78 80,-60 L80,-20 Z", body, rim=0.35)
            b += R(-66, -70, 50, 26, glass) + R(-10, -70, 30, 26, glass) + R(26, -70, 44, 26, glass)
            b += P([(-60, -80), (60, -80), (52, -92), (-52, -92)], "#2a4a8a") + "<path d='M-48,-86 L48,-86' stroke='#8fb8f0' stroke-width='2'/>"
        elif name == "brutalist":
            b += shaded("M-84,-20 L-84,-50 L-50,-52 L-36,-76 L44,-76 L58,-52 L86,-50 L86,-20 Z", body, rim=0.3)
            b += P([(-30, -54), (-20, -70), (4, -70), (4, -54)], glass) + P([(12, -54), (12, -70), (38, -70), (48, -54)], glass)
        else:   # synthwave
            b += shaded("M-88,-20 L-86,-40 L-40,-50 L-14,-70 L40,-70 L70,-46 L90,-40 L88,-20 Z", body, rim=0.35)
            b += P([(-8, -52), (6, -66), (36, -66), (56, -50)], "#1a0b3a")
            b += R(-88, -32, 178, 3, "#5ff2ff") + R(78, -40, 10, 6, "#ffe36a") + R(-88, -38, 8, 6, "#ff3aa0")
        for wx in (-52, 52):
            b += C(wx, -16, 17, "#1a1820") + C(wx, -16, 8, "#8a8898") + C(wx, -16, 3, "#1a1820")
        return b

    # --- Baldosas del suelo (120 x 120, casan por los cuatro lados) / Ground tiles (120 x 120, tile on all four sides) ---
    T = 125

    def tiles(name, st):
        rng = random.Random(name + "tiles")
        road, walk, line, trim = st["road"], st["walk"], st["line"], st["trim"]
        # Baldosa de calle / Street paving
        b = R(0, 0, T, T, walk)
        if name == "synthwave":
            b += R(0, 0, T, 3, "#3a2266") + R(0, 0, 3, T, "#3a2266") + R(0, 0, 14, 3, "#ff3aa0")
        elif name == "steampunk":
            for gy, y in enumerate(range(0, T, 20)):
                for x in range(-20 + (gy % 2) * 15, T, 30):
                    b += "<rect x='%d' y='%d' width='27' height='17' rx='6' fill='%s'/>" % (x, y + 1, rng.choice([walk, light(walk, 0.08), dark(walk, 0.1)]))
        elif name == "cheese":
            # Rebanada de pan de molde: miga con poros y corteza dorada / Slice of sandwich bread: crumb with pores and a golden crust
            b += R(0, 0, T, T, "#d39a4f") + "<rect x='5' y='5' width='%d' height='%d' rx='16' fill='%s'/>" % (T - 10, T - 10, walk)
            b += "<rect x='5' y='5' width='%d' height='6' rx='3' fill='#ffffff' opacity='0.35'/>" % (T - 10)
            for i in range(16):
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='%s'/>" % (rng.uniform(16, T - 16), rng.uniform(16, T - 16), rng.uniform(1.5, 3.2), rng.uniform(1, 2), "#e2c890")
        elif name == "aero":
            b += R(0, 0, T, 2, "#b4dcf0") + R(0, 0, 2, T, "#b4dcf0") + R(2, 2, T - 2, 2, "#f4fbff") + R(2, 2, 2, T - 2, "#f4fbff")
            b += "<ellipse cx='40' cy='34' rx='26' ry='8' fill='#ffffff' opacity='0.6'/>"
        elif name == "solarpunk":
            # Baldosas de barro cocido con juntas de musgo / Terracotta tiles with mossy joints
            b += R(0, 0, T, T, "#9fbf7a")
            for (x, y) in ((0, 0), (62, 0), (0, 62), (62, 62)):
                c0 = rng.choice(["#e0a07a", "#d8946c", "#e8ac84"])
                b += "<rect x='%d' y='%d' width='58' height='58' rx='5' fill='%s'/>" % (x + 2, y + 2, c0)
                b += R(x + 4, y + 3, 54, 3, light(c0, 0.18))
            for i in range(4):
                b += C(rng.choice([61, 124, 0]) + rng.uniform(-1, 1), rng.uniform(8, 116), 2.5, "#7fae5a")
        elif name == "dieselpunk":
            # Plancha de acero remachada, con óxido / Riveted steel plate, with rust
            b += R(0, 0, T, 4, dark(walk, 0.45)) + R(0, 0, 4, T, dark(walk, 0.45)) + R(4, 4, T - 4, 2, light(walk, 0.12))
            for k in range(8, T, 22):
                b += C(k, 12, 2.5, "#8a8078") + C(12, k, 2.5, "#8a8078")
            for i in range(2):
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='#7a4a2a' opacity='0.45'/>" % (rng.uniform(30, 100), rng.uniform(30, 100), rng.uniform(8, 16), rng.uniform(5, 9))
        elif name == "brutalist":
            # Losa grande con bisel, juntas y agujeros de encofrado / Big slab with a bevel, joints and formwork holes
            b += R(0, 0, T, 4, dark(walk, 0.3)) + R(0, 0, 4, T, dark(walk, 0.3)) + R(4, 4, T - 4, 3, light(walk, 0.12)) + R(4, 4, 3, T - 4, light(walk, 0.12))
            for (x, y) in ((24, 24), (100, 24), (24, 100), (100, 100)):
                b += C(x, y, 3, dark(walk, 0.3))
            for i in range(10):
                b += R(rng.uniform(8, 112), rng.uniform(8, 112), 3, 3, dark(walk, 0.1) if i % 2 else light(walk, 0.08))
        if name == "noir":
            # Asfalto mojado con reflejos / Wet asphalt with reflections
            b += R(0, 0, T, 3, dark(walk, 0.4)) + R(0, 0, 3, T, dark(walk, 0.4))
            for i in range(3):
                x, y = rng.uniform(10, 100), rng.uniform(10, 110)
                b += R(x, y, rng.uniform(14, 30), 3, light(walk, 0.25))
            b += "<ellipse cx='%g' cy='%g' rx='22' ry='8' fill='#4a4a58'/>" % (rng.uniform(30, 90), rng.uniform(30, 90))
        room_add("city_%s_pave" % name, 0, 0, T, T, b, colors=8, outline=None, tile=True)
        # Baldosa de la plaza (dibujo propio) / Plaza tile (own pattern)
        b = R(0, 0, T, T, road)
        if name == "synthwave":
            b += R(0, 0, T, 2, "#2a1c4e") + R(0, 0, 2, T, "#2a1c4e") + R(60, 60, 6, 6, "#5ff2ff")
        elif name == "steampunk":
            # Adoquín en espiga / Herringbone cobbles
            b += R(0, 0, T, T, dark("#7a5e48", 0.25))
            for gy in range(0, T, 25):
                for gx in range(0, T, 50):
                    o = (gy // 25) % 2 * 25
                    b += "<rect x='%d' y='%d' width='46' height='21' rx='5' fill='%s'/>" % ((gx + o) % T - 2, gy + 2, rng.choice(["#7a5e48", "#86684e", "#6e5440"]))
                    b += "<rect x='%d' y='%d' width='46' height='21' rx='5' fill='%s'/>" % ((gx + o) % T - 2 - T, gy + 2, rng.choice(["#7a5e48", "#86684e", "#6e5440"]))
        elif name == "cheese":
            # Galleta salada con agujeritos / Cracker with little holes
            # Galleta salada: borde suave (que no se note la cuadrícula), agujeritos y granos de sal
            # Cracker: soft edge (so the grid doesn't show), little holes and salt grains
            b += R(0, 0, T, T, "#e6b665") + "<rect x='3' y='3' width='%d' height='%d' rx='10' fill='#f0c674'/>" % (T - 6, T - 6)
            b += R(10, 5, T - 20, 2, "#f8d898")
            for gy in range(31, T - 20, 32):
                for gx in range(31, T - 20, 32):
                    b += C(gx + 1, gy + 1, 3, "#f8d898") + C(gx, gy, 3, "#c08440")
            for i in range(7):
                b += R(rng.uniform(12, T - 14), rng.uniform(12, T - 14), 3, 2, "#fff6dc")
        elif name == "aero":
            # Baldosa de cristal con degradado, reflejo en diagonal, burbuja y hojita verde
            # Glass tile with a gradient, a diagonal reflection, a bubble and a little green leaf
            b += ("<defs><linearGradient id='aq' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#bfeaff'/>"
                  "<stop offset='1' stop-color='#6cc0ec'/></linearGradient></defs>")
            b += R(0, 0, T, T, "#4aa8dc") + "<rect x='3' y='3' width='%d' height='%d' rx='8' fill='url(#aq)'/>" % (T - 6, T - 6)
            b += "<path d='M10,40 L40,10 L58,10 L10,58 Z' fill='#ffffff' opacity='0.35'/>"
            b += "<circle cx='92' cy='88' r='9' fill='#ffffff' opacity='0.25' stroke='#ffffff' stroke-width='2'/>" + C(89, 85, 2.5, "#ffffff")
            b += "<path d='M30,96 Q38,84 48,90 Q40,100 30,96 Z' fill='#5fd07a'/>"
        elif name == "solarpunk":
            # Trencadís: mosaico de trocitos de cerámica de colores sobre mortero claro
            # Trencadís: a mosaic of coloured ceramic shards on pale mortar
            b += R(0, 0, T, T, "#d8ccb0")
            pal = ["#fbf6ea", "#fbf6ea", "#e8f0e0", "#d8eef0", "#5fb8c8", "#7fcf7a", "#f2c94c", "#e88a6a"]
            for gy in range(4, T - 8, 20):
                for gx in range(4 + (gy // 20 % 2) * 10, T - 8, 20):
                    pts = [(gx + rng.uniform(0, 4), gy + rng.uniform(0, 4)), (gx + 17 + rng.uniform(-2, 1), gy + rng.uniform(0, 3)),
                           (gx + 17 + rng.uniform(-3, 0), gy + 17 + rng.uniform(-3, 0)), (gx + rng.uniform(0, 3), gy + 16 + rng.uniform(-2, 1))]
                    cc = rng.choice(pal)
                    b += P(pts, cc) + "<path d='M%g,%g L%g,%g' stroke='#ffffff' stroke-width='1.5' opacity='0.6'/>" % (pts[0][0] + 2, pts[0][1] + 2, pts[1][0] - 3, pts[1][1] + 2)
        elif name == "dieselpunk":
            b += R(0, 0, T, T, "#3e3a3c")
            # Terrazo oscuro con cuadrante de sol dorado art déco / Dark terrazzo with an art deco gold sunburst quarter
            b += R(0, 0, T, T, "#2e2a2c")
            for i in range(40):
                b += R(rng.uniform(0, 122), rng.uniform(0, 122), 3, 3, rng.choice(["#4a4446", "#6a6062", "#8a7a5a"]))
            for k in range(6):
                a = math.pi / 2 * (k + 0.5) / 6
                b += "<path d='M0,0 L%g,%g' stroke='#4a3e30' stroke-width='3'/>" % (math.cos(a) * 60, math.sin(a) * 60)
            b += "<path d='M60,0 A60,60 0 0 1 0,60' fill='none' stroke='#6a5430' stroke-width='4'/>"
            b += R(0, 0, T, 2, "#7a6030") + R(0, 0, 2, T, "#7a6030")
        elif name == "brutalist":
            # Losas de hormigón lavado (con su grava), una franja podotáctil amarilla, una rejilla de
            # desagüe y algún hierbajo saliendo de la junta
            # Exposed-aggregate concrete slabs (with their gravel), a yellow tactile strip, a drain
            # grate and the odd weed poking out of the joint
            b += R(0, 0, T, T, "#5e5a54")
            for (x, y, ww, hh) in ((3, 3, 74, 58), (80, 3, 42, 58), (3, 64, 42, 58), (48, 64, 74, 58)):
                c0 = rng.choice(["#8e8a84", "#96928a", "#88847e"])
                b += R(x, y, ww, hh, c0) + R(x, y, ww, 3, light(c0, 0.12))
                for i in range(int(ww * hh / 90)):
                    b += R(x + rng.uniform(2, ww - 4), y + rng.uniform(4, hh - 4), 2, 2, rng.choice(["#a8a49c", "#6e6a64", "#b4ae9e"]))
            b += R(80, 64 + 4, 42, 10, "#f2b632")
            for k in range(5):
                b += C(85 + k * 8, 73, 2, "#c8901a")
            b += R(14, 80, 22, 22, "#3a3a3e") + "".join(R(16 + k * 4, 82, 2, 18, "#1c1c20") for k in range(5))
            for k in range(3):
                b += "<path d='M%g,62 l-3,-7 M%g,62 l3,-6' stroke='#6a8a4a' stroke-width='2'/>" % (60 + k * 3, 61 + k * 3)
        if name == "noir":
            # Terrazo a cuadros en diagonal, blanco y negro / Diagonal black-and-white checked terrazzo
            b = R(0, 0, T, T, "#2a2a30")
            b += P([(T / 2, 0), (T, T / 2), (T / 2, T), (0, T / 2)], "#44434a")
            b += P([(T / 2, 14), (T - 14, T / 2), (T / 2, T - 14), (14, T / 2)], "#4e4d55")
            for i in range(12):
                b += R(rng.uniform(4, 118), rng.uniform(4, 118), 3, 3, "#5a5862" if i % 2 else "#222228")
            b += R(0, 0, T, 2, "#16161a") + R(0, 0, 2, T, "#16161a")
        room_add("city_%s_plaza" % name, 0, 0, T, T, b, colors=8, outline=None, tile=True)
        # Césped y flores / Grass and flowers
        gcol = {"solarpunk": "#5fb04a", "cheese": "#86c25a", "synthwave": "#2a6a5a", "dieselpunk": "#3a5a3a", "brutalist": "#5a7a4a", "aero": "#3cd060", "noir": "#2a3a2e"}.get(name, "#5fb86a")
        b = R(0, 0, T, T, gcol)
        if name == "cheese":
            # Lechuga: hojas rizadas con nervios / Lettuce: ruffled leaves with veins
            for i in range(7):
                x, y, r = rng.uniform(0, T), rng.uniform(0, T), rng.uniform(18, 28)
                for ox, oy in ((0, 0), (T, 0), (-T, 0), (0, T), (0, -T)):
                    cx, cy = x + ox, y + oy
                    pts = []
                    for k in range(14):
                        a = k * math.tau / 14
                        rr = r * (1.0 if k % 2 else 0.84)
                        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.7))
                    b += P(pts, rng.choice(["#9cd468", "#78b84c", "#a8dc78"]))
                    b += "<path d='M%g,%g L%g,%g' stroke='%s' stroke-width='2'/>" % (cx - r * 0.6, cy, cx + r * 0.6, cy - 2, "#d8f0b0")
        for i in range(14):
            x, y = rng.uniform(0, 112), rng.uniform(0, 112)
            b += R(x, y, 4, 8, light(gcol, 0.18)) + R(x + 3, y + 2, 3, 6, dark(gcol, 0.15))
        if name == "solarpunk":
            for i in range(8):
                x, y = rng.uniform(8, 116), rng.uniform(8, 116)
                b += "".join(C(x + math.cos(k * 1.256) * 3, y + math.sin(k * 1.256) * 3, 2, "#ffffff") for k in range(5)) + C(x, y, 1.6, "#f2c94c")
        elif name == "brutalist":
            for i in range(5):
                x, y = rng.uniform(8, 116), rng.uniform(8, 116)
                b += C(x, y, 3.5, "#f2d03a") + C(x, y, 1.4, "#c8901a")
            for i in range(3):
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='#4a6a3a' opacity='0.6'/>" % (rng.uniform(15, 110), rng.uniform(15, 110), rng.uniform(8, 14), rng.uniform(4, 7))
        elif name == "aero":
            for i in range(3):
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='#ffffff' opacity='0.22'/>" % (rng.uniform(15, 110), rng.uniform(15, 110), rng.uniform(10, 18), rng.uniform(3, 5))
        room_add("city_%s_grass" % name, 0, 0, T, T, b, colors=6, outline=None, tile=True)
        for i in range(10):
            x, y = rng.uniform(8, 104), rng.uniform(8, 104)
            if name == "cheese":
                # Tomatitos cherry y aceitunas / Cherry tomatoes and olives
                if i % 3:
                    b += C(x, y, 6, "#e8402e") + C(x - 2, y - 2, 2, "#ffb0a0") + R(x - 1, y - 7, 2, 3, "#3f8a2a")
                else:
                    b += "<ellipse cx='%g' cy='%g' rx='5' ry='4' fill='#3a4a2a'/>" % (x, y) + C(x, y, 1.6, "#e8402e")
                continue
            col = rng.choice(["#ff8fb0", "#f6d993", "#ffffff", "#c8a0ff", "#ff6a6a"])
            b += C(x, y, 5, col) + C(x, y, 2, "#fff0a0")
        room_add("city_%s_flowers" % name, 0, 0, T, T, b, colors=10, outline=None, tile=True)
        # Agua (del color de cada sueño) / Water (in each dream's colour)
        wcol = {"cheese": "#ffbd3c", "synthwave": "#3a1a8a", "steampunk": "#3a5a6a", "dieselpunk": "#2a3a4a", "brutalist": "#5a7a8a", "noir": "#1a2030"}.get(name, "#4ac0f0")
        b = R(0, 0, T, T, wcol)
        if name == "cheese":
            # Fondue: remolinos claros y burbujas / Fondue: light swirls and bubbles
            for i in range(4):
                x, y = rng.uniform(10, 110), rng.uniform(10, 110)
                b += "<path d='M%g,%g q12,-8 24,0 q12,8 24,0' fill='none' stroke='#ffe9a0' stroke-width='3'/>" % (x - 24, y)
            for i in range(5):
                x, y, r = rng.uniform(10, 110), rng.uniform(10, 110), rng.uniform(3, 7)
                b += C(x, y, r, "#e8952a") + C(x - r * 0.3, y - r * 0.3, r * 0.4, "#fff3c0")
        for i in range(5):
            x, y = rng.uniform(0, 100), rng.uniform(0, 110)
            b += R(x, y, 22, 3, light(wcol, 0.35))
        room_add("city_%s_water" % name, 0, 0, T, T, b, colors=6, outline=None, tile=True)
        # Tejado (casa por los lados) / Roof (tiles at the sides)
        rc = st["bld"][0]
        b = R(0, 0, T, T, dark(rc, 0.1))
        if name == "synthwave":
            b += R(30, 40, 20, 14, "#1a0b3a") + R(80, 90, 14, 10, "#5ff2ff")
        elif name == "steampunk":
            for y in range(0, T, 20):
                for x in range(-10 + (y // 20 % 2) * 15, T, 30):
                    b += "<path d='M%d,%d Q%d,%d %d,%d' fill='%s'/>" % (x, y + 20, x + 15, y, x + 30, y + 20, "#a86a42")
        elif name == "cheese":
            # Cera roja de gouda, brillante / Shiny red gouda wax
            b += R(0, 0, T, T, "#d8382e") + R(0, 0, T, 6, "#b02a22") + "<path d='M10,30 Q40,18 70,30' fill='none' stroke='#f07a64' stroke-width='5'/>"
            b += "<path d='M50,84 Q80,74 110,86' fill='none' stroke='#f07a64' stroke-width='4'/>"
        elif name == "aero":
            b += R(0, 0, T, T, "#c8ecff") + R(0, 10, T, 14, "#ffffff")
        elif name == "solarpunk":
            b += R(0, 0, T, T, "#5fb86a") + R(14, 14, 44, 36, "#2a4a8a") + R(64, 70, 44, 36, "#2a4a8a") + "<path d='M14,32 L58,32 M64,88 L108,88' stroke='#8fb8f0' stroke-width='3'/>"
        elif name == "dieselpunk":
            b += R(0, 0, T, T, "#3a363c")
            for k in range(10, T, 25):
                b += C(k, 10, 3, "#6a6468") + C(k, 110, 3, "#6a6468")
        elif name == "brutalist":
            b += R(0, 0, T, T, "#9a9a98") + R(20, 20, 30, 24, "#7a7a78") + R(24, 24, 22, 4, "#5a5a58")
        room_add("city_%s_roof" % name, 0, 0, T, T, b, colors=8, outline=None, tile=True)
        # Fachadas (240 x 240, casan por los lados): ventanas, escaparate y la de la torre (240 x 360)
        # Facades (240 x 240, tile at the sides): windows, shop front and the tower's (240 x 360)
        rng2 = random.Random(name + "facade")
        room_add("city_%s_facade" % name, 0, 0, 250, 250, facade(name, st, rng2, 0, 0, 250, 250, st["bld"][1]), colors=14, outline=None, tile=True)
        shop = facade(name, st, rng2, 0, 0, 250, 250, st["bld"][2])
        shop += R(20, 120, 200, 100, "#1e1f2e") + R(26, 126, 188, 88, light(st["win"][0], 0.3)) + R(26, 126, 188, 10, "#ffffff")
        shop += "".join(R(20 + k * 25, 96, 25, 24, (trim if k % 2 else "#ffffff")) for k in range(8))
        room_add("city_%s_shopfront" % name, 0, 0, 250, 250, shop, colors=14, outline=None, tile=True)
        room_add("city_%s_facade_tall" % name, 0, 0, 250, 375, facade(name, st, rng2, 0, 0, 250, 375, st["bld"][0]), colors=14, outline=None, tile=True)
        # Puerta / Door
        b = shaded(rect_d(12, 30, 100, 170), dark(st["bld"][1], 0.4), rim=0.2) + shaded(rect_d(22, 40, 36, 160), "#bfe8ff", outline=False, rim=0.4)
        b += shaded(rect_d(66, 40, 36, 160), "#bfe8ff", outline=False, rim=0.4) + R(0, 18, 125, 14, trim)
        room_add("city_%s_door" % name, 0, 10, 125, 192, b, colors=8)

    # --- Árbol, seto, farola, banco, rascacielos y escombros / Tree, hedge, lamp, bench, skyscraper and rubble ---
    def props(name, st):
        trunk = {"steampunk": "#4a3a3a", "dieselpunk": "#3a3438", "brutalist": "#5a5a58", "noir": "#26242a"}.get(name, "#7a5236")
        leaf = {"synthwave": "#ff3aa0", "cheese": "#f6c83a", "aero": "#5fd07a", "steampunk": "#8a6a3a", "dieselpunk": "#4a6a4a",
                "brutalist": "#6a8a5a", "solarpunk": "#3f9a4a", "noir": "#2e3a30"}[name]
        rng = random.Random(name + "props")
        b = "<ellipse cx='4' cy='0' rx='54' ry='15' fill='#000000' opacity='0.3'/>"
        # Tronco con raíces / Trunk with roots
        b += shaded("M-12,0 L-20,4 L-8,-4 L-9,-72 L9,-72 L8,-4 L20,4 L12,0 Z", trunk, rim=0.2)
        b += R(-3, -60, 3, 40, dark(trunk, 0.25))
        if name == "synthwave":
            # Palmera de neón con cocos / Neon palm with coconuts
            b += shaded("M-8,-70 Q-14,-110 -4,-150 L6,-150 Q-2,-110 8,-70 Z", trunk, rim=0.3)
            for k in range(6):
                b += R(-8 + k * 0.6, -80 - k * 12, 14, 3, dark(trunk, 0.3))
            for a in (-70, -35, 0, 35, 75, 115, 150):
                ang = math.radians(a - 90)
                ex, ey = math.cos(ang) * 64, -150 + math.sin(ang) * 46 + 24
                b += "<path d='M0,-152 Q%g,%g %g,%g' fill='none' stroke='%s' stroke-width='13' stroke-linecap='round'/>" % (ex * 0.5, -176 + math.sin(ang) * 30, ex, ey, dark(leaf, 0.25))
                b += "<path d='M0,-154 Q%g,%g %g,%g' fill='none' stroke='%s' stroke-width='7' stroke-linecap='round'/>" % (ex * 0.5, -178 + math.sin(ang) * 30, ex, ey - 2, leaf)
            b += C(-6, -146, 7, "#5ff2ff") + C(7, -144, 7, "#3ad0e0")
        elif name == "cheese":
            # Parra de uvas sobre un palito de pan: racimos morados con hojas de parra
            # Grape vine on a breadstick: purple bunches with vine leaves
            b = "<ellipse cx='4' cy='0' rx='50' ry='14' fill='#000000' opacity='0.3'/>"
            b += shaded("M-7,0 L7,0 L6,-96 L-6,-96 Z", "#e2b26a", rim=0.3)
            for k in range(6):
                b += R(-5, -10 - k * 15, 10, 2, "#c8904a") + C(-2 + (k % 2) * 4, -16 - k * 15, 1.5, "#fff1cc")
            for (lx, ly, rr, rot) in ((-34, -110, 26, -20), (34, -112, 26, 20), (0, -140, 28, 0), (-20, -150, 18, -30), (22, -152, 18, 30)):
                pts = []
                for k in range(10):
                    a = math.radians(rot) + k * math.tau / 10
                    rad = rr * (1.0 if k % 2 == 0 else 0.62)
                    pts.append((lx + math.cos(a) * rad, ly + math.sin(a) * rad * 0.8))
                b += P(pts, rng.choice(["#5fae4a", "#4f9a3e", "#6cc054"]))
                b += "<path d='M%g,%g L%g,%g' stroke='#8ad070' stroke-width='2'/>" % (lx - rr * 0.5, ly, lx + rr * 0.5, ly - 3)
            for (gx, gy, n) in ((-22, -96, 5), (20, -100, 5), (0, -118, 6)):
                for row in range(n):
                    for k in range(n - row):
                        px = gx + (k - (n - row - 1) / 2.0) * 10
                        py = gy + row * 9
                        b += C(px, py, 6, "#5a2e8a") + C(px, py, 5, rng.choice(["#7a4ab0", "#8a5ac0", "#6a3aa0"])) + C(px - 2, py - 2, 1.6, "#d8c0ff")
        elif name == "noir":
            # Árbol pelado, de ramas retorcidas / Bare tree with twisted branches
            for (x0, y0, x1, y1, w0) in ((0, -72, -34, -140, 9), (0, -72, 30, -150, 9), (-34, -140, -56, -176, 5), (-34, -140, -10, -184, 5),
                                       (30, -150, 54, -182, 5), (30, -150, 8, -196, 4), (-20, -110, -60, -120, 4), (14, -116, 58, -124, 4)):
                b += "<path d='M%g,%g L%g,%g' stroke='%s' stroke-width='%g' stroke-linecap='round'/>" % (x0, y0, x1, y1, trunk, w0 + 3)
                b += "<path d='M%g,%g L%g,%g' stroke='%s' stroke-width='%g' stroke-linecap='round'/>" % (x0, y0, x1, y1, "#4a4650", w0 - 1)
        elif name == "steampunk":
            # Árbol de engranajes / Clockwork tree
            for (x, y, r) in ((-24, -108, 34), (24, -104, 32), (0, -138, 36)):
                b += shaded(ellipse_d(x, y, r, r * 0.92), leaf, rim=0.3)
            b += "<circle cx='0' cy='-118' r='22' fill='none' stroke='#c9961e' stroke-width='7'/>"
            for k in range(8):
                a = k * math.pi / 4
                b += R(math.cos(a) * 26 - 4, -118 + math.sin(a) * 26 - 4, 8, 8, "#c9961e")
            b += C(0, -118, 6, "#f0c860")
        else:
            # Copa redonda de varias bolas con brillo y sombra / Round canopy of several clumps with light and shade
            clumps = ((-30, -96, 34), (30, -94, 34), (0, -82, 38), (-18, -128, 32), (20, -126, 32), (0, -150, 26))
            for (x, y, r) in clumps:
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='%s'/>" % (x, y + 4, r + 3, r * 0.92 + 3, dark(leaf, 0.35))
            for (x, y, r) in clumps:
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='%s'/>" % (x, y, r, r * 0.9, leaf)
            for (x, y, r) in clumps:
                b += "<ellipse cx='%g' cy='%g' rx='%g' ry='%g' fill='%s'/>" % (x - r * 0.25, y - r * 0.3, r * 0.5, r * 0.4, light(leaf, 0.16))
            for i in range(26):
                x, y = rng.uniform(-50, 50), rng.uniform(-160, -70)
                b += R(x, y, 5, 4, light(leaf, 0.3) if i % 2 else dark(leaf, 0.2))
            if name == "aero":
                b += C(-24, -140, 9, "#ffffff") + C(-16, -150, 4, "#ffffff")
            if name == "solarpunk":
                for i in range(6):
                    b += C(rng.uniform(-44, 44), rng.uniform(-150, -80), 5, "#ff7a6a" if i % 2 else "#ffd060")
            if name == "brutalist":
                # Seto cúbico podado / Clipped cube topiary
                b = "<ellipse cx='4' cy='0' rx='54' ry='15' fill='#000000' opacity='0.3'/>" + shaded(rect_d(-8, -50, 16, 50), trunk, rim=0.2)
                b += shaded(rect_d(-48, -150, 96, 100), leaf, rim=0.3) + R(-48, -150, 96, 12, light(leaf, 0.2)) + R(-48, -62, 96, 12, dark(leaf, 0.2))
        room_add("city_%s_tree" % name, -70, -196, 140, 214, b, colors=14)
        # Seto con hojitas y flores / Hedge with leaves and flowers
        hc = dark(leaf, 0.15) if name != "cheese" else "#78b84c"
        b = "<ellipse cx='4' cy='2' rx='64' ry='10' fill='#000000' opacity='0.25'/>"
        b += shaded("M-62,0 L62,0 L62,-44 Q52,-60 30,-56 Q14,-66 0,-58 Q-16,-66 -32,-56 Q-52,-60 -62,-44 Z", hc, rim=0.3)
        for i in range(18):
            x, y = rng.uniform(-56, 52), rng.uniform(-54, -10)
            b += R(x, y, 6, 4, light(hc, 0.22) if i % 2 else dark(hc, 0.22))
        if name in ("solarpunk", "aero"):
            for i in range(4):
                b += C(rng.uniform(-50, 50), rng.uniform(-50, -24), 4, "#ffb0c8" if i % 2 else "#fff0a0")
        if name == "cheese":
            for i in range(5):
                tx, ty = rng.uniform(-50, 50), rng.uniform(-50, -22)
                b += C(tx, ty, 5, "#e8402e") + C(tx - 1.5, ty - 1.5, 1.6, "#ffb0a0")
        room_add("city_%s_hedge" % name, -68, -70, 136, 80, b, colors=8)
        # Farola: base, poste con anillos y farol de cada estética / Lamp: base, post with rings and each look's lantern
        pole = dark(st["walk"], 0.45)
        b = "<ellipse cx='4' cy='0' rx='22' ry='6' fill='#000000' opacity='0.3'/>"
        b += shaded("M-12,0 L12,0 L8,-16 L-8,-16 Z", pole, rim=0.3) + shaded(rect_d(-4, -196, 8, 182), pole, rim=0.3)
        b += R(-6, -120, 12, 6, light(pole, 0.2)) + R(-6, -60, 12, 6, light(pole, 0.2))
        lamp = st["lamp"]
        b += "<circle cx='0' cy='-208' r='30' fill='%s' opacity='0.25'/>" % lamp
        if name in ("steampunk", "dieselpunk", "brutalist"):
            b += shaded("M-14,-196 L14,-196 L10,-224 L-10,-224 Z", lamp, rim=0.5) + shaded("M-18,-224 L18,-224 L0,-238 Z", pole, rim=0.3)
            b += R(-1.5, -224, 3, 28, pole)
        elif name == "synthwave":
            b += shaded(rect_d(-20, -206, 40, 8), lamp, rim=0.5) + R(-24, -198, 48, 3, "#ff3aa0")
        elif name == "noir":
            # Globo de cristal con anillo de cromo, estilo cohete / Glass globe with a chrome ring, rocket style
            b += shaded("M-10,-196 L10,-196 L0,-232 Z", "#c8c4cc", rim=0.5)
            b += shaded(ellipse_d(0, -212, 15, 15), lamp, rim=0.5) + R(-20, -214, 40, 4, "#c8c4cc") + C(-5, -217, 4, "#ffffff")
        elif name == "cheese":
            # Palito de pan con una aceituna rellena de luz / Breadstick with a light-stuffed olive
            b = "<ellipse cx='4' cy='0' rx='22' ry='6' fill='#000000' opacity='0.3'/>"
            b += shaded("M-6,0 L6,0 L4,-196 L-4,-196 Z", "#e2b26a", rim=0.35)
            for k in range(9):
                b += R(-4, -14 - k * 20, 8, 2, "#c8904a") + C(-1 + (k % 2) * 2, -22 - k * 20, 1.4, "#fff1cc")
            b += "<circle cx='0' cy='-212' r='34' fill='%s' opacity='0.25'/>" % lamp
            b += shaded(ellipse_d(0, -212, 15, 19), "#6a8a2a", rim=0.5) + shaded(ellipse_d(0, -208, 8, 9), lamp, outline=False, rim=0.5)
            b += C(-3, -211, 3, "#ffffff")
        else:
            b += shaded(ellipse_d(0, -210, 16, 14), lamp, rim=0.5) + C(-5, -215, 4, "#ffffff")
        room_add("city_%s_lamp" % name, -34, -244, 68, 252, b, colors=10)
        # Banco de listones / Slatted bench
        tc = st["trim"]
        b = "<ellipse cx='4' cy='0' rx='56' ry='8' fill='#000000' opacity='0.25'/>"
        for x in (-46, 38):
            b += shaded(rect_d(x, -30, 8, 30), "#2b2945", rim=0.2)
        for k in range(3):
            b += shaded(rect_d(-52, -60 + k * 9, 104, 7), tc, rim=0.25)
        for k in range(3):
            b += shaded(rect_d(-52, -30 + k * 8, 104, 7), light(tc, 0.08), rim=0.25)
        room_add("city_%s_bench" % name, -60, -66, 120, 74, b, colors=8)
        # Papelera / Litter bin
        b = "<ellipse cx='3' cy='0' rx='20' ry='6' fill='#000000' opacity='0.3'/>" + shaded("M-14,0 L14,0 L16,-44 L-16,-44 Z", dark(tc, 0.2), rim=0.3)
        b += R(-16, -48, 32, 6, dark(tc, 0.45)) + R(-10, -34, 3, 26, light(tc, 0.1)) + R(-2, -34, 3, 26, light(tc, 0.1)) + R(6, -34, 3, 26, light(tc, 0.1))
        room_add("city_%s_bin" % name, -24, -54, 48, 62, b, colors=6)
        # Máquina expendedora / Vending machine
        vc = {"cheese": "#d8382e", "solarpunk": "#4fa85a", "brutalist": "#c83a3a"}.get(name, st["curb"])
        b = "<ellipse cx='6' cy='0' rx='36' ry='8' fill='#000000' opacity='0.3'/>" + shaded(rect_d(-30, -104, 60, 104), vc, rim=0.35)
        b += R(-24, -96, 34, 62, "#1a2a3a")
        for r in range(4):
            for c in range(3):
                b += R(-21 + c * 11, -92 + r * 15, 8, 10, ["#ff6a6a", "#ffe36a", "#5ff2ff", "#7aff8a"][(r + c) % 4])
        b += R(14, -92, 10, 20, "#2a2c34") + R(16, -66, 6, 4, "#ffe36a") + R(-24, -24, 34, 12, "#1a1024")
        b += R(-24, -96, 6, 62, "#ffffff") .replace("fill='#ffffff'", "fill='#ffffff' opacity='0.25'")
        room_add("city_%s_vending" % name, -38, -112, 80, 120, b, colors=12)
        # Jardinera con flores / Flower planter
        b = "<ellipse cx='4' cy='0' rx='40' ry='8' fill='#000000' opacity='0.3'/>" + shaded(rect_d(-34, -30, 68, 30), light(st["walk"], 0.15) if name != "synthwave" else "#3a2466", rim=0.3)
        b += R(-34, -30, 68, 5, light(st["walk"], 0.35))
        for i in range(7):
            x = -26 + i * 8.6
            b += C(x, -38 - (i % 2) * 6, 9, dark(leaf, 0.1) if name not in ("cheese", "synthwave") else "#5fae4a")
        for i in range(5):
            b += C(-22 + i * 11, -44 - (i % 2) * 5, 4.5, ["#ff8fb0", "#ffd060", "#ffffff", "#c8a0ff", "#ff6a6a"][i])
        room_add("city_%s_planter" % name, -44, -60, 88, 68, b, colors=12)

        rng = random.Random(name + "tower")
        # El rascacielos que se cae (de pie; en el juego se tumba) / The skyscraper that falls (standing; tipped over in game)
        rng = random.Random(name + "tower")
        b = tower(name, st, rng)
        room_add("city_%s_tower" % name, -100, -620, 200, 624, b, colors=16)
        # Coches aparcados (de lado, dos colores por ciudad) / Parked cars (side view, two colours per city)
        for k in range(2):
            room_add("city_%s_car%d" % (name, k), -96, -86, 192, 94, car(name, st, k), colors=12)
        # Escombros: trozos de su fachada amontonados / Rubble: chunks of its facade piled up
        b = "<ellipse cx='0' cy='0' rx='160' ry='30' fill='#000000' opacity='0.3'/>"
        for i in range(16):
            cx, cy = rng.uniform(-130, 130), rng.uniform(-70, -8)
            cy -= (1 - abs(cx) / 140) * 40
            w, h = rng.uniform(30, 70), rng.uniform(20, 44)
            ang = rng.uniform(-30, 30)
            chunk = shaded(rect_d(-w / 2, -h / 2, w, h), rng.choice(st["bld"]), rim=0.3)
            b += "<g transform='translate(%g,%g) rotate(%g)'>%s</g>" % (cx, cy, ang, chunk)
            if rng.random() < 0.4:
                b += R(cx - 6, cy - 6, 10, 8, rng.choice(st["win"]))
        b += "<path d='M-60,-100 L-40,-150 M40,-90 L70,-140' stroke='%s' stroke-width='5'/>" % dark(st["walk"], 0.4)
        room_add("city_%s_rubble" % name, -170, -160, 340, 196, b, colors=14)

    # --- Policía: casco, chaleco, fusil de asalto (escala de enemigo) / Police: helmet, vest, assault rifle (enemy scale) ---
    def police(name, st):
        """Policía de la Unidad Especial por piezas (pierna, cuerpo y fusil con las manos) para que
        ande de verdad y apunte el arma. Cada ciudad le cambia el uniforme y el casco o gorro.
        Special Unit officer in pieces (leg, body and rifle with hands) so it really walks and aims
        the gun. Each city changes the uniform and the helmet or hat."""
        u1, u2, u3 = st["uni"]
        skin = {"synthwave": "#e8b898", "noir": "#d8c8b8"}.get(name, "#f0c8a8")
        boot = {"steampunk": "#3a2418", "cheese": "#8a4a22", "solarpunk": "#5a3a22", "aero": "#e8f2ff"}.get(name, "#1e1f2e")
        glove = {"aero": "#d8e8f8", "steampunk": "#5a3a24", "solarpunk": "#8a6a42"}.get(name, "#2b2945")
        # Pierna con bota (la cadera arriba, en 0) / Leg with boot (hip at the top, at 0)
        b = shaded(rect_d(-6, 0, 12, 40), dark(u1, 0.12), rim=0.2) + R(-6, 16, 12, 3, dark(u1, 0.3))
        if name in ("synthwave", "aero", "brutalist"):
            b += shaded(rect_d(-7, 14, 14, 10), u3 if name != "brutalist" else "#4a4e58", rim=0.3)   # rodillera / knee pad
        b += shaded("M-7,38 L8,38 L12,48 L12,54 L-8,54 L-8,46 Z", boot, rim=0.3) + R(-8, 50, 20, 4, dark(boot, 0.35))
        add("police_%s_leg" % name, -10, -2, 24, 58, b, flat=True)
        # Cuerpo: torso con chaleco, cinturón con bolsillos, placa, radio y cabeza con su casco
        # Body: torso with a vest, belt with pouches, badge, radio and head with its helmet
        coat = {"noir": "#8a7a5a", "dieselpunk": "#5a4a32"}.get(name, u1)
        b = ""
        if name in ("noir", "dieselpunk", "steampunk"):
            # Gabardina o levita hasta las rodillas / Trench coat or frock coat down to the knees
            b += shaded("M-22,-104 L22,-104 L26,-30 L4,-34 L-4,-34 L-26,-30 Z", coat, rim=0.3)
            b += "<path d='M0,-100 L0,-34' stroke='%s' stroke-width='2'/>" % dark(coat, 0.35)
        b += shaded("M-22,-106 Q-24,-110 -14,-112 L14,-112 Q24,-110 22,-106 L24,-52 L-24,-52 Z", coat, rim=0.35)
        # Chaleco / Vest
        vest = {"cheese": "#d8382e", "solarpunk": "#4f7a3a", "aero": "#ffffff"}.get(name, u2 if name in ("synthwave", "brutalist") else dark(u1, 0.25))
        if name not in ("noir", "steampunk"):
            b += shaded("M-17,-102 L17,-102 L18,-60 L-18,-60 Z", vest, rim=0.25)
            for x in (-12, 4):
                b += shaded(rect_d(x, -80, 8, 10), dark(vest, 0.15), rim=0.2) + R(x, -80, 8, 2, dark(vest, 0.35))
        else:
            for k in range(4):
                b += C(-5, -100 + k * 12, 2.2, u2) + C(5, -100 + k * 12, 2.2, u2)
        # Cinturón con hebilla y cartucheras / Belt with buckle and pouches
        b += R(-24, -60, 48, 8, "#2b2945") + R(-4, -60, 8, 8, "#c9a24a")
        for x in (-20, 12):
            b += shaded(rect_d(x, -58, 8, 10), "#3a3850", rim=0.2)
        # Placa con estrella / Star badge
        cx, cy = -10, -96
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5
            r = 5.5 if k % 2 == 0 else 2.4
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        b += P(pts, "#f2c94c")
        # Radio al hombro con antena / Shoulder radio with antenna
        b += shaded(rect_d(10, -112, 8, 12), "#2b2945", rim=0.2) + R(16, -124, 2, 12, "#2b2945") + C(17, -125, 1.5, "#ff5a4a")
        # Brazo de atrás (asoma) y hombreras / Back arm (peeking) and shoulder pads
        b += shaded("M-24,-108 L-16,-108 L-16,-76 L-24,-78 Z", dark(coat, 0.2), rim=0.2)
        if name in ("synthwave", "aero"):
            b += shaded("M-26,-112 L-12,-112 L-12,-102 L-26,-100 Z", u3, rim=0.4)
            b += R(-22, -84, 44, 3, u3)
        # Cuello y cabeza / Neck and head
        b += R(-5, -114, 10, 6, dark(skin, 0.15))
        b += shaded(ellipse_d(0, -124, 13, 14), skin, rim=0.3)
        masked = name in ("brutalist", "aero", "synthwave")
        if not masked:
            b += R(3, -128, 3, 4, "#1a1024") + R(-4, -128, 3, 4, "#1a1024")
            b += R(-1, -118, 8, 2, dark(skin, 0.35))
        if name == "steampunk":
            b += "<path d='M-4,-117 Q2,-114 10,-118 Q4,-112 -4,-114 Z' fill='#5a3a24'/>"   # bigote / moustache
        # Cascos y gorros / Helmets and hats
        if name == "synthwave":
            b += shaded("M-15,-122 Q-17,-146 0,-146 Q17,-146 15,-122 L15,-112 L-15,-112 Z", u1, rim=0.4)
            b += shaded("M-12,-130 L14,-130 L14,-118 L-12,-118 Z", u3, outline=False, rim=0.6) + R(-12, -127, 26, 2, "#ffffff")
            b += R(-15, -140, 30, 2, u2)
        elif name == "aero":
            b += shaded(ellipse_d(0, -126, 18, 18), "#f4fbff", rim=0.6)
            b += shaded("M-10,-132 Q4,-140 16,-130 L16,-118 Q2,-112 -10,-118 Z", "#4ac0f0", outline=False, rim=0.7)
            b += "<path d='M-4,-134 Q4,-138 10,-134' fill='none' stroke='#ffffff' stroke-width='2'/>"
        elif name == "brutalist":
            b += shaded("M-15,-122 Q-17,-146 0,-146 Q17,-146 15,-122 L15,-116 L-15,-116 Z", "#4a4e58", rim=0.4)
            b += shaded(ellipse_d(2, -120, 11, 9), "#2a2c34", rim=0.3) + C(-3, -124, 3, "#c8d8e8") + C(7, -124, 3, "#c8d8e8")
            b += shaded(ellipse_d(4, -112, 5, 5), "#3a3c44", rim=0.3) + R(1, -114, 6, 2, "#c83a3a")
        elif name == "steampunk":
            b += shaded("M-13,-130 Q0,-158 13,-130 L17,-128 L-17,-128 Z", u1, rim=0.4)
            b += C(0, -140, 3.5, u2) + R(-14, -132, 28, 3, u2)
            b += C(-6, -134, 4, "#c9961e") + C(6, -134, 4, "#c9961e") + C(-6, -134, 2, "#8fd0e0") + C(6, -134, 2, "#8fd0e0")
        elif name == "dieselpunk":
            b += shaded("M-16,-130 L16,-130 L14,-142 L-14,-142 Z", u1, rim=0.4) + shaded("M-6,-130 L22,-130 L20,-126 L-6,-126 Z", "#1a1210", rim=0.2)
            b += R(-16, -132, 32, 3, u3) + C(0, -137, 3, u3)
            b += R(-24, -100, 10, 8, u2)    # brazalete / armband
        elif name == "noir":
            b += shaded("M-22,-130 L24,-130 L18,-126 L-18,-126 Z", "#3a3a40", rim=0.3)
            b += shaded("M-13,-130 Q-13,-146 0,-146 Q13,-146 13,-130 Z", "#3a3a40", rim=0.3) + R(-13, -134, 26, 4, u2)
        elif name == "solarpunk":
            b += shaded("M-24,-128 Q0,-134 24,-128 L20,-124 L-20,-124 Z", "#c8a868", rim=0.3)
            b += shaded("M-12,-128 Q-12,-144 0,-144 Q12,-144 12,-128 Z", "#d8b878", rim=0.3) + R(-12, -132, 24, 3, u1)
            b += "<path d='M6,-138 Q12,-146 16,-138 Q10,-134 6,-138 Z' fill='#7fcf7a'/>"
        elif name == "cheese":
            # Casco de cera roja tipo quesito, con su tira para abrir / Red-wax helmet like a mini cheese, with its pull tab
            b += shaded("M-15,-120 Q-17,-146 0,-146 Q17,-146 15,-120 L15,-116 L-15,-116 Z", "#d8382e", rim=0.4)
            b += R(-15, -128, 30, 3, "#f06a50") + shaded("M12,-132 L22,-136 L22,-130 L12,-128 Z", "#f2c94c", rim=0.3)
        add("police_%s_body" % name, -32, -162, 64, 136, b, flat=True)
        # Fusil de asalto con las dos manos (pivote en el hombro, apuntando a +x)
        # Assault rifle with both hands (pivot at the shoulder, pointing towards +x)
        metal = {"steampunk": "#8a5a2a", "cheese": "#6a3a1a", "solarpunk": "#6a5a3a", "aero": "#d8e8f8"}.get(name, "#2b2945")
        trim = {"steampunk": "#c9961e", "synthwave": u3, "aero": "#4ac0f0", "cheese": "#f2c94c", "solarpunk": "#7fcf7a"}.get(name, "#5a5870")
        b = shaded("M-14,-4 L4,-6 L4,4 L-10,8 Z", metal, rim=0.2)                 # culata / stock
        b += shaded("M2,-6 L40,-6 L40,3 L2,3 Z", metal, rim=0.3)                  # cuerpo / receiver
        b += shaded("M14,3 L22,3 L20,14 L13,13 Z", dark(metal, 0.2), rim=0.2)     # cargador / magazine
        b += R(40, -4, 18, 4, dark(metal, 0.15)) + R(56, -5, 4, 6, metal)          # cañón / barrel
        b += R(14, -10, 12, 4, dark(metal, 0.2)) + R(4, -7, 34, 2, trim)          # mira y franja / sight and stripe
        b += shaded(ellipse_d(6, 4, 5, 5), glove, rim=0.2) + shaded(ellipse_d(32, 4, 5, 5), glove, rim=0.2)
        b += shaded("M-6,-4 L8,0 L4,8 L-8,4 Z", dark(coat, 0.1), rim=0.2)         # manga / sleeve
        add("police_%s_gun" % name, -18, -14, 82, 32, b, flat=True)

    # --- Antidisturbios: armadura gruesa, casco con visera y un escudo enorme / Riot police: thick armour, visored helmet and a huge shield ---
    def riot(name, st):
        u1, u2, u3 = st["uni"]
        b = ""
        for x in (-18, 4):
            b += shaded(rect_d(x, -60, 14, 56), dark(u1, 0.2), rim=0.2) + shaded(rect_d(x - 2, -10, 18, 10), "#1e1f2e", rim=0.1)
        b += shaded("M-28,-124 L28,-124 L30,-56 L-30,-56 Z", dark(u1, 0.1), rim=0.3)
        b += shaded(rect_d(-30, -126, 18, 18), u2, rim=0.3) + shaded(rect_d(12, -126, 18, 18), u2, rim=0.3)
        b += shaded(ellipse_d(0, -142, 20, 20), u1, rim=0.4)
        b += shaded("M-16,-148 L16,-148 L16,-132 L-16,-132 Z", "#8fd8ff" if name != "dieselpunk" else "#c8a060", outline=False, rim=0.6)
        # El escudo, por delante / The shield, in front
        b += shaded("M10,-130 L54,-134 L56,-6 L12,-2 Z", "#c8e0f0" if name not in ("steampunk", "dieselpunk", "cheese") else u3, rim=0.6)
        b += R(16, -110, 34, 8, u2) + "<path d='M18,-60 L50,-62' stroke='%s' stroke-width='4'/>" % u2
        add("riot_%s" % name, -34, -166, 96, 168, b, flat=True)

    # --- Furgo de la Unidad Especial: blindada, flotando, con luces y puerta lateral ---
    # --- Special Unit van: armoured, hovering, with lights and a side door ---
    def van(name, st):
        v1, v2 = st["van"]
        b = shaded("M-110,-20 L110,-20 L116,-70 L90,-96 L-80,-96 L-112,-66 Z", v1, rim=0.4)
        b += shaded("M60,-90 L88,-90 L106,-70 L60,-70 Z", "#bfe8ff", outline=False, rim=0.5)
        b += R(-110, -56, 226, 10, v2)
        b += shaded(rect_d(-60, -86, 70, 56), dark(v1, 0.15), rim=0.2)          # puerta / door
        b += R(-54, -80, 58, 18, "#2a2c34")
        # Cruz/emblema de la unidad y luces del techo / Unit emblem and roof lights
        b += "<path d='%s' fill='#f6d24a'/>" % ms.star_d(33, -42, 13, 0.45)
        b += R(-40, -104, 22, 8, "#ff3a4a") + R(20, -104, 22, 8, "#3a8aff")
        # Turbinas debajo (vuela) / Turbines underneath (it flies)
        for x in (-70, 70):
            b += shaded(ellipse_d(x, -16, 30, 12), "#3a3e48", rim=0.3) + shaded(ellipse_d(x, -12, 18, 5), "#8fe0ff", outline=False, rim=0)
        add("van_%s" % name, -124, -114, 250, 120, b, flat=True)

    for name in ORDER:
        st = STYLES[name]
        tiles(name, st)
        props(name, st)
        police(name, st)
        riot(name, st)
        van(name, st)
