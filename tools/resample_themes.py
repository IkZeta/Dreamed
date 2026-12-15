"""Pasa los temas sintetizados a instrumentos sampleados SIN reescribirlos: ejecuta el generador
original de cada tema, apunta cada nota que toca (instrumento, notas, momento, fuerza, posición
estéreo) y la vuelve a tocar con el banco GeneralUser GS. Así las notas son exactamente las
mismas. Lo que no son notas (silbato, caja registradora, agujas de punto, el bajo saturado de
Stolk, el 808, el theremín...) y las notas desafinadas a propósito se quedan sintetizadas y se
mezclan con lo demás. Cada instrumento se iguala al volumen que tenía en la versión original, así
que el equilibrio de la mezcla se conserva.
Moves the synthesised themes to sampled instruments WITHOUT rewriting them: it runs each theme's
original generator, notes down every note it plays (instrument, keys, time, strength, stereo
position) and plays it again with the GeneralUser GS bank, so the notes are exactly the same.
What isn't a note (whistle, cash register, knitting needles, Stolk's saturated bass, the 808, the
theremin...) and purposely detuned notes stay synthesised and are mixed with the rest. Each
instrument is matched to its level in the original version, so the mix balance is kept.
"""
import math
from contextlib import contextmanager

import numpy as np
import tinysoundfont

import audio_themes as T
import make_audio as A
import orchestra as O

SR = A.SR

# Instrumento por defecto para cada voz sintetizada. Los pulsos de 8 bits («pulse») se quedan
# sintetizados siempre: ya son retro. / Default instrument for each synthesised voice. The 8-bit
# pulses ("pulse") always stay synthesised: they're already retro.
DEFAULT = {
    "pluck": 46, "bar:kalimba": 108, "bar:marimba": 12, "bar:wood": 115, "pad": 49, "glock": 9,
    "vibes": 11, "ep": 4, "reed": 21, "brass": 61, "whistle": 78, "timpani": 47, "twang": 27,
}
DRUM_KEYS = {"kick": 36, "snare": 38, "hat": 42, "hat_open": 46, "clap": 39, "shaker": 82, "rim": 37}
BASS, NYLON, TUBA, MUSIC_BOX, PIANO, XYLO, RECORDER = 32, 24, 58, 10, 0, 13, 74

# Cada tema: qué instrumento toca cada voz («split»: por debajo de esa nota, otro instrumento,
# p. ej. el bajo), qué batería y qué se queda sintetizado («keep»)
# Each theme: which instrument plays each voice ("split": below that note, another instrument,
# e.g. the bass), which drum kit and what stays synthesised ("keep")
THEME_CFG = {
    "music_menu": dict(map={}, wet=0.3),
    "music_credits": dict(map={}, wet=0.35),
    "music_astral": dict(map={"pad": 89}, wet=0.4),
    "music_living": dict(map={"bar:kalimba": MUSIC_BOX}, wet=0.3),  # vals de caja de música / music-box waltz
    "music_school": dict(map={"pluck": BASS, "bar:marimba": XYLO, "whistle": RECORDER}, wet=0.22),
    "music_city": dict(map={}, split={"pluck": (52, BASS)}, wet=0.2),
    "music_noir": dict(brushes=38, map={"pluck": BASS, "bar:kalimba": PIANO}, kit=40, wet=0.3),
    "music_svinho": dict(map={"pluck": NYLON}, wet=0.22),
    "music_stolk": dict(map={}, wet=0.18),
    "music_silly": dict(map={}, keep={"drum"}, wet=0.18),  # su chiptune es suyo / her chiptune is hers
    "music_doc": dict(map={"pluck": BASS, "glock": MUSIC_BOX}, wet=0.25),
    "music_ad": dict(map={"pluck": NYLON}, split={"pluck": (48, BASS)}, wet=0.2),
    "music_pinche": dict(map={"pluck": NYLON}, wet=0.2),
    "music_charo": dict(map={"pluck": NYLON, "glock": MUSIC_BOX}, split={"pluck": (48, BASS)},
                        keep={"bar:wood"}, wet=0.25),  # las agujas de punto, como estaban / the knitting needles, as they were
    "music_magnus": dict(brushes=38, map={"pluck": BASS, "brass": 59}, keep={"glock"}, kit=40, wet=0.25),  # trompeta con sordina
    "music_superk": dict(map={"pad": 48}, kit=48, wet=0.28),
    "music_lilkey": dict(map={"pad": 89}, keep={"drum"}, wet=0.15),  # el 808 y su dembow, sintetizados / 808 dembow stays
    "music_lynx": dict(brushes=38, map={"pluck": BASS, "pad": 89}, kit=40, wet=0.35),
    "music_luna": dict(map={}, keep={"whistle"}, wet=0.35),  # el theremín, como estaba / the theremin stays
}

# La Metrópolis cambia de estética en cada sueño, y su música con ella: las mismas notas del tema
# de la ciudad, con el reparto de cada estética / The Metropolis changes look every dream, and so
# does its music: the city theme's same notes, with each look's instruments
# Voces del tema: pad, pluck (bajo que camina por debajo de 52; acordes a contratiempo por
# encima), marimba (arpegios), kalimba (melodía), brass (melodía en la 2.ª mitad), batería
# Theme voices: pad, pluck (walking bass below 52; offbeat chords above), marimba (arpeggios),
# kalimba (melody), brass (melody in the 2nd half), drums
CITY_CFG = {
    # Neón de los 80: sintes, bajo de sinte y caja de ritmos / 80s neon: synths, synth bass and drum machine
    "synthwave": dict(map={"pad": 90, "pluck": 62, "bar:marimba": 80, "bar:kalimba": 81, "brass": 62},
                      split={"pluck": (52, 38)}, kit=25, wet=0.3),
    # Órgano de vapor, tuba, clavecín, xilófono de relojería y calíope / Steam organ, tuba, harpsichord, clockwork xylophone and calliope
    "steampunk": dict(map={"pad": 16, "pluck": 6, "bar:marimba": 13, "bar:kalimba": 82, "brass": 61},
                      split={"pluck": (52, 58)}, kit=48, wet=0.24),
    # Fiesta alpina: acordeón, tuba, dulcémele, caja de música, armónica y trompas de alphorn
    # Alpine party: accordion, tuba, dulcimer, music box, harmonica and alphorn-like horns
    "cheese": dict(map={"pad": 21, "pluck": 15, "bar:marimba": 10, "bar:kalimba": 22, "brass": 60},
                   split={"pluck": (52, 58)}, kit=0, wet=0.22),
    # Aero: limpio y burbujeante, piano FM, vibráfono, bajo sin trastes y flauta de pan
    # Aero: clean and bubbly, FM piano, vibraphone, fretless bass and pan flute
    "aero": dict(map={"pad": 88, "pluck": 5, "bar:marimba": 11, "bar:kalimba": 75, "brass": 60},
                 split={"pluck": (52, 35)}, kit=0, wet=0.32),
    # Solarpunk: acústico y verde, guitarra de nailon, marimba, flauta y cuerdas
    # Solarpunk: acoustic and green, nylon guitar, marimba, flute and strings
    "solarpunk": dict(map={"pad": 49, "pluck": 24, "bar:marimba": 12, "bar:kalimba": 73, "brass": 60},
                      split={"pluck": (52, 32)}, kit=0, wet=0.26),
    # Dieselpunk: big band de los 40, piano, vibráfono, trompeta con sordina, saxo y batería de jazz
    # Dieselpunk: 40s big band, piano, vibraphone, muted trumpet, sax and jazz kit
    "dieselpunk": dict(map={"pad": 61, "pluck": 0, "bar:marimba": 11, "bar:kalimba": 59, "brass": 65},
                       split={"pluck": (52, 32)}, kit=32, wet=0.26),
    # Brutalista: frío y desnudo, órgano, contrabajo, piano, pizzicato y trombón
    # Brutalist: cold and bare, organ, double bass, piano, pizzicato and trombone
    "brutalist": dict(map={"pad": 19, "pluck": 0, "bar:marimba": 45, "bar:kalimba": 0, "brass": 57},
                      split={"pluck": (52, 43)}, kit=48, wet=0.34),
}
THEME_CFG.update({f"music_city_{k}": v for k, v in CITY_CFG.items()})

THEME_FN = {
    "music_menu": T.menu_theme, "music_astral": T.astral_theme, "music_school": T.school_theme,
    "music_ufo": T.ufo_theme, "music_city": T.city_theme, "music_credits": T.credits_theme,
    "music_living": A.living_theme, "music_chef": A.chef_theme, "music_noir": A.noir_theme,
    "music_evil_ad": A.evil_ad_theme,
    **{name: fn for name, (fn, _peak) in T.THEMES.items()},
    **{f"music_city_{k}": T.city_theme for k in CITY_CFG},
}


class Note(np.ndarray):
    """El audio sintetizado de una nota, con lo necesario para volver a tocarla
    The synthesised audio of a note, carrying what's needed to play it again"""

    def __array_finalize__(self, obj):
        self.ev = getattr(obj, "ev", None)


def _key(freq: float) -> tuple:
    k = 69 + 12 * math.log2(max(freq, 1.0) / 440.0)
    return int(round(k)), abs(k - round(k))


def _tag(x: np.ndarray, kind: str, freqs, dur: float, keep=()) -> np.ndarray:
    if kind in keep:
        return x
    keys = []
    for f in freqs:
        k, off = _key(f)
        if off > 0.15:  # desafinada a propósito: se queda sintetizada / purposely detuned: stays synthesised
            return x
        keys.append(k)
    n = x.view(Note)
    n.ev = {"kind": kind, "keys": keys, "dur": float(dur), "rms": float(np.sqrt(np.mean(x ** 2)) or 1e-9)}
    return n


def _wrap_pitched(fn, kind, keep=()):
    def w(*a, **k):
        x = fn(*a, **k)
        names = fn.__code__.co_varnames[: fn.__code__.co_argcount]
        args = dict(zip(names, a)) | k
        f = args.get("freq", args.get("freqs"))
        freqs = f if isinstance(f, (list, tuple, np.ndarray)) else [f]
        kd = kind
        if kind == "bar":
            kd = "bar:" + args.get("kind", "kalimba")
        dur = args.get("dur", len(x) / SR)
        return _tag(x, kd, freqs, dur, keep)
    return w


def _wrap_drum(fn, name):
    def w(*a, **k):
        x = fn(*a, **k)
        key = name
        if name == "hat" and (k.get("open_") or (len(a) > 1 and a[1])):
            key = "hat_open"
        n = x.view(Note)
        n.ev = {"kind": "drum", "keys": [DRUM_KEYS[key]], "dur": 0.2, "rms": float(np.sqrt(np.mean(x ** 2)) or 1e-9)}
        return n
    return w


@contextmanager
def capturing(cfg: dict):
    """Cambia los instrumentos y place() por versiones que apuntan las notas
    Swaps the instruments and place() for versions that note the notes down"""
    keep = set(cfg.get("keep", set())) | {"pulse"}
    events = []
    saved = []

    def patch(mod, name, new):
        if hasattr(mod, name):
            saved.append((mod, name, getattr(mod, name)))
            setattr(mod, name, new)

    pitched = {"pluck": "pluck", "bar": "bar", "saw_pad": "pad", "glock": "glock", "vibes": "vibes",
               "fm_ep": "ep", "reed": "reed", "brass": "brass", "whistle": "whistle", "timpani": "timpani",
               "twang": "twang", "pulse": "pulse"}
    for mod in (A, T):
        for fname, kind in pitched.items():
            if kind not in keep and hasattr(mod, fname):
                patch(mod, fname, _wrap_pitched(getattr(mod, fname), kind, keep))
        for d in ("kick", "snare", "hat", "clap", "shaker", "rim"):
            if "drum" not in keep and hasattr(mod, d):
                patch(mod, d, _wrap_drum(getattr(mod, d), d))
    # Escobillas: el ruido sintetizado («pfff» en cada tiempo) pasa a ser la escobilla de verdad
    # de la batería; el filtro que se le aplica después conserva la marca
    # Brushes: the synthesised noise (a "pfff" on every beat) becomes the drum kit's real brush; the
    # filter applied afterwards keeps the tag
    brush = cfg.get("brushes")
    if brush:
        def _breath(dur, *a, **k):
            x = np.zeros(max(1, int(SR * dur)))
            n = x.view(Note)
            n.ev = {"kind": "brush", "keys": [brush], "dur": 0.15, "rms": 1.0, "brush": True}
            return n

        def _lp_keep(fn):
            def w(x, *a, **k):
                y = fn(np.asarray(x), *a, **k)
                if isinstance(x, Note) and x.ev is not None:
                    y = np.asarray(y).view(Note)
                    y.ev = x.ev
                return y
            return w

        for mod in (A, T):
            if hasattr(mod, "breath"):
                patch(mod, "breath", _breath)
            for f in ("lp", "hp"):
                if hasattr(mod, f):
                    patch(mod, f, _lp_keep(getattr(mod, f)))
    orig_place = A.place

    def place(buf, sig, at, pan=0.0, human=True):
        ev = getattr(sig, "ev", None)
        if isinstance(sig, Note) and ev is not None and ev.get("brush"):
            events.append({**ev, "at": at, "pan": pan, "scale": 0.6, "rms": 1.0, "audio": np.zeros(10)})
            return
        if isinstance(sig, Note) and ev is not None:
            scale = float(np.sqrt(np.mean(np.asarray(sig) ** 2))) / ev["rms"]
            events.append({**ev, "at": at + (A.RNG.normal(0, 0.006) if human else 0.0), "pan": pan,
                           "scale": scale, "audio": np.asarray(sig)})
            return
        orig_place(buf, np.asarray(sig), at, pan, human)

    patch(A, "place", place)
    patch(T, "place", place)
    try:
        yield events
    finally:
        for mod, name, old in reversed(saved):
            setattr(mod, name, old)


def _render_kind(evs: list, program: int, drums: bool, total: int, sf2: str) -> np.ndarray:
    """Toca todas las notas de una voz; cada posición estéreo va en su propio canal
    Plays every note of one voice; each stereo position goes on its own channel"""
    synth = tinysoundfont.Synth(samplerate=SR, gain=-6.0)
    sfid = synth.sfload(sf2)
    pans = [-0.7, -0.35, 0.0, 0.35, 0.7]
    chans = []
    for ch, p in enumerate(pans):
        c = ch
        synth.program_select(c, sfid, 128 if drums else 0, program, is_drums=drums)
        synth.control_change(c, 10, int(np.clip(64 + p * 63, 0, 127)))
        synth.control_change(c, 91, 0)
        synth.control_change(c, 93, 0)
        chans.append(c)
    amp_max = max(e["scale"] * e["rms"] for e in evs) or 1.0
    seq = []
    for e in evs:
        ch = chans[int(np.argmin([abs(e["pan"] - p) for p in pans]))]
        a = e["scale"] * e["rms"] / amp_max
        vel = int(np.clip(34 + 93 * a ** 0.6, 1, 127))
        for k in e["keys"]:
            if 0 <= k <= 127:
                seq.append((e["at"], 1, ch, k, vel))
                seq.append((e["at"] + max(0.08, e["dur"]), 0, ch, k, 0))
    seq.sort(key=lambda s: (s[0], s[1]))
    out = np.zeros((total, 2), np.float32)
    pos = 0
    for t, kind, ch, k, v in seq:
        at = min(total, max(0, int(t * SR)))
        if at > pos:
            out[pos:at] = np.frombuffer(synth.generate(at - pos), np.float32).reshape(-1, 2)
            pos = at
        if kind:
            synth.noteon(ch, k, v)
        else:
            synth.noteoff(ch, k)
    if pos < total:
        out[pos:] = np.frombuffer(synth.generate(total - pos), np.float32).reshape(-1, 2)
    return out


def _rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x.astype(np.float64) ** 2))) or 1e-9


def theme(name: str, sf2: str) -> np.ndarray:
    cfg = THEME_CFG[name]
    store = {}
    orig_loop = A.loop_render

    def loop_render(build, length, reverb_mix, size=1.4):
        buf = np.zeros((int(length * 2 * SR) + SR * 6, 2))
        with capturing(cfg) as events:
            build(buf, 0.0)
            build(buf, length)
        store.update(buf=buf, events=events, length=length, mix=reverb_mix)
        return np.zeros((10, 2))

    A.loop_render = T.loop_render = loop_render
    try:
        THEME_FN[name]()
    finally:
        A.loop_render = T.loop_render = orig_loop
    buf, events, length = store["buf"], store["events"], store["length"]
    wet = cfg.get("wet", store["mix"] * 0.7)
    if length >= LONG_ENOUGH:
        x = _assemble(buf, events, cfg, sf2, wet)
        return O.seamless(x, int(length * SR))
    return _arrange(buf, events, length, cfg, sf2, wet)


# --- Forma: temas cortos que se hacen largos / Form: short themes made long ------------------
# Un bucle de 15-40 s repetido en una oleada cansa y el salto del final al principio se nota.
# Con las mismas notas se monta una forma más larga: entrada ligera (melodía muy suave y sin
# batería hasta el último cuarto, donde entra creciendo),
# tema completo, variación (la melodía en otro instrumento) y clímax (la melodía doblada una
# octava abajo), y al final del clímax la batería y la melodía bajan hasta casi nada: la vuelta
# es gradual en los dos sentidos.
# A 15-40 s loop repeated through a wave gets tiring and the jump from end to start shows. With
# the same notes a longer form is built: light intro (the melody very soft, drums only growing in at the end), full theme, variation
# (the melody on another instrument) and climax (the melody doubled an octave below); at the end
# of the climax the drums and melody ease off to almost nothing, the intro keeps the melody very
# soft and brings the drums in growing in its last quarter, so the return is gradual both ways.
LONG_ENOUGH = 45.0
# Instrumento para la variación, según el que llevaba la melodía / Instrument for the variation, by the one that had the melody
ALT = {46: 8, 12: 11, 108: 9, 9: 8, 8: 9, 10: 8, 11: 12, 24: 46, 21: 22, 0: 4, 4: 0, 13: 12, 74: 73,
       78: 73, 73: 72, 61: 56, 59: 65, 56: 60, 81: 80, 80: 81, 82: 21, 15: 46, 22: 21, 75: 73, 5: 11,
       6: 46, 45: 46, 19: 0, 16: 21, 88: 89, 89: 49, 90: 81, 62: 81, 65: 66, 66: 65, 27: 24, 32: 33}
DOUBLE = 48   # cuerdas que doblan la melodía en el clímax / strings doubling the melody in the climax


def _program(kind: str, cfg: dict) -> int:
    if kind.endswith(":low"):
        return cfg["split"][kind[:-4]][1]
    return cfg["map"].get(kind, DEFAULT.get(kind, 0))


def _arrange(buf: np.ndarray, events: list, length: float, cfg: dict, sf2: str, wet: float) -> np.ndarray:
    T = length
    sections = 4 if T < 25.0 else 3
    form = sections * T
    # Las notas de una vuelta (la primera pasada) y el resto sintetizado de la segunda, que ya
    # trae las colas de la anterior / The notes of one lap (the first pass) and the synthesised
    # rest from the second, which already carries the previous one's tails
    base = [e for e in events if e["at"] < T - 1e-3]
    rest = buf[int(T * SR): int(2 * T * SR)]
    # Papeles: la voz más aguda (que no sea batería ni pad) lleva la melodía
    # Roles: the highest voice (not drums or pad) carries the melody
    # (de las que suenan con fuerza: un adorno agudo y flojito no es la melodía)
    # (among those that sound strong: a faint high ornament isn't the melody)
    PERC = ("drum", "pad", "bar:wood")
    med, lvl = {}, {}
    for e in base:
        if e["kind"] in PERC:
            continue
        med.setdefault(e["kind"], []).extend(e["keys"])
        lvl[e["kind"]] = lvl.get(e["kind"], 0.0) + (e["scale"] * e["rms"]) ** 2 * len(e["audio"])
    high = [k for k in med if np.median(med[k]) >= 60]
    if high:
        loud = max(lvl[k] for k in high)
        high = [k for k in high if lvl[k] >= loud * 0.16]   # 0.4 de nivel, en energía / 0.4 in level, as energy
    top = max(high or med, key=lambda k: float(np.median(med[k]))) if med else None
    top_prog = _program(top, cfg) if top else 0
    alt_prog = ALT.get(top_prog, 8)
    out = []
    for cycle in range(2):
        for sec in range(sections):
            off = cycle * form + sec * T
            light = sec == 0
            variation = sections == 4 and sec == 2
            climax = sec == sections - 1
            for e in base:
                lead_or_drum = e["kind"] in ("drum", "bar:wood", top)
                e2 = dict(e, at=e["at"] + off)
                if light and lead_or_drum:
                    if e["kind"] == top:
                        # La melodía sigue, muy suave, para que la vuelta no sea un vacío
                        # The melody carries on, very soft, so the return isn't a gap
                        e2["scale"] = e["scale"] * 0.3
                    elif e["at"] > T * 0.75:
                        # La batería entra creciendo en el último cuarto / The drums come in growing in the last quarter
                        e2["scale"] = e["scale"] * 0.7 * (e["at"] - T * 0.75) / (T * 0.25)
                    else:
                        continue
                if climax and e["at"] > T * 0.7 and lead_or_drum:
                    # Aterrizaje: bajan hasta casi nada / Landing: they ease off to almost nothing
                    k = (e["at"] - T * 0.7) / (T * 0.3)
                    e2["scale"] = e["scale"] * (1.0 - 0.75 * k)
                if e["kind"] == top and variation:
                    e2.update(kind=top + ":alt", prog=alt_prog)
                out.append(e2)
                if climax and e["kind"] == top:
                    out.append(dict(e2, kind=top + ":dbl", prog=DOUBLE, gain=0.5,
                                    keys=[k - 12 for k in e["keys"]]))
    total = int(form * 2 * SR) + SR * 6
    big = np.zeros((total, 2))
    n = len(rest)
    for i in range(sections * 2):
        a = int(i * T * SR)
        big[a: a + n] += rest[: max(0, min(n, total - a))]
    x = _assemble(big, out, cfg, sf2, wet)
    return O.seamless(x, int(form * SR))


def _assemble(buf: np.ndarray, events: list, cfg: dict, sf2: str, wet: float) -> np.ndarray:
    """Toca las notas apuntadas, las iguala al volumen original, les suma lo que se quedó
    sintetizado y pasa todo por el toque retro y la mezcla.
    Plays the noted-down notes, matches them to the original level, adds what stayed
    synthesised and runs it all through the retro touch and the mix."""
    total = len(buf)
    mix = buf.astype(np.float32).copy()
    kinds = {}
    rendered = []
    for e in events:
        kd = e["kind"]
        sp = cfg.get("split", {}).get(kd)
        if sp and max(e["keys"]) < sp[0]:
            kd += ":low"
        kinds.setdefault(kd, []).append(e)
    for kind, evs in kinds.items():
        drums = kind in ("drum", "brush")
        if drums:
            program = cfg.get("kit", 0)
        elif kind.endswith(":low"):
            program = cfg["split"][kind[:-4]][1]
        elif "prog" in evs[0]:
            program = evs[0]["prog"]
        else:
            program = cfg["map"].get(kind, DEFAULT.get(kind, 0))
        low = not drums and float(np.median([k for e in evs for k in e["keys"]])) < 48
        if low:
            # Bajos demasiado graves: una octava arriba, a su registro natural (por debajo retumban y saturan)
            # Basses that are too low: up an octave, to their natural range (below it they boom and saturate)
            while float(np.median([k for e in evs for k in e["keys"]])) < 40:
                evs = [dict(e, keys=[k + 12 for k in e["keys"]]) for e in evs]
        y = _render_kind(evs, program, drums, total, sf2)
        # Mismo volumen que tenía la voz sintetizada / Same level the synthesised voice had
        ref = np.zeros((total, 2))
        for e in evs:
            _put(ref, e)
        if kind == "brush":
            rendered.append((y, "brush"))
            continue
        rendered.append((y * min(6.0, _rms(ref) / _rms(y)), low))
    # Ningún bajo por encima del 85 % de la voz más fuerte: si no, retumba y satura la mezcla
    # No bass above 85% of the loudest voice: otherwise it booms and saturates the mix
    top_level = max([_rms(y) for y, low in rendered if low is False] or [1e-9])
    for y, low in rendered:
        if low == "brush":
            # Escobillas suaves, de fondo / Soft brushes, in the background
            y = y * (top_level * 0.3 / _rms(y))
        elif low and _rms(y) > top_level * 0.85:
            y = y * (top_level * 0.85 / _rms(y))
        mix += y
    x = O.retro(mix)
    bus = O.pb.Pedalboard([
        O.pb.Reverb(room_size=0.5, damping=0.6, wet_level=wet, dry_level=0.85, width=0.9),
        O.pb.Compressor(threshold_db=-18, ratio=2.0, attack_ms=25, release_ms=250),
        O.pb.HighShelfFilter(cutoff_frequency_hz=7000, gain_db=-3.0),
        O.pb.LowShelfFilter(cutoff_frequency_hz=110, gain_db=-1.5),
        O.pb.HighpassFilter(40),
    ])
    return bus(x.T.copy(), SR).T


# Leitmotivs: cada uno con el reparto del tema de su personaje
# Leitmotifs: each with its character's theme instrumentation
MOTIF_THEME = {
    "giver_cat": "music_menu", "giver_svinho": "music_svinho", "giver_stolk": "music_stolk",
    "giver_silly": "music_silly", "giver_doc": "music_doc", "giver_ad": "music_ad",
    "giver_pinche": "music_pinche", "giver_charo": "music_charo", "giver_magnus": "music_magnus",
    "giver_superk": "music_superk", "giver_lilkey": "music_lilkey", "giver_lynx": "music_lynx",
    "giver_luna": "music_luna",
}


# Volumen percibido de cada leitmotiv (el que tenían los sintetizados) / Perceived loudness of each leitmotif (the synthesised ones' level)
MOTIF_LUFS = {"giver_ad": -15.4, "giver_cat": -16.5, "giver_charo": -15.1, "giver_doc": -15.4, "giver_lilkey": -19.2,
              "giver_luna": -16.5, "giver_lynx": -16.0, "giver_magnus": -17.6, "giver_pinche": -15.2,
              "giver_silly": -16.1, "giver_stolk": -17.8, "giver_superk": -18.4, "giver_svinho": -14.8}


# Sintonías (subir de nivel, superar un sueño o un acto, victoria, derrota...): sus mismas notas
# con instrumentos de verdad, a juego con la música; los barridos y ruidos siguen sintetizados
# Jingles (level up, dream or act cleared, win, lose...): their same notes on real instruments, to
# match the music; sweeps and noises stay synthesised
JINGLE_CFG = dict(map={"pad": 49, "bar:kalimba": 108, "bar:marimba": 12})
JINGLE_LUFS = {"level_up": -17.1, "dream_clear": -18.5, "win": -16.0, "lose": -17.1, "act_clear": -16.5,
               "streak": -18.6, "mastery": -20.0, "deal_won": -15.6, "deal_lost": -19.5, "page_pickup": -20.4,
               "sheep_count": -18.4, "astral": -15.5}


def jingle(name: str, sf2: str) -> np.ndarray:
    fn = getattr(T, "sfx_" + name, None) or getattr(A, "sfx_" + name)
    with capturing(JINGLE_CFG) as events:
        x = fn()
    y = _assemble(np.asarray(x, dtype=np.float64), events, JINGLE_CFG, sf2, 0.22)
    k = int(SR * 0.08)
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    return y


def match_loudness(path, target_lufs: float) -> None:
    """Deja un .wav al volumen percibido indicado (sin pasar de -1 dBFS de pico)
    Brings a .wav to the given perceived loudness (peaking no higher than -1 dBFS)"""
    from scipy.io import wavfile
    sr, x = wavfile.read(path)
    f = x.astype(np.float32) / 32768.0
    g = 10 ** ((target_lufs - A.loudness(path)) / 20)
    g = min(g, 0.89 / (float(np.max(np.abs(f))) or 1.0))
    wavfile.write(path, sr, (np.clip(f * g, -1, 1) * 32767).astype(np.int16))


def motif(name: str, sf2: str) -> np.ndarray:
    """Un leitmotiv (lo que suena al hablar con un personaje y al elegir su mejora), con los
    instrumentos de su tema. / A leitmotif (what plays when you talk to a character and pick their
    upgrade), with their theme's instruments."""
    cfg = THEME_CFG[MOTIF_THEME[name]]
    store = {}
    orig = T._motif

    def _motif(fn_notes, length):
        x = np.zeros((int(SR * length), 2))
        with capturing(cfg) as events:
            fn_notes(x)
        store.update(buf=x, events=events)
        return x

    T._motif = _motif
    try:
        T.GIVERS[name]()
    finally:
        T._motif = orig
    y = _assemble(store["buf"], store["events"], cfg, sf2, 0.16)
    # Cola corta al final para que no se corte en seco / Short tail fade so it doesn't stop dead
    k = int(SR * 0.08)
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    return y


def _put(buf: np.ndarray, e: dict) -> None:
    sig = A.stereo(e["audio"] * e.get("gain", 1.0), e["pan"])
    i = max(0, int(e["at"] * SR))
    if i >= len(buf):
        return
    end = min(len(buf), i + len(sig))
    buf[i:end] += sig[: end - i]
