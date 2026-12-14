"""Temas propios de cada personaje del plano astral y los instrumentos nuevos que usan.
Cada tema intenta sonar a quien es: Svinho a bossa y a estadio, Stolk a gimnasio y a chulería,
Silly a chiptune y teclado, Doc a consulta tranquila con su pitido de monitor, Mr. Ad a anuncio
de juguetes medio roto, el Pinche a cocina con prisa (tarantela), Charo a vals de abuela que teje,
Magnus a jazz de despacho con caja registradora, SuperK a fanfarria de héroe y Lil Key a dembow.
Además, los "giver_*" (lo que suena al hablar con ellos) son el arranque de su tema: un leitmotiv.

Each astral-plane character's own theme and the new instruments they use. Each theme tries to
sound like who they are: Svinho bossa and stadium, Stolk gym and swagger, Silly chiptune and
keyboard, Doc a calm clinic with its monitor beep, Mr. Ad a half-broken toy advert, the Kitchen Boy
a kitchen in a hurry (tarantella), Charo a knitting grandma's waltz, Magnus office jazz with a cash
register, SuperK a hero's fanfare and Lil Key dembow. The "giver_*" sounds (heard when talking to
them) are the opening of their theme: a leitmotif.

Lo usa tools/make_audio.py / Used by tools/make_audio.py
"""
import numpy as np

import make_audio as A
from make_audio import SR, midi, t_axis, noise, lp, hp, bp, env_ar, pluck, bar, saw_pad, breath, thump, place, mix, loop_render, vowel, sweep_noise

RNG = np.random.default_rng(77)


# --- Instrumentos nuevos / New instruments -------------------------------------------

def fm_ep(freq: float, dur: float = 2.0, amp: float = 0.3, bright: float = 0.5) -> np.ndarray:
    """Piano eléctrico de FM (tipo Rhodes) / FM electric piano (Rhodes-like)."""
    t = t_axis(dur)
    idx = (1.2 + 2.2 * bright) * np.exp(-t * 3.0) + 0.25
    car = np.sin(2 * np.pi * freq * t + np.sin(2 * np.pi * freq * t) * idx)
    tine = np.sin(2 * np.pi * freq * 13.9 * t) * np.exp(-t * 45) * 0.12 * bright
    e = np.exp(-t * (1.0 + freq / 1100))
    return (car * e + tine) * env_ar(len(t), 0.002, 0.08) * amp


def pulse(freq: float, dur: float, amp: float = 0.2, duty: float = 0.5, decay: float = 5.0, cutoff: float = 4500) -> np.ndarray:
    """Onda cuadrada de consola antigua / Old console square wave."""
    t = t_axis(dur)
    w = np.where((freq * t) % 1.0 < duty, 1.0, -1.0)
    return lp(w, cutoff) * np.exp(-t * decay) * env_ar(len(t), 0.002, 0.02) * amp


def reed(freqs: list, dur: float, amp: float = 0.1, attack: float = 0.04, release: float = 0.15, trem: float = 5.5,
         cutoff: float = 2600) -> np.ndarray:
    """Acordeón: lengüetas desafinadas un pelín, con trémolo / Accordion: slightly detuned reeds, with tremolo."""
    t = t_axis(dur)
    out = np.zeros(len(t))
    for f in freqs:
        for det in (-0.003, 0.0035):
            ph = (f * (1 + det) * t) % 1.0
            out += np.where(ph < 0.42, 1.0, -1.0) * 0.6 + (2 * ph - 1) * 0.4
    out = lp(out, cutoff, 3) * (1 + 0.15 * np.sin(2 * np.pi * trem * t))
    return out / max(1, len(freqs) * 2) * env_ar(len(t), attack, release) * amp


def brass(freqs: list, dur: float, amp: float = 0.15, attack: float = 0.06, release: float = 0.2, peak: float = 3200,
          mute: bool = False) -> np.ndarray:
    """Metal: sierra con un filtro que se abre al soplar / Brass: a saw with a filter that opens as it's blown."""
    t = t_axis(dur)
    x = np.zeros(len(t))
    for f in freqs:
        vib = 1 + 0.003 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.4, 0, 1)
        ph = np.cumsum(f * vib) / SR % 1.0
        x += 2 * ph - 1
    x /= max(1, len(freqs))
    fe = np.clip(t / attack, 0, 1) * (0.55 + 0.45 * np.exp(-t * 4))
    y = lp(x, 500) * (1 - fe) + lp(x, peak) * fe
    if mute:
        y = bp(y, 600, 2600) * 1.6
    return y * env_ar(len(t), attack * 0.6, release) * amp


def whistle(freq: float, dur: float, amp: float = 0.2, vib: float = 5.5) -> np.ndarray:
    """Silbido o flauta: seno con vibrato que entra tarde y un poco de aire / Whistle or flute: a sine with late vibrato and some air."""
    t = t_axis(dur)
    v = 1 + 0.006 * np.sin(2 * np.pi * vib * t) * np.clip((t - 0.15) / 0.3, 0, 1)
    tone = np.sin(2 * np.pi * np.cumsum(freq * v) / SR)
    air = bp(noise(dur), freq * 0.8, freq * 1.3) * 0.15
    return (tone + air) * env_ar(len(t), 0.03, 0.12) * amp


def kick(amp: float = 0.5, f: float = 55.0, drop: float = 8.0) -> np.ndarray:
    return thump(f, 0.45, amp, drop)


def snare(amp: float = 0.25, dur: float = 0.22, tone: float = 190.0) -> np.ndarray:
    t = t_axis(dur)
    return (bp(noise(dur), 1500, 7500) * np.exp(-t * 18) + np.sin(2 * np.pi * tone * t) * np.exp(-t * 30) * 0.6) * amp


def hat(amp: float = 0.08, open_: bool = False) -> np.ndarray:
    dur = 0.35 if open_ else 0.07
    t = t_axis(dur)
    return hp(noise(dur), 7000) * np.exp(-t * (12 if open_ else 65)) * amp


def clap(amp: float = 0.22) -> np.ndarray:
    dur = 0.25
    t = t_axis(dur)
    x = bp(noise(dur), 900, 3200)
    e = np.zeros(len(t))
    for d in (0.0, 0.011, 0.022):
        e += np.exp(-np.clip(t - d, 0, None) * 90) * (t >= d)
    e += np.exp(-t * 14) * 0.4
    return x * e * amp


def shaker(amp: float = 0.05) -> np.ndarray:
    dur = 0.08
    return bp(noise(dur), 4000, 10000) * np.hanning(int(dur * SR)) * amp


def rim(amp: float = 0.15) -> np.ndarray:
    return bar(1750, 0.06, amp, "wood", 1.0)


def timpani(freq: float, amp: float = 0.4) -> np.ndarray:
    t = t_axis(1.4)
    return thump(freq, 1.4, amp, 2.0) + lp(noise(1.4), 400) * np.exp(-t * 9) * amp * 0.25


def sub808(freq: float, dur: float, amp: float = 0.4, glide: float = 0.0) -> np.ndarray:
    """Bajo 808: seno grave que se apaga despacio, con un deslizamiento opcional / 808 bass: a low sine fading slowly, with an optional glide."""
    t = t_axis(dur)
    f = freq * (2 ** (glide / 12 * np.exp(-t * 18)))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR)
    y = np.tanh(y * 1.6) / np.tanh(1.6)
    return y * np.exp(-t * 1.6) * env_ar(len(t), 0.004, 0.06) * amp


def metal(freq: float, dur: float = 0.8, amp: float = 0.2) -> np.ndarray:
    """Golpe metálico: cazo, pesa del gimnasio / A metallic hit: a pan, a gym weight."""
    t = t_axis(dur)
    out = np.zeros(len(t))
    for r, g, d in ((1.0, 1.0, 5), (2.31, 0.6, 7), (3.67, 0.4, 9), (5.13, 0.25, 12), (7.2, 0.15, 16)):
        out += np.sin(2 * np.pi * freq * r * t) * g * np.exp(-t * d)
    return out * env_ar(len(t), 0.001, 0.05) * amp / 2.4


def glock(freq: float, dur: float = 1.4, amp: float = 0.2) -> np.ndarray:
    """Glockenspiel / caja de música / Glockenspiel / music box."""
    t = t_axis(dur)
    out = np.zeros(len(t))
    for r, g, d in ((1.0, 1.0, 2.2), (2.76, 0.35, 5.0), (5.4, 0.15, 9.0), (8.93, 0.06, 14.0)):
        if freq * r < SR * 0.45:
            out += np.sin(2 * np.pi * freq * r * t) * g * np.exp(-t * d)
    return out * env_ar(len(t), 0.001, 0.05) * amp


def bitcrush(x: np.ndarray, bits: int = 5, down: int = 3) -> np.ndarray:
    y = np.repeat(x[::down], down, axis=0)[: len(x)]
    q = 2 ** bits
    return np.round(y * q) / q


def crowd(dur: float, amp: float = 0.08) -> np.ndarray:
    """Murmullo de estadio que crece y baja / A stadium murmur that swells and falls."""
    t = t_axis(dur)
    x = bp(noise(dur), 300, 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + RNG.uniform(0, 6)))
    return x * np.sin(np.pi * t / dur) ** 1.5 * amp


def _strum(buf, notes, at, amp, pan=0.0, spread=0.012, bright=0.45, dur=1.4, up=False):
    order = notes[::-1] if up else notes
    for k, n in enumerate(order):
        place(buf, pluck(midi(n), dur, amp, bright), at + k * spread, pan - 0.15 + 0.1 * k)


# --- Temas / Themes ---------------------------------------------------------------

def svinho_theme() -> np.ndarray:
    """Svinho: bossa nova en Fa con guitarra de nailon, surdo, shaker y clave, una melodía silbada
    y, en la segunda vuelta, un murmullo de estadio y el silbato del árbitro.
    Svinho: F-major bossa nova with nylon guitar, surdo, shaker and clave, a whistled tune and, on
    the second pass, a stadium murmur and the referee's whistle."""
    beat = 60.0 / 120
    bar_len = beat * 4
    chords = [[41, 57, 60, 64], [43, 58, 62, 65], [36, 58, 62, 64], [41, 57, 60, 64],
              [46, 57, 62, 65], [45, 55, 60, 64], [38, 57, 60, 65], [36, 58, 62, 64]]
    mel_a = [(0, 0.5, 72), (0, 1.5, 74), (0, 2, 76), (0, 3.5, 77), (1, 0, 76), (1, 1, 74), (1, 2.5, 70), (2, 0, 72),
             (2, 1.5, 70), (2, 2, 69), (3, 0, 72), (4, 0.5, 74), (4, 1.5, 77), (4, 2, 81), (5, 0, 79), (5, 1.5, 76),
             (5, 2, 72), (6, 0, 74), (6, 1.5, 72), (6, 2, 69), (7, 0, 70), (7, 2, 67)]
    clave = [0, 3, 6, 10, 12]   # en semicorcheas sobre dos compases / in sixteenths over two bars
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            # Bajo: raíz y quinta, con anticipación / Bass: root and fifth, with an anticipation
            place(buf, pluck(midi(ch[0] - 12), 1.2, 0.28, 0.2, 0.995), s, -0.05)
            place(buf, pluck(midi(ch[0] - 5), 1.0, 0.22, 0.2, 0.995), s + 2 * beat, -0.05)
            place(buf, pluck(midi(ch[0] - 12), 0.6, 0.16, 0.2, 0.99), s + 3.5 * beat, -0.05)
            # Guitarra de bossa / Bossa guitar
            pat = [0.0, 1.5, 2.5] if i % 2 == 0 else [0.5, 1.5, 3.0]
            for b in pat:
                _strum(buf, ch[1:], s + b * beat, 0.07, -0.25, 0.01, 0.35, 1.0)
            # Percusión / Percussion
            place(buf, thump(58, 0.5, 0.22, 4.0), s + beat, 0.0)
            place(buf, thump(52, 0.6, 0.3, 3.5), s + 3 * beat, 0.0)
            for k in range(16):
                place(buf, shaker(0.035 if k % 4 else 0.055), s + k * beat / 4, 0.45)
            for c in clave:
                bi, k = divmod(c, 16)
                if bi == i % 2:
                    place(buf, rim(0.09), s + k * beat / 4, -0.4)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n in mel_a:
                place(buf, whistle(midi(n + (12 if second and bi >= 4 else 0)), beat * 1.1, 0.16), base + bi * bar_len + b * beat, 0.1)
        # Estadio y silbato en la segunda vuelta / Stadium and whistle on the second pass
        place(buf, crowd(8 * bar_len, 0.05), off + 8 * bar_len, 0.0, human=False)
        for k in range(3):
            place(buf, whistle(2900, 0.12 if k < 2 else 0.45, 0.07, 14.0), off + 15 * bar_len + 2 * beat + k * 0.2, 0.3, human=False)

    return loop_render(build, bar_len * bars, 0.25)


def stolk_theme() -> np.ndarray:
    """Stolk: chulería de patio. Medio tiempo pesado en Mi menor: bombo y caja gordos, un bajo
    saturado que hace el riff, acordes de metal a golpes y el clonc de una pesa en cada compás.
    Stolk: schoolyard swagger. A heavy half-time groove in E minor: fat kick and snare, a gritty
    bass doing the riff, punchy brass chords and the clank of a weight every bar."""
    beat = 60.0 / 86
    bar_len = beat * 4
    riff = [(0, 40), (0.75, 40), (1.5, 43), (2.0, 45), (2.75, 46), (3.0, 45), (3.5, 43)]
    riff_b = [(0, 36), (0.75, 36), (1.5, 40), (2.0, 43), (2.75, 42), (3.0, 40), (3.5, 38)]
    bars = 16

    def bass_note(n, dur):
        t = t_axis(dur)
        ph = (midi(n) * t) % 1.0
        x = np.tanh((2 * ph - 1) * 3.0)
        return lp(x, 520) * np.exp(-t * 2.5) * env_ar(len(t), 0.004, 0.05) * 0.32

    def build(buf, off):
        for i in range(bars):
            s = off + i * bar_len
            rf = riff if (i // 4) % 2 == 0 else riff_b
            for b, n in rf:
                place(buf, bass_note(n, beat * 0.7), s + b * beat, -0.05)
            place(buf, kick(0.5, 52), s, 0.0)
            place(buf, kick(0.4, 52), s + 1.75 * beat, 0.0)
            place(buf, kick(0.35, 52), s + 2.5 * beat, 0.0)
            for b in (1, 3):
                place(buf, snare(0.28), s + b * beat, 0.05)
                place(buf, clap(0.12), s + b * beat + 0.005, -0.1)
            for k in range(8):
                place(buf, hat(0.05 if k % 2 else 0.07), s + k * beat / 2, 0.4)
            # Acordes de metal a golpes (quinta y octava) / Punchy brass power chords
            root = rf[0][1] + 12
            if i % 2 == 0:
                place(buf, brass([midi(root), midi(root + 7), midi(root + 12)], beat * 0.6, 0.12, 0.02, 0.1), s, -0.3)
                place(buf, brass([midi(root + 3), midi(root + 10)], beat * 0.4, 0.09, 0.02, 0.1), s + 2.75 * beat, 0.3)
            # La pesa del gimnasio / The gym weight
            place(buf, metal(180, 0.9, 0.12), s + 3.5 * beat, 0.5)
        # Melodía chulesca de metal en la segunda mitad / A cocky brass line in the second half
        for bi, b, n in [(8, 0, 64), (8, 1.5, 67), (8, 2, 69), (9, 0, 70), (9, 1, 69), (9, 2, 67), (10, 0, 64),
                         (12, 0, 67), (12, 1.5, 69), (12, 2, 71), (13, 0, 74), (13, 1, 71), (13, 2, 69), (14, 0, 67), (14, 2, 64)]:
            place(buf, brass([midi(n)], beat * 0.9, 0.11, 0.03, 0.15, 2400), off + bi * bar_len + b * beat, 0.15)

    return loop_render(build, bar_len * bars, 0.18)


def silly_theme() -> np.ndarray:
    """Silly: chiptune de hacker en La menor. Arpegios de onda cuadrada en semicorcheas, bajo y
    batería de 8 bits, un teclado que no para y tartamudeos de glitch al final de cada frase.
    Silly: hacker chiptune in A minor. Sixteenth-note square-wave arpeggios, 8-bit bass and drums,
    a keyboard that never stops and glitch stutters at the end of each phrase."""
    beat = 60.0 / 140
    bar_len = beat * 4
    chords = [[45, 57, 60, 64], [41, 57, 60, 65], [36, 55, 60, 64], [43, 55, 59, 62]]
    lead = [(0, 0, 76), (0, 1, 79), (0, 1.5, 81), (0, 3, 79), (1, 0, 77), (1, 1, 76), (1, 2, 72), (2, 0, 76),
            (2, 1.5, 74), (2, 2, 72), (3, 0, 71), (3, 2, 74), (4, 0, 76), (4, 1, 79), (4, 1.5, 84), (4, 3, 83),
            (5, 0, 81), (5, 1, 77), (5, 2, 81), (6, 0, 79), (6, 1, 76), (6, 2, 72), (7, 0, 74), (7, 2, 71)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 4]
            s = off + i * bar_len
            for k in range(16):
                n = ch[1 + k % 3] + (12 if k % 6 >= 3 else 0)
                place(buf, bitcrush(pulse(midi(n), beat / 4, 0.05, 0.25, 14)), s + k * beat / 4, -0.35 + 0.05 * (k % 8), human=False)
            for k in range(8):
                place(buf, bitcrush(pulse(midi(ch[0] - 12 + (12 if k % 2 else 0)), beat / 2, 0.13, 0.5, 6, 1800)), s + k * beat / 2, 0.0, human=False)
            for b in (0, 2):
                place(buf, bitcrush(kick(0.4, 60, 11)), s + b * beat, 0.0, human=False)
            for b in (1, 3):
                place(buf, bitcrush(snare(0.2, 0.15)), s + b * beat, 0.05, human=False)
            # El teclado de Silly hace de charles / Silly's keyboard plays the hi-hats
            for k in range(8):
                place(buf, bar(RNG.uniform(2400, 3200), 0.04, 0.03, "wood", 1.0), s + k * beat / 2 + beat / 4, 0.5)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n in lead:
                place(buf, pulse(midi(n + (12 if second else 0)), beat * 0.9, 0.07 if second else 0.09, 0.125 if second else 0.25, 3.0, 5000),
                      base + bi * bar_len + b * beat, 0.15, human=False)
        # Glitch: el último pulso de cada frase se repite / Glitch: the last beat of each phrase repeats
        n = int(beat * SR / 4)
        for p in (7, 15):
            at = int((off + (p + 1) * bar_len - beat) * SR)
            if at + n * 4 < len(buf):
                seg = buf[at: at + n].copy()
                for r in range(1, 4):
                    buf[at + r * n: at + (r + 1) * n] = seg * (0.9 - r * 0.15)

    return loop_render(build, bar_len * bars, 0.15)


def doc_theme() -> np.ndarray:
    """Doc: una consulta tranquila en La mayor. Piano eléctrico suave, un latido que hace de
    bombo, el pitido del monitor (afinado) y una melodía de caja de música que tranquiliza.
    Doc: a calm clinic in A major. A soft electric piano, a heartbeat as the kick, the (in-tune)
    monitor beep and a reassuring music-box melody."""
    beat = 60.0 / 76
    bar_len = beat * 4
    chords = [[45, 61, 64, 68], [42, 57, 61, 64], [38, 57, 61, 66], [40, 56, 59, 64],
              [45, 61, 64, 68], [49, 56, 61, 64], [38, 57, 62, 66], [40, 56, 59, 62]]
    melody = [(0, 0, 76), (0, 1, 80), (0, 2, 81), (1, 0, 80), (1, 2, 76), (2, 0, 78), (2, 2, 74), (3, 0, 76),
              (4, 0, 81), (4, 1, 80), (4, 2, 78), (5, 0, 76), (5, 2, 73), (6, 0, 74), (6, 1, 76), (6, 2, 78), (7, 0, 76)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            for b in (0.0, 2.0):
                for k, n in enumerate(ch[1:]):
                    place(buf, fm_ep(midi(n), 2.4, 0.07, 0.35), s + b * beat + k * 0.01, -0.3 + k * 0.25)
            place(buf, pluck(midi(ch[0] - 12), 3.0, 0.2, 0.15, 0.998), s, 0.0)
            # Latido: lub-dub / Heartbeat: lub-dub
            place(buf, thump(48, 0.35, 0.3, 7.0), s, 0.0)
            place(buf, thump(44, 0.3, 0.2, 8.0), s + 0.28, 0.0)
            # Pitido del monitor (La, en la nota) / Monitor beep (an A, in tune)
            place(buf, np.sin(2 * np.pi * 1760 * t_axis(0.09)) * env_ar(int(0.09 * SR), 0.004, 0.03) * 0.04, s + 2 * beat, 0.5, human=False)
            for k in range(8):
                place(buf, shaker(0.02), s + k * beat / 2 + beat / 4, -0.4)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n in melody:
                place(buf, glock(midi(n + (0 if not second else -12)), 2.0, 0.12 if not second else 0.09), base + bi * bar_len + b * beat, 0.1)
                if second:
                    place(buf, fm_ep(midi(n), 1.6, 0.06, 0.6), base + bi * bar_len + b * beat, -0.1)

    return loop_render(build, bar_len * bars, 0.4, 1.6)


def ad_theme() -> np.ndarray:
    """Mr. Ad: jingle de anuncio de juguetes en Do mayor, con ukelele, palmas, glockenspiel y un
    "din-don"... pero el robot está medio roto: alguna nota se desafina y la tele chisporrotea.
    Mr. Ad: a toy-advert jingle in C major, with ukulele, claps, glockenspiel and a "ding-dong"...
    but the robot is half broken: a note goes out of tune here and there and the TV crackles."""
    beat = 60.0 / 124
    bar_len = beat * 4
    chords = [[36, 64, 67, 72], [41, 65, 69, 72], [43, 62, 67, 71], [36, 64, 67, 72],
              [45, 64, 69, 72], [41, 65, 69, 72], [38, 62, 65, 69], [43, 62, 65, 71]]
    melody = [(0, 0, 79), (0, 0.5, 76), (0, 1, 79), (0, 2, 84), (1, 0, 81), (1, 1, 77), (1, 2, 81), (2, 0, 79),
              (2, 0.5, 77), (2, 1, 74), (2, 2, 71), (3, 0, 72), (4, 0, 76), (4, 0.5, 79), (4, 1, 84), (4, 2, 88),
              (5, 0, 86), (5, 1, 84), (5, 2, 81), (6, 0, 77), (6, 1, 81), (6, 2, 79), (7, 0, 74), (7, 2, 79)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            for b in range(4):
                place(buf, pluck(midi(ch[0] - 12 + (7 if b % 2 else 0)), beat * 0.8, 0.22, 0.4, 0.99), s + b * beat, 0.0)
                place(buf, kick(0.22, 62, 10), s + b * beat, 0.0)
            # Ukelele a contratiempo / Offbeat ukulele
            for b in (0.5, 1.5, 2.5, 3.5):
                _strum(buf, ch[1:], s + b * beat, 0.06, 0.25, 0.008, 0.75, 0.6)
            for b in (1, 3):
                place(buf, clap(0.14), s + b * beat, -0.15)
            for k in range(8):
                place(buf, hat(0.035), s + k * beat / 2, 0.45)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for idx, (bi, b, n) in enumerate(melody):
                f = midi(n)
                # Robot medio roto: de vez en cuando una nota sale desafinada / Half-broken robot: now and then a note comes out of tune
                if second and idx % 7 == 3:
                    f *= 2 ** (-0.6 / 12)
                place(buf, glock(f, 1.0, 0.13), base + bi * bar_len + b * beat, 0.15)
        # "Din-don" al final de cada frase y un chisporroteo de tele / "Ding-dong" at each phrase end and a TV crackle
        for p in (3, 7, 11, 15):
            place(buf, glock(midi(88), 1.2, 0.08), off + p * bar_len + 2 * beat, -0.3, human=False)
            place(buf, glock(midi(84), 1.6, 0.08), off + p * bar_len + 2.5 * beat, -0.3, human=False)
        place(buf, hp(noise(0.25), 3000) * 0.025, off + 7 * bar_len + 3.5 * beat, 0.4, human=False)

    return loop_render(build, bar_len * bars, 0.2)


def pinche_theme() -> np.ndarray:
    """El Pinche: tarantela de cocina con prisa, en Re menor y 6/8. Acordeón que hace "um-pa-pa",
    pandereta, cazos que suenan, el cuchillo picando y, debajo, el chisporroteo de la sartén.
    The Kitchen Boy: a hurried kitchen tarantella in D minor, 6/8. An "oom-pa-pa" accordion,
    tambourine, clanking pans, the knife chopping and, underneath, the frying pan sizzling."""
    e = 60.0 / 400           # una corchea / one eighth note
    bar_len = e * 6
    chords = [[38, 62, 65, 69], [45, 61, 64, 67], [38, 62, 65, 69], [43, 62, 67, 70],
              [38, 62, 65, 69], [43, 62, 67, 70], [45, 61, 64, 67], [38, 62, 65, 69]]
    melody = [69, 70, 69, 67, 65, 64, 65, 69, 74, 72, 70, 69, 67, 69, 70, 67, 64, 61, 62, 65, 69, 70, 69, 67,
              69, 74, 77, 76, 74, 72, 70, 74, 79, 77, 76, 74, 73, 76, 79, 76, 73, 69, 74, 69, 65, 62, 62, 62]
    bars = 32

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            for k in range(6):
                at = s + k * e
                if k in (0, 3):
                    place(buf, reed([midi(ch[0] - (0 if k == 0 else -7))], e * 1.4, 0.16, 0.01, 0.06, 6.0, 1600), at, -0.1)
                else:
                    place(buf, reed([midi(n) for n in ch[1:]], e * 0.8, 0.09, 0.01, 0.05), at, 0.2)
                place(buf, shaker(0.04 if k % 3 else 0.06), at, 0.45)
            if i % 2 == 0:
                place(buf, metal(RNG.choice([420, 520, 610]), 0.6, 0.06), s, -0.5)
            # Cuchillo picando / Knife chopping
            for k in (1, 2, 4, 5):
                place(buf, bar(2000, 0.04, 0.025, "wood", 1.0), s + k * e + e * 0.5, 0.55)
        # Melodía de acordeón: normal, una octava arriba, con mandolina y otra vez arriba con la segunda voz
        # Accordion tune: as is, an octave up, with mandolin, and up again with a second voice
        for rep in range(4):
            base = off + rep * 8 * bar_len
            for k, n in enumerate(melody):
                up = 12 if rep in (1, 3) else 0
                place(buf, reed([midi(n + up)], e * 1.1, 0.11, 0.005, 0.04, 6.5, 3200), base + k * e, 0.05)
                if rep == 2:
                    place(buf, pluck(midi(n + 12), 0.25, 0.06, 0.8, 0.99), base + k * e, -0.3)
                    place(buf, pluck(midi(n + 12), 0.25, 0.04, 0.8, 0.99), base + k * e + e / 2, -0.3)
                if rep == 3:
                    place(buf, reed([midi(n + 8)], e * 1.1, 0.06, 0.005, 0.04, 6.5, 2600), base + k * e, -0.2)
        # Sartén / Frying pan
        sizzle = hp(noise(bars * bar_len), 3500) * 0.008
        sizzle *= (0.7 + 0.3 * np.abs(np.sin(np.arange(len(sizzle)) / SR * 9)))
        place(buf, sizzle, off, 0.6, human=False)

    return loop_render(build, bar_len * bars, 0.22)


def charo_theme() -> np.ndarray:
    """Charo: vals de abuela en Fa mayor. Acordeón suave de fondo, guitarra que hace el vals, una
    caja de música y el clic-clic de las agujas de punto.
    Charo: a grandma's waltz in F major. A soft accordion behind, a guitar playing the waltz, a
    music box and the click-click of knitting needles."""
    beat = 60.0 / 100
    bar_len = beat * 3
    chords = [[41, 60, 65, 69], [36, 58, 64, 67], [36, 58, 64, 67], [41, 60, 65, 69],
              [46, 62, 65, 70], [41, 60, 65, 69], [36, 58, 64, 67], [41, 60, 65, 69]]
    melody = [(0, 0, 77), (0, 2, 76), (1, 0, 74), (1, 2, 72), (2, 0, 70), (3, 0, 72), (3, 2, 77), (4, 0, 74),
              (4, 1, 77), (4, 2, 82), (5, 0, 81), (6, 0, 79), (6, 1, 76), (6, 2, 72), (7, 0, 77)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            place(buf, reed([midi(n) for n in ch[1:]], bar_len + 0.2, 0.05, 0.25, 0.4, 4.5, 1700), s, -0.2, human=False)
            place(buf, pluck(midi(ch[0] - 12), 2.0, 0.26, 0.2, 0.997), s, 0.0)
            for b in (1, 2):
                _strum(buf, ch[1:], s + b * beat, 0.045, 0.2, 0.01, 0.3, 1.0)
            # Agujas de punto / Knitting needles
            for b in (0.5, 1.5, 2.5):
                place(buf, bar(RNG.uniform(3000, 3400), 0.03, 0.02, "wood", 1.0), s + b * beat, 0.5)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n in melody:
                place(buf, glock(midi(n + (12 if not second else 0)), 1.6, 0.09), base + bi * bar_len + b * beat, 0.1)
                if second:
                    place(buf, reed([midi(n)], beat * 1.5, 0.07, 0.05, 0.2, 5.0, 2400), base + bi * bar_len + b * beat, -0.05)

    return loop_render(build, bar_len * bars, 0.38, 1.5)


def magnus_theme() -> np.ndarray:
    """Magnus: jazz de despacho en Si bemol, con swing. Contrabajo que camina, platillo y
    escobillas, piano eléctrico al estilo Charleston, una trompeta con sordina y, al final de la
    vuelta, la caja registradora.
    Magnus: office jazz in B flat, swung. A walking double bass, ride and brushes, Charleston
    electric-piano comping, a muted trumpet and, at the end of the loop, the cash register."""
    beat = 60.0 / 132
    bar_len = beat * 4
    sw = beat * 2 / 3        # corchea con swing / swung eighth
    chords = [[46, 62, 65, 69], [43, 58, 62, 65], [36, 58, 63, 67], [41, 57, 63, 67],
              [46, 62, 65, 69], [39, 58, 62, 67], [36, 58, 63, 67], [41, 57, 63, 67]]
    walks = [[46, 50, 53, 55], [43, 46, 50, 48], [48, 51, 55, 53], [41, 45, 48, 44],
             [46, 50, 53, 51], [39, 43, 46, 44], [48, 46, 45, 43], [41, 43, 45, 47]]
    melody = [(0, 0, 74), (0, 1 + 2 / 3, 72), (0, 2, 70), (1, 0, 74), (1, 1, 77), (1, 2, 75), (2, 0, 72),
              (2, 2 + 2 / 3, 70), (3, 0, 67), (3, 2, 69), (4, 0, 70), (4, 1, 74), (4, 2, 77), (5, 0, 79), (5, 1 + 2 / 3, 77),
              (5, 2, 75), (6, 0, 72), (6, 1, 75), (6, 2, 74), (7, 0, 70)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            for b in range(4):
                place(buf, pluck(midi(walks[i % 8][b] - 12), beat * 1.2, 0.28, 0.2, 0.994), s + b * beat, -0.1)
                place(buf, hat(0.05, True), s + b * beat, 0.4)
            for b in (1, 3):
                place(buf, hat(0.035, True), s + b * beat + sw, 0.4)
                place(buf, lp(breath(beat * 0.6, 1800, 6500, 0.05), 6000) * env_ar(int(beat * 0.6 * SR), 0.03, 0.3), s + b * beat, 0.2)
            for b in (0.0, 1.0 + 2 / 3):
                for k, n in enumerate(ch[1:]):
                    place(buf, fm_ep(midi(n), beat * 1.4, 0.06, 0.4), s + b * beat + k * 0.008, -0.35 + k * 0.2)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n in melody:
                place(buf, brass([midi(n + (12 if second and bi >= 4 else 0))], beat * 0.9, 0.12, 0.04, 0.12, 2600, True),
                      base + bi * bar_len + b * beat, 0.15)
        # Caja registradora: "ka-ching" / Cash register: "ka-ching"
        at = off + 15 * bar_len + 3 * beat
        place(buf, bar(1200, 0.1, 0.05, "wood", 0.9), at, 0.4, human=False)
        place(buf, glock(midi(96), 1.5, 0.07), at + 0.08, 0.4, human=False)
        place(buf, glock(midi(91), 1.5, 0.05), at + 0.1, 0.4, human=False)

    return loop_render(build, bar_len * bars, 0.3)


def superk_theme() -> np.ndarray:
    """SuperK: fanfarria de héroe en Si bemol mayor. Cuerdas en corcheas que empujan, timbales,
    redobles de caja al final de las frases, acordes de metal que se abren y una melodía que sube.
    SuperK: a hero's fanfare in B-flat major. Driving eighth-note strings, timpani, snare rolls at
    phrase ends, swelling brass chords and a rising melody."""
    beat = 60.0 / 108
    bar_len = beat * 4
    chords = [[46, 58, 62, 65], [42, 57, 61, 66], [39, 55, 58, 63], [41, 57, 60, 65],
              [46, 58, 62, 65], [43, 58, 62, 67], [39, 58, 63, 67], [41, 57, 60, 65]]
    melody = [(0, 0, 65, 1), (0, 1, 70, 1), (0, 2, 72, 1), (0, 3, 74, 1), (1, 0, 77, 3), (1, 3, 74, 1), (2, 0, 75, 1.5),
              (2, 1.5, 74, 0.5), (2, 2, 72, 2), (3, 0, 77, 4), (4, 0, 74, 1), (4, 1, 77, 1), (4, 2, 82, 2), (5, 0, 81, 1.5),
              (5, 1.5, 79, 0.5), (5, 2, 77, 2), (6, 0, 79, 1), (6, 1, 75, 1), (6, 2, 72, 2), (7, 0, 70, 4)]
    bars = 16

    def strings_note(n, dur, amp):
        return saw_pad([midi(n)], dur, amp, 0.01, 0.06, 2600)

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            for k in range(8):
                place(buf, strings_note(ch[0] + (12 if k % 2 else 0), beat * 0.45, 0.35), s + k * beat / 2, -0.2, human=False)
            place(buf, brass([midi(n) for n in ch[1:]], bar_len * 0.95, 0.07, 0.35, 0.4, 2200), s, 0.25, human=False)
            place(buf, timpani(midi(ch[0]), 0.3), s, 0.0)
            place(buf, timpani(midi(ch[0] - 5), 0.2), s + 2 * beat, 0.0)
            place(buf, snare(0.12), s + beat, 0.1)
            place(buf, snare(0.12), s + 3 * beat, 0.1)
            if i % 4 == 3:
                for k in range(8):
                    place(buf, snare(0.06 + 0.012 * k, 0.1), s + 2 * beat + k * beat / 4, 0.1, human=False)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n, d in melody:
                place(buf, brass([midi(n + (12 if second else 0))], beat * d * 0.95, 0.15, 0.05, 0.25, 3400),
                      base + bi * bar_len + b * beat, 0.05)
                if second:
                    place(buf, brass([midi(n)], beat * d * 0.95, 0.09, 0.05, 0.25, 2600), base + bi * bar_len + b * beat, -0.15)

    return loop_render(build, bar_len * bars, 0.32, 1.6)


def lilkey_theme() -> np.ndarray:
    """Lil Key: dembow en La menor. Bombo en cada tiempo, la caja del dembow, shaker, un 808 que
    se desliza, un sinte de pulsos con eco y, en la segunda mitad, un "¡eh!" de coro.
    Lil Key: dembow in A minor. A kick on every beat, the dembow snare, shaker, a sliding 808, a
    plucky synth with an echo and, in the second half, an "eh!" vocal chop."""
    beat = 60.0 / 112
    bar_len = beat * 4
    chords = [[45, 57, 60, 64], [41, 57, 60, 65], [36, 55, 60, 64], [43, 55, 59, 62]]
    hook = [(0, 0, 76), (0, 0.75, 76), (0, 1.5, 74), (0, 2.5, 72), (0, 3, 74), (1, 0, 72), (1, 0.75, 69), (1, 1.5, 72),
            (2, 0, 72), (2, 0.75, 72), (2, 1.5, 71), (2, 2.5, 67), (2, 3, 71), (3, 0, 69), (3, 1.5, 64)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 4]
            s = off + i * bar_len
            for b in range(4):
                place(buf, kick(0.42, 56, 9), s + b * beat, 0.0, human=False)
            for k in (3, 6, 11, 14):
                place(buf, snare(0.17, 0.14, 230), s + k * beat / 4, 0.05, human=False)
                place(buf, rim(0.06), s + k * beat / 4, -0.2, human=False)
            for k in range(8):
                place(buf, shaker(0.05 if k % 2 else 0.03), s + k * beat / 2, 0.4)
            place(buf, sub808(midi(ch[0] - 12), bar_len * 0.95, 0.32, 5.0 if i % 4 == 0 else 0.0), s, 0.0, human=False)
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 0.3, 0.03, 0.2, 0.4, 1500), s, 0.0, human=False)
        for rep in range(4):
            base = off + rep * 4 * bar_len
            for bi, b, n in hook:
                at = base + bi * bar_len + b * beat
                p = pulse(midi(n + (12 if rep % 2 else 0)), beat * 0.6, 0.08, 0.3, 7, 3800)
                place(buf, p, at, -0.15, human=False)
                place(buf, p * 0.35, at + beat * 0.75, 0.35, human=False)   # eco / echo
        # "¡Eh!" de coro en la segunda mitad / An "eh!" vocal chop in the second half
        for bi in (8, 10, 12, 14):
            place(buf, vowel(0.22, 330, 300, 0.12), off + bi * bar_len + 3 * beat, 0.0, human=False)

    return loop_render(build, bar_len * bars, 0.2)


def vibes(freq: float, dur: float = 3.0, amp: float = 0.15, trem: float = 4.2) -> np.ndarray:
    """Vibráfono: barra de metal suave con el trémolo del motor / Vibraphone: a soft metal bar with the motor's tremolo."""
    t = t_axis(dur)
    tone = np.sin(2 * np.pi * freq * t) + np.sin(2 * np.pi * freq * 4.0 * t) * 0.18 * np.exp(-t * 6)
    tone += np.sin(2 * np.pi * freq * 10.0 * t) * 0.05 * np.exp(-t * 20)
    e = np.exp(-t * 0.9) * (1 - 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * trem * t)))
    return tone * e * env_ar(len(t), 0.003, 0.3) * amp


def twang(freq: float, dur: float = 2.5, amp: float = 0.12) -> np.ndarray:
    """Guitarra eléctrica limpia con trémolo de palanca, la de las pelis raras / A clean electric guitar with whammy wobble, the weird-film one."""
    t = t_axis(dur)
    f = freq * (1 + 0.004 * np.sin(2 * np.pi * 5.0 * t) * np.clip(t / 0.6, 0, 1))
    ph = np.cumsum(f) / SR
    y = np.sin(2 * np.pi * ph) + 0.35 * np.sin(4 * np.pi * ph) + 0.12 * np.sin(6 * np.pi * ph)
    return lp(y, 2400) * np.exp(-t * 1.1) * env_ar(len(t), 0.004, 0.4) * amp


def lynx_theme() -> np.ndarray:
    """D. Lyps: jazz lento y raro en Re menor, como un club vacío a las tres de la mañana. Un pad
    oscuro que respira, contrabajo que pisa poco, escobillas casi sin tocar, vibráfono con trémolo y
    una guitarra eléctrica con mucho eco que canta despacio. Un acorde se tuerce a mitad de vuelta.
    D. Lyps: slow, strange jazz in D minor, like an empty club at three in the morning. A dark pad
    that breathes, a sparse double bass, barely-there brushes, a tremolo vibraphone and a
    heavily-echoed electric guitar singing slowly. One chord bends halfway through the loop."""
    beat = 60.0 / 62
    bar_len = beat * 4
    chords = [[38, 53, 57, 60, 64], [34, 53, 58, 62, 65], [31, 53, 58, 62, 64], [33, 52, 55, 61, 64],
              [38, 53, 57, 60, 64], [36, 52, 55, 58, 63], [34, 50, 53, 58, 61], [33, 49, 55, 57, 64]]
    melody = [(0, 0, 69, 3), (0, 3, 67, 1), (1, 0, 65, 2), (1, 2, 62, 2), (2, 0, 64, 1.5), (2, 1.5, 65, 0.5),
              (2, 2, 67, 2), (3, 0, 61, 4), (4, 0, 69, 2), (4, 2, 72, 2), (5, 0, 70, 3), (5, 3, 67, 1),
              (6, 0, 65, 2), (6, 2, 61, 2), (7, 0, 62, 4)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 2.5, 0.07, 1.8, 2.5, 800), s, 0.0, human=False)
            place(buf, pluck(midi(ch[0]), beat * 2.5, 0.3, 0.12, 0.996), s, -0.1)
            place(buf, pluck(midi(ch[0] + 7), beat * 1.5, 0.18, 0.12, 0.995), s + 2.5 * beat, -0.1)
            for b in range(4):
                place(buf, lp(breath(beat * 0.9, 1500, 6000, 0.025), 5000) * env_ar(int(beat * 0.9 * SR), 0.1, 0.4), s + b * beat, 0.3)
            if i % 2 == 1:
                place(buf, hat(0.025, True), s + 3.66 * beat, 0.45)
            for k, n in enumerate(ch[2:]):
                place(buf, vibes(midi(n + 12), 3.0, 0.045), s + 1.5 * beat + k * 0.12, -0.4 + k * 0.3)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n, d in melody:
                at = base + bi * bar_len + b * beat
                if second:
                    g = twang(midi(n), beat * d + 1.2, 0.11)
                    place(buf, g, at, -0.1)
                    place(buf, g * 0.3, at + beat * 0.75, 0.4)
                    place(buf, g * 0.12, at + beat * 1.5, -0.4)
                else:
                    place(buf, vibes(midi(n + 12), beat * d + 1.5, 0.11), at, 0.1)
        # Un viento que sube al final de la vuelta / A wind rising at the end of the loop
        at = off + 14 * bar_len
        w = lp(noise(bar_len * 2), 900) * np.linspace(0, 1, int(bar_len * 2 * SR)) ** 2 * 0.04
        place(buf, w, at, 0.0, human=False)

    return loop_render(build, bar_len * bars, 0.45, 2.0)


def luna_theme() -> np.ndarray:
    """Luna: un vals espacial en Fa mayor a 3/4, ingrávido. Pad de cuerdas que flota, arpegios de
    glockenspiel que suben como burbujas, un bajo de piano eléctrico que casi no toca el suelo y, de
    fondo, los pitidos de la radio de la nave. La melodía la silba un theremín (un silbido con mucho
    vibrato) que se queda colgado en las notas largas.
    Luna: a weightless space waltz in F major in 3/4. A string pad floating along, glockenspiel
    arpeggios rising like bubbles, an electric-piano bass that barely touches the ground and, in the
    background, the ship radio's beeps. The tune is whistled by a theremin (a whistle with lots of
    vibrato) that hangs on the long notes."""
    beat = 60.0 / 96
    bar_len = beat * 3
    chords = [[41, 57, 60, 64, 69], [38, 57, 62, 65, 69], [34, 58, 62, 65, 70], [36, 55, 60, 64, 67],
              [41, 57, 60, 64, 72], [33, 57, 60, 64, 69], [34, 58, 62, 65, 69], [36, 55, 58, 64, 67]]
    melody = [(0, 0, 72, 2), (0, 2, 74, 1), (1, 0, 76, 3), (2, 0, 74, 2), (2, 2, 72, 1), (3, 0, 67, 3),
              (4, 0, 72, 1), (4, 1, 76, 1), (4, 2, 79, 1), (5, 0, 81, 3), (6, 0, 79, 2), (6, 2, 77, 1), (7, 0, 76, 3)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 2.0, 0.06, 1.2, 2.0, 1400), s, 0.0, human=False)
            place(buf, fm_ep(midi(ch[0]), beat * 2.5, 0.22, 0.3), s, -0.15)
            for b in range(3):
                n = ch[1 + (b + i) % 4] + 12
                place(buf, glock(midi(n), 1.0, 0.05), s + b * beat, -0.5 + b * 0.5)
            if i % 4 == 3:
                for k in range(3):
                    place(buf, pulse(midi(96 + k * 2), 0.05, 0.03, 0.5, 30.0, 6000), s + 2.0 * beat + k * 0.09, 0.6)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n, d in melody:
                at = base + bi * bar_len + b * beat
                w = whistle(midi(n + (12 if second else 0) - 12), beat * d + 0.4, 0.09, 6.5)
                place(buf, w, at, 0.15)
                place(buf, w * 0.25, at + beat * 0.5, -0.4)

    return loop_render(build, bar_len * bars, 0.5, 2.2)


def giver_luna():
    """Leitmotiv de Luna: tres pitidos de radio («aquí Luna, cambio») y un arpegio de glockenspiel
    que sube y se queda flotando / Luna's leitmotif: three radio beeps ("Luna here, over") and a
    glockenspiel arpeggio that rises and stays floating."""
    def f(x):
        for k in range(3):
            place(x, pulse(midi(93), 0.06, 0.05, 0.5, 30.0, 6000), k * 0.11, 0.3)
        for i, n in enumerate((65, 69, 72, 77, 81)):
            place(x, glock(midi(n), 1.6, 0.14), 0.45 + i * 0.12, -0.4 + i * 0.2)
        place(x, saw_pad([midi(n) for n in (57, 60, 65)], 2.2, 0.08, 0.5, 1.4, 1200), 0.4, 0.0, human=False)
    return _motif(f, 3.0)


THEMES = {
    "music_svinho": (svinho_theme, 0.48), "music_stolk": (stolk_theme, 0.55), "music_silly": (silly_theme, 0.5),
    "music_doc": (doc_theme, 0.5), "music_ad": (ad_theme, 0.55), "music_pinche": (pinche_theme, 0.55),
    "music_charo": (charo_theme, 0.5), "music_magnus": (magnus_theme, 0.55), "music_superk": (superk_theme, 0.55),
    "music_lilkey": (lilkey_theme, 0.55), "music_lynx": (lynx_theme, 0.5), "music_luna": (luna_theme, 0.5),
}


# --- Leitmotivs: lo que suena al hablar con cada uno / What plays when you talk to each one ---

def _motif(fn_notes, length: float) -> np.ndarray:
    x = np.zeros((int(SR * length), 2))
    fn_notes(x)
    return x


def giver_svinho():
    def f(x):
        for at, n in ((0.0, 72), (0.18, 74), (0.27, 76), (0.55, 77), (0.72, 76)):
            place(x, whistle(midi(n), 0.3, 0.3), at, 0.1)
        for at in (0.0, 0.36, 0.55):
            _strum(x, [57, 60, 64], at, 0.1, -0.2, 0.01, 0.35, 1.0)
        place(x, thump(52, 0.6, 0.3, 3.5), 0.55, 0.0)
    return _motif(f, 2.0)


def giver_stolk():
    def f(x):
        for at, n in ((0.0, 40), (0.26, 40), (0.52, 43), (0.7, 45)):
            t = t_axis(0.3)
            ph = (midi(n) * t) % 1.0
            place(x, lp(np.tanh((2 * ph - 1) * 3.0), 520) * np.exp(-t * 3) * 0.5, at, 0.0)
        place(x, kick(0.6, 52), 0.0, 0.0)
        place(x, snare(0.35), 0.52, 0.0)
        place(x, metal(180, 1.0, 0.2), 0.9, 0.4)
    return _motif(f, 2.0)


def giver_silly():
    def f(x):
        for k, n in enumerate([76, 79, 81, 84, 81, 88]):
            place(x, bitcrush(pulse(midi(n), 0.12, 0.2, 0.25, 8)), k * 0.07, -0.3 + k * 0.12, human=False)
        for k in range(5):
            place(x, bar(RNG.uniform(2400, 3200), 0.04, 0.08, "wood", 1.0), 0.5 + k * 0.06, 0.4)
    return _motif(f, 1.4)


def giver_doc():
    def f(x):
        place(x, thump(48, 0.35, 0.5, 7.0), 0.0, 0.0)
        place(x, thump(44, 0.3, 0.35, 8.0), 0.28, 0.0)
        place(x, np.sin(2 * np.pi * 1760 * t_axis(0.1)) * env_ar(int(0.1 * SR), 0.004, 0.03) * 0.15, 0.6, 0.3, human=False)
        for k, n in enumerate([76, 80, 81]):
            place(x, glock(midi(n), 1.8, 0.25), 0.7 + k * 0.22, 0.1)
    return _motif(f, 2.4)


def giver_ad():
    def f(x):
        for k, n in enumerate([79, 76, 79, 84]):
            place(x, glock(midi(n), 1.0, 0.25), k * 0.13, 0.1)
        place(x, glock(midi(88) * 2 ** (-0.5 / 12), 1.2, 0.18), 0.65, -0.2)
        place(x, glock(midi(84), 1.6, 0.18), 0.85, -0.2)
        place(x, hp(noise(0.15), 3000) * 0.06, 1.05, 0.4, human=False)
    return _motif(f, 2.2)


def giver_pinche():
    def f(x):
        e = 60.0 / 400
        for k, n in enumerate([69, 70, 69, 67, 65, 64]):
            place(x, reed([midi(n)], e * 1.1, 0.25, 0.005, 0.04, 6.5, 3200), k * e, 0.05)
        place(x, metal(520, 0.7, 0.15), 0.0, -0.4)
        place(x, metal(610, 0.7, 0.12), 0.9, 0.4)
    return _motif(f, 1.8)


def giver_charo():
    def f(x):
        for k, (at, n) in enumerate([(0.0, 77), (0.6, 76), (0.9, 74), (1.2, 72)]):
            place(x, glock(midi(n + 12), 1.8, 0.22), at, 0.1)
        place(x, reed([midi(65), midi(69), midi(72)], 1.8, 0.12, 0.2, 0.4, 4.5, 1700), 0.0, -0.2, human=False)
        for at in (0.3, 0.45, 0.75):
            place(x, bar(3200, 0.03, 0.05, "wood", 1.0), at, 0.5)
    return _motif(f, 2.4)


def giver_magnus():
    def f(x):
        for k, (at, n) in enumerate([(0.0, 74), (0.3, 72), (0.45, 70), (0.75, 74)]):
            place(x, brass([midi(n)], 0.35, 0.25, 0.04, 0.12, 2600, True), at, 0.15)
        place(x, bar(1200, 0.1, 0.12, "wood", 0.9), 1.15, 0.4, human=False)
        place(x, glock(midi(96), 1.5, 0.15), 1.23, 0.4, human=False)
    return _motif(f, 2.6)


def giver_superk():
    def f(x):
        for at, n, d in ((0.0, 65, 0.2), (0.2, 70, 0.2), (0.4, 72, 0.2), (0.6, 74, 0.2), (0.8, 77, 0.9)):
            place(x, brass([midi(n)], d, 0.3, 0.04, 0.2, 3400), at, 0.05)
        place(x, timpani(midi(46), 0.45), 0.8, 0.0)
    return _motif(f, 2.4)


def giver_lilkey():
    def f(x):
        b = 60.0 / 112
        for k in range(4):
            place(x, kick(0.5, 56, 9), k * b, 0.0, human=False)
        for k in (3, 6, 11, 14):
            place(x, snare(0.22, 0.14, 230), k * b / 4, 0.05, human=False)
        place(x, sub808(midi(33), 1.8, 0.45, 5.0), 0.0, 0.0, human=False)
        for at, n in ((0.0, 76), (0.4, 76), (0.8, 74), (1.34, 72)):
            place(x, pulse(midi(n), 0.3, 0.18, 0.3, 7, 3800), at, -0.15, human=False)
        place(x, vowel(0.22, 330, 300, 0.25), 1.6, 0.0, human=False)
    return _motif(f, 2.4)


def giver_lynx():
    def f(x):
        place(x, saw_pad([midi(n) for n in (53, 57, 60, 64)], 2.8, 0.1, 0.6, 1.4, 800), 0.0, 0.0, human=False)
        place(x, pluck(midi(38), 2.0, 0.35, 0.12, 0.996), 0.0, -0.1)
        for at, n in ((0.0, 81), (0.5, 79), (1.0, 77)):
            place(x, vibes(midi(n), 2.0, 0.16), at, 0.1)
        g = twang(midi(61), 1.8, 0.16)
        place(x, g, 1.5, -0.1)
        place(x, g * 0.3, 1.9, 0.4)
    return _motif(f, 3.2)


def giver_cat():
    """El Gato Siniestro: notas de celesta que bajan de lado (tonos enteros, algo traviesas),
    un pizzicato grave que se escabulle y un ronroneo suave debajo.
    The Sinister Cat: celesta notes slinking down sideways (whole tones, a bit mischievous), a
    low pizzicato sneaking off and a soft purr underneath."""
    def f(x):
        for at, n in ((0.0, 80), (0.22, 78), (0.44, 76), (0.66, 74), (1.1, 82)):
            place(x, vibes(midi(n), 1.6, 0.15), at, 0.2)
        for at, n in ((0.0, 44), (0.33, 46), (0.66, 48)):
            place(x, pluck(midi(n), 0.6, 0.22, 0.1, 0.99), at, -0.2)
        t = np.arange(int(SR * 1.6)) / SR
        purr = lp(noise(1.6), 300) * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * t)) * np.sin(np.pi * t / 1.6) * 0.12
        place(x, purr, 0.2, 0.0, human=False)
    return _motif(f, 2.4)


GIVERS = {"giver_cat": giver_cat, "giver_svinho": giver_svinho, "giver_stolk": giver_stolk, "giver_silly": giver_silly, "giver_doc": giver_doc,
          "giver_ad": giver_ad, "giver_pinche": giver_pinche, "giver_charo": giver_charo, "giver_magnus": giver_magnus,
          "giver_superk": giver_superk, "giver_lilkey": giver_lilkey, "giver_lynx": giver_lynx, "giver_luna": giver_luna}


def render(only: set, save) -> None:
    for name, (fn, peak) in MUSIC.items():
        if not only or name in only:
            save(name, fn(), peak, room=0)
    for name, (fn, peak, room) in SFX.items():
        if not only or name in only:
            save(name, fn(), peak, room)
    for name, (fn, peak) in THEMES.items():
        if not only or name in only:
            save(name, fn(), peak, room=0)
    for name, fn in GIVERS.items():
        if not only or name in only:
            save(name, fn(), 0.42, 0.3)


# --- Música mejorada del resto del juego / Improved music for the rest of the game -------------

def menu_theme() -> np.ndarray:
    """Menú: nana de arpa y kalimba en Re mayor, ahora con una segunda parte con cuerdas suaves y
    una contramelodía de caja de música.
    Menu: a harp and kalimba lullaby in D major, now with a second part with soft strings and a
    music-box countermelody."""
    beat = 60.0 / 66
    bar_len = beat * 4
    chords = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61],
              [43, 55, 59, 62], [45, 57, 61, 64], [47, 54, 59, 62], [45, 52, 57, 61]]
    mel_a = [(0, 0, 74, 2), (0, 2, 73, 1), (0, 3, 71, 1), (1, 0, 69, 3), (2, 0, 71, 2), (2, 2, 74, 2),
             (3, 0, 73, 4), (4, 0, 78, 2), (4, 2, 76, 1), (4, 3, 74, 1), (5, 0, 71, 3), (6, 0, 69, 2),
             (6, 2, 71, 1), (6, 3, 73, 1), (7, 0, 74, 4)]
    mel_b = [(0, 0, 79, 2), (0, 2, 78, 2), (1, 0, 76, 3), (1, 3, 73, 1), (2, 0, 74, 2), (2, 2, 78, 2),
             (3, 0, 76, 4), (4, 0, 74, 1), (4, 1, 76, 1), (4, 2, 78, 2), (5, 0, 81, 3), (6, 0, 78, 2), (6, 2, 76, 2), (7, 0, 74, 4)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 4] if i < 8 else chords[4 + i % 4]
            s = off + i * bar_len
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 2.0, 0.09, 1.2, 2.0, 1300), s, human=False)
            place(buf, pluck(midi(ch[0] - 12), 4.0, 0.3, 0.2, 0.998), s)
            A._arp(buf, ch, s, beat, 4, 0.06)
            if i >= 8:
                place(buf, saw_pad([midi(ch[1] + 12), midi(ch[2] + 12)], bar_len + 1.0, 0.05, 1.8, 1.5, 2400), s, 0.0, human=False)
        for bi, b, n, _ in mel_a:
            place(buf, bar(midi(n), 2.5, 0.22, "kalimba", 0.3), off + bi * bar_len + b * beat, 0.15)
        for bi, b, n, _ in mel_b:
            place(buf, bar(midi(n), 2.5, 0.2, "kalimba", 0.3), off + (bi + 8) * bar_len + b * beat, 0.15)
            place(buf, glock(midi(n + 12), 1.4, 0.05), off + (bi + 8) * bar_len + b * beat + beat * 0.5, -0.4)

    return loop_render(build, bar_len * bars, 0.35)


def dream_theme() -> np.ndarray:
    """Acto 1, el cuarto: lenta y un poco rara, con un acorde que se tuerce. Marimba, arpa, una
    caja de música lejana y escobillas muy suaves en la segunda parte.
    Act 1, the bedroom: slow and a little strange, with a chord that bends. Marimba, harp, a distant
    music box and very soft brushes in the second part."""
    beat = 60.0 / 58
    bar_len = beat * 4
    chords = [[50, 57, 62, 64], [47, 54, 59, 62], [46, 53, 58, 62], [45, 52, 57, 61]]
    mel_a = [(0, 0, 69), (0, 3, 67), (1, 0, 66), (2, 0, 65), (2, 2, 62), (3, 0, 64),
             (4, 0, 69), (4, 2, 71), (5, 0, 67), (6, 0, 65), (6, 3, 62), (7, 0, 61)]
    mel_b = [(0, 0, 74), (0, 2, 73), (1, 0, 71), (1, 2, 69), (2, 0, 70), (2, 2, 69), (3, 0, 67),
             (4, 0, 69), (4, 1, 71), (4, 2, 74), (5, 0, 73), (6, 0, 70), (6, 2, 67), (7, 0, 69)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 4]
            s = off + i * bar_len
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 2.4, 0.1, 2.0, 2.4, 1100), s, human=False)
            place(buf, pluck(midi(ch[0] - 12), 4.0, 0.3, 0.15, 0.998), s)
            for b, idx in ((0.5, 1), (1.5, 2), (2.5, 3), (3.5, 2)):
                place(buf, bar(midi(ch[idx] + 12), 1.6, 0.07, "marimba", 0.3), s + b * beat, -0.4 + 0.25 * idx)
            if i >= 8:
                for b in range(4):
                    place(buf, lp(breath(beat * 0.8, 1800, 6500, 0.03), 6000) * env_ar(int(beat * 0.8 * SR), 0.05, 0.4), s + b * beat, 0.3)
                place(buf, thump(60, 0.4, 0.1, 6.0), s, 0.0)
        for bi, b, n in mel_a:
            place(buf, pluck(midi(n), 3.0, 0.2, 0.45), off + bi * bar_len + b * beat, 0.1)
        for bi, b, n in mel_b:
            place(buf, glock(midi(n), 2.2, 0.1), off + (bi + 8) * bar_len + b * beat, 0.1)
            place(buf, pluck(midi(n - 12), 3.0, 0.12, 0.4), off + (bi + 8) * bar_len + b * beat, -0.2)

    return loop_render(build, bar_len * bars, 0.45, 1.6)


def astral_theme() -> np.ndarray:
    """Plano astral: acordes suspendidos que flotan, kalimba lejana, un coro de "aaah" muy suave y
    destellos de campanitas.
    Astral plane: floating suspended chords, a distant kalimba, a very soft "aaah" choir and
    glimmers of little bells."""
    beat = 60.0 / 52
    bar_len = beat * 4
    chords = [[43, 55, 62, 67, 69], [40, 52, 59, 64, 66], [36, 48, 55, 62, 64], [38, 50, 57, 62, 64]]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 4]
            s = off + i * bar_len
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 3.0, 0.11, 2.5, 3.0, 1200), s, human=False)
            place(buf, pluck(midi(ch[0]), 4.0, 0.22, 0.15, 0.998), s)
            for b, idx in ((1.0, 3), (2.5, 4), (3.25, 2)):
                place(buf, bar(midi(ch[idx] + 12), 2.5, 0.09, "kalimba", 0.2), s + b * beat, RNG.uniform(-0.6, 0.6))
            if i >= 8 and i % 2 == 0:
                place(buf, vowel(bar_len * 1.8, midi(ch[2]), midi(ch[2]), 0.05), s, -0.3, human=False)
                place(buf, vowel(bar_len * 1.8, midi(ch[3]), midi(ch[3]), 0.04), s + 0.3, 0.3, human=False)
            for k in range(3):
                place(buf, glock(midi(ch[1 + k] + 24), 2.0, 0.025), s + RNG.uniform(0, bar_len), RNG.uniform(-0.8, 0.8))

    return loop_render(build, bar_len * bars, 0.55, 1.8)


def boss_theme() -> np.ndarray:
    """Jefe del Acto 1: los muebles despiertan. Pulso de tambor de fieltro, bombo y caja, acordes
    de metal que avisan y marimba inquieta.
    Act 1 boss: the furniture wakes. A felt-drum pulse, kick and snare, warning brass chords and an
    uneasy marimba."""
    beat = 60.0 / 100
    bar_len = beat * 4
    roots = [38, 38, 34, 36, 38, 41, 34, 33]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            r = roots[i % 8]
            s = off + i * bar_len
            place(buf, saw_pad([midi(r + 12), midi(r + 15), midi(r + 19)], bar_len + 1.2, 0.09, 0.5, 1.2, 900), s, human=False)
            for b in range(4):
                place(buf, kick(0.35, 50, 7), s + b * beat, 0.0)
                place(buf, pluck(midi(r - 12 + 12), beat * 1.2, 0.22, 0.25, 0.99), s + b * beat)
            for b in (1, 3):
                place(buf, snare(0.16), s + b * beat, 0.1)
            for k in range(8):
                place(buf, hat(0.03), s + k * beat / 2 + beat / 4, 0.4)
            for b in (0.5, 1.5, 2.75, 3.5):
                place(buf, bar(midi(r + 24 + (3 if (i + int(b)) % 2 else 0)), 0.9, 0.11, "marimba", 0.5), s + b * beat,
                      -0.5 if b < 2 else 0.5)
            if i % 4 == 0:
                place(buf, brass([midi(r + 12), midi(r + 15), midi(r + 18)], beat * 1.5, 0.1, 0.1, 0.4, 2000), s, -0.2)
        for k, n in enumerate([62, 61, 58, 57, 62, 65, 64, 61, 62, 65, 69, 68, 65, 62, 61, 57]):
            place(buf, pluck(midi(n), 3.0, 0.15, 0.4), off + k * bar_len + beat * 0.5, 0.2)

    return loop_render(build, bar_len * bars, 0.3)


def school_theme() -> np.ndarray:
    """Acto 3, el pasillo del cole: un xilófono y una flauta dulce de clase de música, un piano de
    juguete, palmadas y el din-don del timbre... pero el acorde se tuerce, como si el pasillo no
    acabara nunca.
    Act 3, the school hallway: a xylophone and a music-class recorder, a toy piano, claps and the
    ding-dong of the bell... but the chord bends, as if the hallway never ended."""
    beat = 60.0 / 104
    bar_len = beat * 4
    chords = [[43, 59, 62, 67], [40, 59, 64, 67], [36, 60, 64, 67], [38, 57, 62, 66],
              [43, 59, 62, 67], [39, 58, 63, 67], [36, 60, 63, 67], [38, 57, 62, 66]]
    melody = [(0, 0, 74), (0, 1, 71), (0, 2, 67), (0, 3, 71), (1, 0, 72), (1, 2, 76), (2, 0, 74), (2, 1, 72), (2, 2, 71),
              (3, 0, 69), (4, 0, 74), (4, 1, 79), (4, 2, 78), (5, 0, 75), (5, 2, 70), (6, 0, 72), (6, 1, 70), (6, 2, 67), (7, 0, 69)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 1.0, 0.05, 0.6, 1.0, 1300), s, human=False)
            for b in range(4):
                place(buf, pluck(midi(ch[0] - 12 + (7 if b % 2 else 0)), beat * 0.9, 0.22, 0.3, 0.99), s + b * beat)
            for k in range(8):
                n = ch[1 + k % 3] + 12
                place(buf, bar(midi(n), 0.35, 0.05, "marimba", 0.8), s + k * beat / 2, -0.35 + 0.1 * (k % 4))
            place(buf, rim(0.07), s + beat, 0.3)
            place(buf, rim(0.07), s + 3 * beat, 0.3)
            if i >= 8:
                place(buf, clap(0.08), s + 3 * beat, -0.2)
                place(buf, kick(0.18, 60, 10), s, 0.0)
                place(buf, kick(0.14, 60, 10), s + 2 * beat, 0.0)
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n in melody:
                if second:
                    place(buf, glock(midi(n + 12), 1.0, 0.07), base + bi * bar_len + b * beat, 0.3)
                place(buf, whistle(midi(n), beat * 0.95, 0.12, 4.5), base + bi * bar_len + b * beat, -0.05)
        # El timbre al final de la vuelta / The bell at the end of the loop
        for k, n in enumerate([79, 76, 72, 79]):
            place(buf, glock(midi(n), 1.8, 0.07), off + 15 * bar_len + k * beat * 0.5, 0.0, human=False)

    return loop_render(build, bar_len * bars, 0.3)


def ufo_theme() -> np.ndarray:
    """El Ovni: ciencia ficción de los 50. Un theremin que se desliza, arpegios burbujeantes,
    pulso de bombo, acordes misteriosos y pitidos de radar.
    The UFO: 1950s sci-fi. A gliding theremin, bubbly arpeggios, a kick pulse, mysterious chords
    and radar blips."""
    beat = 60.0 / 112
    bar_len = beat * 4
    roots = [40, 40, 36, 38, 40, 43, 36, 35]
    melody = [(0, 0, 76, 2), (0, 2, 79, 2), (1, 0, 78, 3), (1, 3, 75, 1), (2, 0, 72, 2), (2, 2, 76, 2), (3, 0, 74, 4),
              (4, 0, 76, 1), (4, 1, 83, 3), (5, 0, 82, 2), (5, 2, 79, 2), (6, 0, 77, 2), (6, 2, 72, 2), (7, 0, 71, 4)]
    bars = 16

    def theremin(n0, n1, dur, amp):
        t = t_axis(dur)
        k = np.clip(t / 0.18, 0, 1)
        f = midi(n0) * (2 ** ((n1 - n0) / 12 * k)) * (1 + 0.012 * np.sin(2 * np.pi * 6.0 * t))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ar(len(t), 0.06, 0.25) * amp

    def build(buf, off):
        for i in range(bars):
            r = roots[i % 8]
            s = off + i * bar_len
            place(buf, saw_pad([midi(r + 12), midi(r + 15), midi(r + 19), midi(r + 22)], bar_len + 1.0, 0.06, 0.8, 1.0, 1100), s, human=False)
            for b in range(4):
                place(buf, kick(0.3, 50, 8), s + b * beat, 0.0)
            for k in range(16):
                n = r + 24 + [0, 7, 12, 15, 19, 15, 12, 7][k % 8]
                place(buf, pulse(midi(n), beat / 4, 0.03, 0.5, 18, 2500), s + k * beat / 4, -0.5 + (k % 8) * 0.12, human=False)
            place(buf, np.sin(2 * np.pi * 2200 * t_axis(0.06)) * np.exp(-t_axis(0.06) * 40) * 0.03, s + 2.5 * beat, 0.6, human=False)
            for b in (1, 3):
                place(buf, snare(0.1, 0.18), s + b * beat, 0.1)
        prev = 76
        for second in (False, True):
            base = off + (8 * bar_len if second else 0.0)
            for bi, b, n, d in melody:
                place(buf, theremin(prev, n + (12 if second else 0), beat * d, 0.13), base + bi * bar_len + b * beat, 0.1, human=False)
                prev = n + (12 if second else 0)

    return loop_render(build, bar_len * bars, 0.35, 1.6)


def city_theme() -> np.ndarray:
    """Acto 4, la Metrópolis: paseo por una ciudad grande, alegre y con prisa. Bajo que camina,
    arpa a contratiempo, marimba, una kalimba que canta y ahora una batería suave y metales.
    Act 4, the Metropolis: a stroll through a big city, cheerful and busy. Walking bass, offbeat
    harp, marimba, a singing kalimba and now a soft drum kit and brass."""
    beat = 60.0 / 104
    bar_len = beat * 4
    chords = [[43, 55, 59, 62], [40, 55, 59, 64], [36, 55, 60, 64], [38, 54, 57, 62],
              [43, 55, 59, 62], [40, 55, 59, 64], [36, 52, 55, 60], [38, 54, 57, 62]]
    melody = [(0, 0, 74), (0, 1, 76), (0, 1.5, 74), (0, 2, 71), (1, 0, 72), (1, 1.5, 71), (1, 2, 67),
              (2, 0, 69), (2, 1, 71), (2, 2, 72), (3, 0, 74), (3, 2, 69), (4, 0, 79), (4, 1, 78), (4, 1.5, 76),
              (4, 2, 74), (5, 0, 76), (5, 2, 71), (6, 0, 72), (6, 1, 74), (6, 2, 76), (7, 0, 74)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 8]
            s = off + i * bar_len
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 1.2, 0.05, 0.6, 1.2, 1200), s, human=False)
            for b in range(4):
                n = ch[0] - 12 + [0, 7, 12, 7][b]
                place(buf, pluck(midi(n), beat * 1.1, 0.22, 0.25, 0.99), s + b * beat)
                place(buf, kick(0.22, 60, 9), s + b * beat if b % 2 == 0 else s + b * beat + beat * 0.5, 0.0)
            for b in (1, 3):
                place(buf, snare(0.12, 0.18), s + b * beat, 0.1)
            for k in range(8):
                place(buf, hat(0.035 if k % 2 else 0.05), s + k * beat / 2, 0.4)
            for b in (0.5, 1.5, 2.5, 3.5):
                for k, n in enumerate(ch[1:]):
                    place(buf, pluck(midi(n + 12), 0.6, 0.03, 0.4), s + b * beat + k * 0.01, -0.4 + k * 0.4)
            for k in range(8):
                n = ch[1 + k % 3] + 12
                place(buf, bar(midi(n), 0.4, 0.04, "marimba", 0.5), s + k * beat / 2, 0.4 - 0.1 * k)
        for bi, b, n in melody:
            place(buf, bar(midi(n), 1.4, 0.15, "kalimba", 0.4), off + bi * bar_len + b * beat, 0.05)
            place(buf, brass([midi(n)], beat * 0.7, 0.08, 0.04, 0.15, 2600), off + (bi + 8) * bar_len + b * beat, 0.1)
            place(buf, bar(midi(n + 12), 1.0, 0.05, "kalimba", 0.4), off + (bi + 8) * bar_len + b * beat, -0.3)

    return loop_render(build, bar_len * bars, 0.28)


def credits_theme() -> np.ndarray:
    """Créditos: la nana del menú convertida en caja de música, más lenta y con el bajo de arpa
    respirando; en la segunda mitad la contramelodía la canta una kalimba, como si Kroker se
    despertara tarareándola.
    Credits: the menu lullaby turned into a music box, slower and with a breathing harp bass; in the
    second half a kalimba sings the countermelody, as if Kroker woke up humming it."""
    beat = 60.0 / 56
    bar_len = beat * 4
    chords = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61],
              [43, 55, 59, 62], [45, 57, 61, 64], [47, 54, 59, 62], [45, 52, 57, 62]]
    mel_a = [(0, 0, 74), (0, 2, 73), (0, 3, 71), (1, 0, 69), (2, 0, 71), (2, 2, 74),
             (3, 0, 73), (4, 0, 78), (4, 2, 76), (4, 3, 74), (5, 0, 71), (6, 0, 69),
             (6, 2, 71), (6, 3, 73), (7, 0, 74)]
    mel_b = [(0, 0, 79), (0, 2, 78), (1, 0, 76), (1, 3, 73), (2, 0, 74), (2, 2, 78),
             (3, 0, 76), (4, 0, 74), (4, 1, 76), (4, 2, 78), (5, 0, 81), (6, 0, 78), (6, 2, 76), (7, 0, 74)]
    bars = 16

    def build(buf, off):
        for i in range(bars):
            ch = chords[i % 4] if i < 8 else chords[4 + i % 4]
            s = off + i * bar_len
            place(buf, saw_pad([midi(n) for n in ch[1:]], bar_len + 2.4, 0.07, 2.2, 2.4, 1100), s, human=False)
            place(buf, pluck(midi(ch[0] - 12), 5.0, 0.26, 0.15, 0.998), s)
            place(buf, pluck(midi(ch[0] - 5), 3.0, 0.12, 0.25, 0.997), s + beat * 2, 0.2)
            # Arpa que sube despacio / A slowly rising harp
            for k, idx in enumerate((1, 2, 3, 2)):
                place(buf, pluck(midi(ch[idx]), 2.2, 0.07, 0.35, 0.996), s + k * beat + beat * 0.5, -0.3 + 0.2 * k)
        for bi, b, n in mel_a:
            t = off + bi * bar_len + b * beat
            place(buf, glock(midi(n + 12), 2.2, 0.11), t, 0.1)
            place(buf, glock(midi(n + 12), 1.2, 0.03), t + beat * 0.75, -0.5)   # eco / echo
        for bi, b, n in mel_a:
            place(buf, glock(midi(n + 12), 2.2, 0.08), off + (bi + 8) * bar_len + b * beat, 0.2)
        for bi, b, n in mel_b:
            place(buf, bar(midi(n - 12), 2.8, 0.17, "kalimba", 0.3), off + (bi + 8) * bar_len + b * beat, -0.2)

    return loop_render(build, bar_len * bars, 0.35)


MUSIC = {"music_menu": (menu_theme, 0.55), "music_dream1": (dream_theme, 0.55), "music_astral": (astral_theme, 0.55),
         "music_boss": (boss_theme, 0.55), "music_school": (school_theme, 0.55), "music_ufo": (ufo_theme, 0.55),
         "music_city": (city_theme, 0.55), "music_credits": (credits_theme, 0.5)}


# --- Efectos mejorados / Improved sound effects ------------------------------------------

def sfx_hit():
    """Golpe con cuerpo: madera, un golpe sordo y un chasquido / A hit with body: wood, a thud and a snap."""
    return mix(bar(RNG.uniform(260, 320), 0.3, 0.45, "wood", 0.7), thump(110, 0.18, 0.35, 14),
               hp(noise(0.04), 2500) * np.exp(-t_axis(0.04) * 90) * 0.25)


def sfx_swing():
    """Zumbido de aire que pasa de un lado a otro / A swish of air passing from one side to the other."""
    x = A.sweep_noise(0.24, 300, 1800, 2.2, 0.5)
    n = len(x)
    pan = np.linspace(-0.6, 0.6, n)
    a = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], axis=1) * 1.3


def sfx_hurt():
    """Golpe que duele, un "uf" y un pequeño crujido / A painful thump, an "oof" and a little crunch."""
    return mix(thump(85, 0.35, 0.65, 10), vowel(0.28, 280, 190, 0.32), bp(noise(0.08), 800, 3000) * np.exp(-t_axis(0.08) * 50) * 0.2)


def sfx_pickup():
    """Trozo de estrella: arpegio de campanitas con un destello / Star shard: a bell arpeggio with a sparkle."""
    x = np.zeros((int(SR * 1.6), 2))
    for i, n in enumerate([74, 78, 81, 86]):
        place(x, glock(midi(n), 1.2, 0.22), i * 0.045, -0.4 + i * 0.27, human=False)
    place(x, hp(noise(0.2), 8000) * np.exp(-t_axis(0.2) * 20) * 0.08, 0.15, 0.3, human=False)
    return x


def sfx_hover():
    """Pasar por un botón: un toque de kalimba grave, corto y apagado (nada de agudos que piquen)
    Hovering a button: a low, short, muffled kalimba touch (no piercing highs)."""
    return lp(bar(midi(62), 0.25, 0.3, "kalimba", 0.1), 1800)


def sfx_click():
    """Pulsar: dos notas de kalimba graves y suaves, sin brillo / Pressing: two low, soft kalimba notes, no shine."""
    return lp(mix(bar(midi(62), 0.35, 0.3, "kalimba", 0.15), np.pad(bar(midi(69), 0.35, 0.22, "kalimba", 0.15), (int(SR * 0.05), 0))), 2200)


def sfx_foox_die():
    """Un fantasma que se deshace: campanitas que bajan y un soplo / A ghost dissolving: falling bells and a puff."""
    x = np.zeros((int(SR * 1.4), 2))
    for i, n in enumerate([81, 76, 72, 69]):
        place(x, glock(midi(n), 1.0, 0.18), i * 0.06, 0.3 - i * 0.2, human=False)
    return mix(x, A.sweep_noise(0.6, 1200, 300, 2.0, 0.2))


def sfx_win():
    """Sueño superado: arpa que sube, metales y campanas / Dream cleared: a rising harp, brass and bells."""
    x = np.zeros((int(SR * 4.0), 2))
    for i, n in enumerate([62, 66, 69, 73, 74, 78, 81]):
        place(x, pluck(midi(n), 2.8, 0.22, 0.5), i * 0.1, -0.6 + i * 0.2, human=False)
    place(x, brass([midi(62), midi(66), midi(69), midi(74)], 2.4, 0.12, 0.2, 1.2, 2600), 0.6, 0.0, human=False)
    for i, n in enumerate([86, 90, 93]):
        place(x, glock(midi(n), 2.0, 0.08), 0.7 + i * 0.08, 0.4, human=False)
    place(x, saw_pad([midi(n) for n in (50, 57, 62, 66)], 3.8, 0.1, 0.3, 2.0, 1500), 0, human=False)
    return x


def sfx_lose():
    x = np.zeros((int(SR * 4.0), 2))
    for i, n in enumerate([74, 70, 69, 65, 62]):
        place(x, pluck(midi(n), 2.8, 0.22, 0.35), i * 0.28, 0.5 - i * 0.25, human=False)
    place(x, saw_pad([midi(n) for n in (50, 53, 57, 62)], 3.8, 0.11, 0.5, 2.2, 900), 0.1, human=False)
    place(x, brass([midi(50), midi(53)], 2.5, 0.07, 0.4, 1.4, 1200, True), 1.0, 0.0, human=False)
    return x


def sfx_chime():
    return mix(glock(midi(86), 1.4, 0.3), np.pad(glock(midi(93), 1.4, 0.22), (int(SR * 0.08), 0)), bar(midi(74), 1.2, 0.15, "kalimba", 0.3))


def sfx_parry():
    """Parry: un chasquido seco y claro, un golpe grave que se nota en el pecho y un brillo de dos
    notas que sube, como en las pelis cuando el héroe chasca los dedos.
    Parry: a crisp, dry snap, a low thump you feel in your chest and a rising two-note shimmer,
    like in films when the hero snaps his fingers."""
    t = t_axis(0.09)
    snap = (bp(noise(0.09), 2200, 7000) * np.exp(-t * 70) * 0.9 + np.sin(2 * np.pi * 1300 * t) * np.exp(-t * 55) * 0.25)
    whomp = thump(70, 0.35, 0.45, 9)
    x = mix(np.pad(snap, (int(SR * 0.02), 0)), np.pad(whomp, (int(SR * 0.02), 0)),
            np.pad(glock(midi(91), 1.0, 0.18), (int(SR * 0.05), 0)), np.pad(glock(midi(98), 1.0, 0.14), (int(SR * 0.12), 0)))
    return x


def sfx_hit_b():
    """Variante del golpe: más grave y blanda, como contra tela / Hit variant: lower and softer, like into cloth."""
    return mix(bar(RNG.uniform(200, 240), 0.26, 0.4, "wood", 0.5), thump(90, 0.2, 0.42, 12),
               lp(noise(0.06), 1800) * np.exp(-t_axis(0.06) * 60) * 0.3)


def sfx_hit_c():
    """Variante del golpe: más seca y aguda, con un chasquido / Hit variant: drier and higher, with a snap."""
    return mix(bar(RNG.uniform(340, 400), 0.22, 0.4, "wood", 0.85), thump(130, 0.14, 0.3, 16),
               hp(noise(0.03), 3200) * np.exp(-t_axis(0.03) * 110) * 0.3)


def sfx_swing_b():
    """Variante del zumbido, al revés y un poco más corta / Swish variant, the other way round and a bit shorter."""
    x = sfx_swing()
    x = x[::-1].copy() if x.ndim == 1 else x[::-1, ::-1].copy()
    n = len(x)
    k = int(n * 0.85)
    return x[n - k:] * np.linspace(0.4, 1.0, k)[:, None] if x.ndim == 2 else x[n - k:] * np.linspace(0.4, 1.0, k)


SFX = {"hit": (sfx_hit, 0.4, 0.1), "hit_b": (sfx_hit_b, 0.4, 0.1), "hit_c": (sfx_hit_c, 0.38, 0.1), "swing_b": (sfx_swing_b, 0.42, 0.1), "parry": (sfx_parry, 0.42, 0.25), "swing": (sfx_swing, 0.42, 0.1), "hurt": (sfx_hurt, 0.52, 0.12),
       "pickup": (sfx_pickup, 0.4, 0.3), "ui_hover": (sfx_hover, 0.16, 0.1), "ui_click": (sfx_click, 0.24, 0.1),
       "foox_die": (sfx_foox_die, 0.38, 0.3), "win": (sfx_win, 0.5, 0.35), "lose": (sfx_lose, 0.5, 0.35),
       "chime": (sfx_chime, 0.35, 0.25)}


def sfx_pin():
    """Muñeco vudú: un pinchazo suave, un "tic" agudo con un eco grave / Voodoo doll: a soft prick, a high tick with a low echo"""
    t = t_axis(0.06)
    tick = bp(noise(0.06), 3000, 8000) * np.exp(-t * 90) * 0.5
    return mix(tick, np.pad(bar(midi(55), 0.6, 0.18, "kalimba", 0.3), (int(SR * 0.02), 0)), np.pad(glock(midi(82), 0.6, 0.08), (int(SR * 0.03), 0)))


def sfx_whistle():
    """Silbato de árbitro, flojito y corto (con su trino) / Referee's whistle, soft and short (with its trill)"""
    t = t_axis(0.42)
    f = 2300 + 120 * np.sin(2 * np.pi * 28 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1.0, t / 0.02) * np.minimum(1.0, (0.42 - t) / 0.08)
    return lp(np.sin(ph) * env * 0.22 + bp(noise(0.42), 2000, 3000) * env * 0.05, 5000)


def sfx_freeze():
    """Congelar: cristalitos que tintinean y un soplo frío / Freeze: little tinkling crystals and a cold whoosh"""
    x = lp(sweep_noise(0.7, 4000, 1500, 3.0, 0.18), 6000)
    for i, n in enumerate([96, 91, 99, 94]):
        x = mix(x, np.pad(glock(midi(n), 0.9, 0.09), (int(SR * (0.04 + i * 0.07)), 0)))
    return x


def sfx_splash():
    """Globo de agua: un "plof" blandito y unas gotas / Water balloon: a soft "plop" and a few drops"""
    plop = thump(160, 0.18, 0.35, 14)
    wet = lp(sweep_noise(0.35, 2500, 600, 2.0, 0.3), 3500)
    drops = mix(*[np.pad(bar(midi(n), 0.25, 0.06, "kalimba", 0.6), (int(SR * at), 0)) for n, at in ((88, 0.12), (93, 0.2), (86, 0.27))])
    return mix(plop, wet, drops)


def sfx_music_box():
    """Caja de música: una nana de cinco notas, muy suave / Music box: a five-note lullaby, very soft"""
    x = np.zeros(int(SR * 2.4))
    for i, n in enumerate([79, 84, 83, 79, 76]):
        g = glock(midi(n), 1.4, 0.16)
        at = int(SR * i * 0.32)
        end = min(len(x), at + len(g))
        x[at:end] += g[:end - at]
    return lp(x, 6000)


def sfx_hole_fall():
    """Caída por un agujero del sueño: un glissando de kalimba que baja, un soplo que se aleja y,
    muy lejos, un "plof" blando / Falling down a dream hole: a falling kalimba glissando, a receding
    breath and, far away, a soft "plop"."""
    x = np.zeros((int(SR * 1.6), 2))
    for i, n in enumerate([79, 76, 72, 69, 67, 64]):
        place(x, bar(midi(n), 0.5, 0.2 - i * 0.022, "kalimba", 0.3), i * 0.05, 0.35 - i * 0.12, human=False)
    air = A.sweep_noise(0.7, 1400, 220, 2.2, 0.18)
    plop = lp(thump(70, 0.3, 0.22, 8), 900)
    out = mix(x, np.pad(air, (int(SR * 0.05), 0)))
    place(out, plop, 0.62, 0.0, human=False)
    return out


def sfx_steam_shot():
    """Torreta de vapor: un "pfsss" corto y un perno que suena a latón / Steam turret: a short "pfsss" and a brassy bolt."""
    t = t_axis(0.22)
    hiss = bp(noise(0.22), 1800, 6500) * np.exp(-t * 16) * 0.3
    return mix(hiss, thump(140, 0.14, 0.3, 16), np.pad(glock(midi(72), 0.5, 0.14), (int(SR * 0.015), 0)))


def sfx_wrench():
    """Llave inglesa contra la madera: un toc de madera y un tintineo metálico / Wrench on wood: a wooden knock and a metal clink."""
    return mix(bar(RNG.uniform(330, 380), 0.25, 0.35, "wood", 0.6), np.pad(glock(midi(88), 0.35, 0.07), (int(SR * 0.01), 0)))


def sfx_paper():
    """Papel que se arruga y se deshace (Gólem) / Paper crumpling and falling apart (Golem)."""
    x = np.zeros(int(SR * 0.7))
    for k in range(9):
        at = int(SR * (k * 0.06 + RNG.uniform(0, 0.03)))
        d = RNG.uniform(0.03, 0.07)
        burst = bp(noise(d), 1500, 7000) * np.exp(-t_axis(d) * 60) * RNG.uniform(0.2, 0.4) * (1.0 - k / 12)
        x[at:at + len(burst)] += burst[:len(x) - at]
    return mix(x, lp(thump(120, 0.25, 0.2, 10), 1200))


def sfx_wood_clack():
    """Marioneta que se desarma: maderitas que caen en cascada / Puppet falling apart: little bits of wood tumbling down."""
    x = np.zeros((int(SR * 1.0), 2))
    for i in range(6):
        place(x, bar(RNG.uniform(380, 620) * (1.0 - i * 0.06), 0.25, 0.3 - i * 0.03, "wood", 0.7), i * 0.07 + RNG.uniform(0, 0.02), RNG.uniform(-0.5, 0.5), human=False)
    return x


def sfx_rubber():
    """Tirachinas que se rompe: goma que se suelta y un "boing" grave / Slingshot snapping: rubber letting go and a low "boing"."""
    t = t_axis(0.5)
    f = 220 * np.exp(-t * 3.0)
    boing = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * 0.3
    return mix(lp(boing, 1500), lp(bp(noise(0.05), 1200, 4000), 4500) * np.exp(-t_axis(0.05) * 70) * 0.1)


def sfx_zap_down():
    """Cyberpunk que se apaga: una nota eléctrica que baja y chisporrotea / Cyberpunk powering down: a falling electric note with crackles."""
    t = t_axis(0.6)
    f = 660 * np.exp(-t * 2.5)
    tone = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 5) * 0.08
    crack = bp(noise(0.6), 2500, 8000) * (RNG.random(len(t)) < 0.004) * 0.8
    return mix(lp(tone, 2500), lp(crack, 7000), A.sweep_noise(0.4, 2000, 400, 2.0, 0.1))


SFX.update({"pin": (sfx_pin, 0.3, 0.15), "whistle": (sfx_whistle, 0.28, 0.1), "freeze": (sfx_freeze, 0.32, 0.3),
            "splash": (sfx_splash, 0.34, 0.15), "music_box": (sfx_music_box, 0.3, 0.4),
            "hole_fall": (sfx_hole_fall, 0.32, 0.35), "steam_shot": (sfx_steam_shot, 0.3, 0.12), "wrench": (sfx_wrench, 0.3, 0.1),
            "paper": (sfx_paper, 0.32, 0.15), "wood_clack": (sfx_wood_clack, 0.32, 0.15), "rubber": (sfx_rubber, 0.3, 0.1),
            "zap_down": (sfx_zap_down, 0.26, 0.15)})

def sfx_druid_shift():
    """Collar de druida que cambia de forma: un remolino de hojas y dos notas de flauta de madera que suben
    Druid collar shifting form: a swirl of leaves and two rising wooden-flute notes."""
    leaves = A.sweep_noise(0.45, 900, 3200, 1.5, 0.07)
    flute = np.zeros(int(SR * 0.6))
    for k, m in enumerate((67, 74)):
        d = 0.32
        t = t_axis(d)
        n = (np.sin(2 * np.pi * midi(m) * t) + 0.25 * np.sin(4 * np.pi * midi(m) * t)) * np.minimum(1.0, t * 30) * np.exp(-t * 7) * 0.11
        at = int(SR * k * 0.12)
        flute[at:at + len(n)] += n[:len(flute) - at]
    return mix(lp(flute, 3000), lp(leaves, 3500))


def sfx_bear_swipe():
    """Zarpazo de oso: un golpe sordo y peludo con un soplo grave / Bear swipe: a dull furry thump with a low whoosh."""
    return mix(lp(thump(95, 0.22, 0.28, 14), 900), A.sweep_noise(0.18, 1400, 400, 3.0, 0.08))


def sfx_claw():
    """Zarpazo de pantera: dos rasguños cortos y suaves / Panther claw: two short soft scratches."""
    x = np.zeros(int(SR * 0.2))
    for k in range(2):
        d = 0.05
        b = bp(noise(d), 2200, 6000) * np.exp(-t_axis(d) * 55) * 0.12
        at = int(SR * k * 0.045)
        x[at:at + len(b)] += b
    return lp(x, 6500)


def sfx_peck():
    """Picotazo de buitre: un toc seco de madera hueca / Vulture peck: a dry hollow wooden tock."""
    return bar(RNG.uniform(700, 820), 0.12, 0.28, "wood", 0.5)


def sfx_roar():
    """Rugido de oso, suave: un gruñido grave que sube y baja, con aire / Soft bear roar: a low growl rising and falling, breathy."""
    t = t_axis(0.8)
    f = 70 + 40 * np.sin(np.pi * t / 0.8)
    env = np.sin(np.pi * np.minimum(1.0, t / 0.8)) ** 1.5
    growl = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1.0 + 0.5 * np.sin(2 * np.pi * 28 * t)) * env * 0.16
    breath = lp(bp(noise(0.8), 200, 1400), 1600) * env * 0.08
    return mix(lp(growl, 700), breath)


def sfx_flap():
    """Aleteo de buitre: tres batidas de aire / Vulture wingbeat: three gusts of air."""
    x = np.zeros(int(SR * 0.5))
    for k in range(3):
        d = 0.09
        b = lp(bp(noise(d), 300, 1800), 2000) * np.sin(np.pi * t_axis(d) / d) * (0.14 - k * 0.03)
        at = int(SR * k * 0.13)
        x[at:at + len(b)] += b
    return x


SFX.update({"roar": (sfx_roar, 0.3, 0.1), "flap": (sfx_flap, 0.28, 0.12)})

SFX.update({"druid_shift": (sfx_druid_shift, 0.3, 0.1), "bear_swipe": (sfx_bear_swipe, 0.3, 0.12),
            "claw": (sfx_claw, 0.28, 0.15), "peck": (sfx_peck, 0.28, 0.12)})


def sfx_step():
    """Pisada de zapatilla: un roce mullido y un golpecito sordo, muy bajito
    Slipper footstep: a soft scuff and a dull little tap, very quiet."""
    d = 0.09
    scuff = lp(bp(noise(d), 500, 2600), 3000) * np.exp(-t_axis(d) * 45) * 0.12
    return mix(scuff, thump(RNG.uniform(120, 150), 0.08, 0.12, 18))


def sfx_step_heavy():
    """Pisada de oso: una zarpa grande y blanda contra el suelo / Bear footstep: a big soft paw on the floor."""
    d = 0.16
    pad = lp(bp(noise(d), 120, 900), 1000) * np.exp(-t_axis(d) * 28) * 0.18
    return mix(pad, thump(RNG.uniform(60, 72), 0.22, 0.3, 9))


def sfx_cat_vanish():
    """El Gato se desvanece: tres notas de celesta en tonos enteros que bajan y un soplo con risita
    The Cat fades out: three whole-tone celesta notes falling and a breathy giggle."""
    x = np.zeros((int(SR * 1.3), 2))
    for i, n in enumerate([88, 86, 84]):
        place(x, glock(midi(n), 0.9, 0.09 - i * 0.02), i * 0.07, 0.4 - i * 0.4, human=False)
    giggle = np.zeros(int(SR * 0.4))
    for k in range(3):
        g = vowel(0.06, 520 - k * 30, 480 - k * 30, 0.05)
        at = int(SR * (0.12 + k * 0.08))
        giggle[at:at + len(g)] += g[: len(giggle) - at]
    place(x, lp(giggle, 2500), 0.05, 0.2, human=False)
    return x


SFX.update({"step": (sfx_step, 0.2, 0.05), "step_heavy": (sfx_step_heavy, 0.25, 0.05),
            "cat_vanish": (sfx_cat_vanish, 0.4, 0.15)})


def sfx_alarm_tick():
    """Tic-tac de despertador: dos clics de madera, el segundo un pelín más grave
    An alarm clock's tick-tock: two wooden clicks, the second a touch lower."""
    x = np.zeros(int(SR * 0.4))
    for i, f in enumerate((2400, 1900)):
        c = bar(f, 0.06, 0.25, "wood", 0.9)
        at = int(SR * i * 0.18)
        x[at:at + len(c)] += c[: len(x) - at]
    return lp(x, 4000)


def sfx_alarm_ring():
    """El despertador suena: un martillito que golpea dos campanas muy deprisa (redondo, sin chirriar)
    The alarm rings: a little hammer striking two bells very fast (round, not shrill)."""
    d = 1.3
    x = np.zeros(int(SR * (d + 0.8)))
    k = 0
    tt = 0.0
    while tt < d:
        f = midi(88) if k % 2 == 0 else midi(91)
        b = glock(f, 0.5, 0.11 * (1.0 - 0.35 * tt / d))
        at = int(SR * tt)
        x[at:at + len(b)] += b[: len(x) - at]
        tt += 0.045
        k += 1
    return lp(x, 5200)


def sfx_exam_stamp():
    """El examen te marca: golpe de sello de goma y un roce de papel / The exam marks you: a rubber stamp thunk and a paper rustle."""
    return mix(thump(150, 0.18, 0.45, 16), lp(bp(noise(0.25), 1500, 6000), 6000) * np.exp(-t_axis(0.25) * 14) * 0.12,
               np.pad(bar(midi(57), 0.3, 0.16, "wood", 0.4), (int(SR * 0.02), 0)))


def sfx_sheep_baa():
    """Un «beee» de oveja soñolienta / A sleepy sheep's "baa"."""
    d = 0.55
    t = t_axis(d)
    v = vowel(d, 340, 300, 0.4) * (1.0 + 0.35 * np.sin(2 * np.pi * 9.0 * t))
    return lp(v, 3000)


def sfx_stampede():
    """La estampida se acerca: un retumbar de pezuñas blandas que crece / The stampede approaches: a growing rumble of soft hooves."""
    d = 2.2
    x = np.zeros(int(SR * d))
    tt = 0.0
    while tt < d - 0.2:
        h = thump(RNG.uniform(70, 110), 0.12, 0.12 + 0.25 * tt / d, 20)
        at = int(SR * tt)
        x[at:at + len(h)] += h[: len(x) - at]
        tt += RNG.uniform(0.05, 0.11)
    rumble = lp(noise(d), 180) * np.linspace(0.1, 0.5, int(SR * d))
    return lp(x + rumble, 1200)


def sfx_yoyo_throw():
    """El yoyó sale zumbando por la cuerda / The yo-yo whirs out along its string."""
    d = 0.3
    t = t_axis(d)
    whirr = np.sin(2 * np.pi * np.cumsum(260 + 520 * t / d) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * t))
    return lp(whirr * np.exp(-t * 4) * 0.22 + A.sweep_noise(d, 600, 2200, 3.0, 0.12), 3500)


def sfx_yoyo_catch():
    """El yoyó vuelve a la mano: un clac de plástico suave / The yo-yo snaps back into the hand: a soft plastic clack."""
    return mix(bar(1500, 0.08, 0.3, "wood", 0.8), thump(200, 0.08, 0.2, 25))


SFX.update({"alarm_tick": (sfx_alarm_tick, 0.15, 0.05), "alarm_ring": (sfx_alarm_ring, 0.3, 0.1),
            "exam_stamp": (sfx_exam_stamp, 0.2, 0.05), "sheep_baa": (sfx_sheep_baa, 0.25, 0.1),
            "stampede": (sfx_stampede, 0.3, 0.1), "yoyo_throw": (sfx_yoyo_throw, 0.15, 0.05),
            "yoyo_catch": (sfx_yoyo_catch, 0.15, 0.05)})


def sfx_mosquito_buzz():
    """Un mosquito pasa junto a la oreja: zumbido fino que sube y baja de volumen (suave, sin pitar)
    A mosquito passes by your ear: a thin whine swelling and fading (soft, not piercing)."""
    d = 0.9
    t = t_axis(d)
    f = 520 + 40 * np.sin(2 * np.pi * 7.0 * t) + 60 * t
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 6))
    env = np.sin(np.pi * t / d) ** 2
    return lp(x * env * (0.7 + 0.3 * np.sin(2 * np.pi * 31 * t)), 2600) * 0.12


def sfx_foox_yip():
    """Un Foox da un gañido fantasma: una vocal aguda que sube y se apaga con eco / A Foox gives a ghostly yip: a high vowel rising and fading."""
    d = 0.32
    v = vowel(d, 700, 980, 0.3)
    return lp(v, 4000)


SFX.update({"mosquito_buzz": (sfx_mosquito_buzz, 0.2, 0.05), "foox_yip": (sfx_foox_yip, 0.45, 0.2)})


def sfx_heartbeat():
    """Latido con poca vida: «pum-pum» grave y blando, de fieltro / Low-health heartbeat: a soft, low felt "lub-dub"."""
    x = np.zeros(int(SR * 0.6))
    for at, f, a in ((0.0, 58, 0.55), (0.17, 52, 0.4)):
        h = thump(f, 0.25, a, 11)
        i = int(SR * at)
        x[i:i + len(h)] += h[: len(x) - i]
    return lp(x, 400)


SFX.update({"heartbeat": (sfx_heartbeat, 0.1, 0.05)})


def sfx_sheep_count():
    """Antes de la estampida: una nana de caja de música que cuenta ovejas (una, dos, tres...) y
    acelera hasta atropellarse / Before the stampede: a music-box lullaby counting sheep (one, two,
    three...) that speeds up until it trips over itself."""
    x = np.zeros((int(SR * 2.4), 2))
    notes = [72, 76, 79, 76, 72, 76, 79, 84, 79, 84, 88, 91]
    at = 0.0
    gap = 0.2
    for i, n in enumerate(notes):
        place(x, glock(midi(n), 0.9, 0.09 + 0.004 * i), at, -0.5 + i * 0.09, human=False)
        at += gap
        gap *= 0.86
    return x


SFX.update({"sheep_count": (sfx_sheep_count, 0.35, 0.1)})


def sfx_web_weave():
    """El Atrapasueños teje: un hilo de seda que silba suave y tres cuentas que tintinean
    The Dreamcatcher weaves: a softly hissing silk thread and three tinkling beads."""
    x = np.zeros((int(SR * 1.6), 2))
    silk = A.sweep_noise(0.9, 2400, 5200, 6.0, 0.08)
    place(x, lp(silk, 6000), 0.0, -0.3, human=False)
    for i, n in enumerate([84, 88, 91]):
        place(x, glock(midi(n), 0.6, 0.05), 0.3 + i * 0.18, -0.2 + i * 0.2, human=False)
    return x


def sfx_web_eat():
    """Cuentas que chocan entre sí, de madera y cristal / Beads clicking together, wood and glass."""
    x = np.zeros(int(SR * 0.4))
    for i in range(3):
        c = bar(RNG.uniform(1800, 2600), 0.05, 0.18, "wood", 0.9)
        at = int(SR * i * 0.045)
        x[at:at + len(c)] += c[: len(x) - at]
    return lp(x, 5000)


SFX.update({"web_weave": (sfx_web_weave, 0.3, 0.1), "web_eat": (sfx_web_eat, 0.15, 0.05)})


def sfx_gravity_well():
    """Se abre el pozo gravitatorio de Luna: un zumbido grave que baja y estrellitas que caen dentro
    Luna's gravity well opens: a low hum sliding down and little stars falling in."""
    d = 1.6
    t = t_axis(d)
    f = 140 * np.exp(-t * 0.8) + 40
    hum = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * 0.25
    x = np.zeros((int(SR * (d + 0.6)), 2))
    place(x, lp(hum, 600), 0.0, 0.0, human=False)
    for i, n in enumerate((88, 84, 81, 77)):
        place(x, glock(midi(n), 0.8, 0.05), 0.15 + i * 0.16, 0.4 - i * 0.25, human=False)
    return x


SFX.update({"gravity_well": (sfx_gravity_well, 0.35, 0.1)})


def sfx_plaster():
    """Doc pega una tirita: el papel que se despega (un «fsst» corto) y una palmadita blanda
    Doc sticks on a plaster: the backing peeling off (a short "fsst") and a soft pat."""
    d = 0.32
    n = int(SR * d)
    t = np.arange(n) / SR
    rip = bp(noise(d), 2500, 7000) * np.exp(-((t - 0.07) / 0.05) ** 2) * 0.5
    x = np.zeros(int(SR * 0.45))
    x[:n] += rip
    pat = thump(260, 0.12, 0.5, 14.0)
    at = int(SR * 0.17)
    x[at:at + len(pat)] += pat[: len(x) - at]
    return lp(x, 7000)


def sfx_knuckles():
    """Stolk te ficha: crujido de nudillos, tres chasquidos secos / Stolk marks someone: knuckles cracking, three dry clicks."""
    x = np.zeros(int(SR * 0.35))
    for i in range(3):
        c = bar(RNG.uniform(900, 1300), 0.03, 0.08, "wood", 0.8)
        at = int(SR * (i * 0.06 + RNG.uniform(0.0, 0.015)))
        x[at:at + len(c)] += c[: len(x) - at]
    return lp(x, 4000)


SFX.update({"plaster": (sfx_plaster, 0.3, 0.05), "knuckles": (sfx_knuckles, 0.3, 0.05)})


# --- Sonidos de «jugo»: cortos, blandos y afinados, para que animen sin cansar ---
# --- "Juice" sounds: short, soft and in tune, to excite without tiring ---

def sfx_dream_pop():
    """Muere un enemigo: una burbuja que estalla (seno que sube rápido) y una chispita de campana.
    Muy corto y sin agudos que piquen; en el juego sube de tono con la racha.
    An enemy dies: a bubble popping (a fast-rising sine) and a tiny bell glint. Very short, with no
    piercing highs; in game it rises in pitch with the streak."""
    d = 0.16
    t = t_axis(d)
    f = 420 + 900 * (1 - np.exp(-t * 60))
    pop = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 34) * 0.5
    x = np.zeros((int(SR * 0.6), 2))
    place(x, lp(pop, 3500), 0.0, 0.0, human=False)
    place(x, glock(midi(88), 0.5, 0.06), 0.02, 0.25, human=False)
    return x


def sfx_heavy_whomp():
    """Golpe fuerte: un «bum» grave y redondo con un soplo de aire, como un cojín enorme
    Heavy hit: a round low "boom" with a puff of air, like a huge cushion."""
    x = np.zeros((int(SR * 0.7), 2))
    place(x, thump(62, 0.45, 0.75, 7), 0.0, 0.0, human=False)
    place(x, sweep_noise(0.25, 900, 250, 1.5, 0.25), 0.0, -0.2, human=False)
    place(x, bar(midi(55), 0.4, 0.18, "wood", 0.3), 0.01, 0.2, human=False)
    return lp(x, 5000)


def sfx_vortex():
    """El agujero se traga a alguien: un remolino de aire que baja en espiral (filtro que cae y gira
    de un lado a otro) y un «glup» grave al final.
    The hole swallows someone: a whirl of air spiralling down (a falling filter panning side to side)
    and a low "gulp" at the end."""
    d = 0.6
    t = t_axis(d)
    w = sweep_noise(d, 2600, 300, 3.0, 0.35) * np.sin(np.pi * t / d)
    x = np.zeros((int(SR * 0.9), 2))
    pan = np.sin(t * 2 * np.pi * 4.0)
    x[:len(w), 0] += w * (0.6 - 0.4 * pan)
    x[:len(w), 1] += w * (0.6 + 0.4 * pan)
    place(x, thump(90, 0.25, 0.4, 5), 0.42, 0.0, human=False)
    return x


def sfx_level_up():
    """Subida de nivel: arpa que sube en Re mayor con un brillo de campanas y un acorde suave debajo
    Level up: a harp rising in D major with a bell shimmer and a soft chord underneath."""
    x = np.zeros((int(SR * 2.4), 2))
    for i, n in enumerate((62, 66, 69, 74, 78, 81, 86)):
        place(x, pluck(midi(n), 1.6, 0.22, 0.45), i * 0.045, -0.6 + i * 0.2, human=False)
    for i, n in enumerate((86, 90, 93)):
        place(x, glock(midi(n), 1.4, 0.12), 0.32 + i * 0.06, 0.3 - i * 0.2, human=False)
    place(x, saw_pad([midi(n) for n in (62, 66, 69)], 1.6, 0.06, 0.05, 1.0, 1400), 0.0, 0.0, human=False)
    return x


def sfx_streak():
    """Hito de racha: tres campanas que suben en terceras y un barrido brillante, alegre y breve
    Streak milestone: three bells rising in thirds and a bright sweep, cheerful and brief."""
    x = np.zeros((int(SR * 1.8), 2))
    for i, n in enumerate((79, 83, 86, 91)):
        place(x, glock(midi(n), 1.2, 0.16), i * 0.06, -0.45 + i * 0.3, human=False)
        place(x, bar(midi(n - 12), 0.8, 0.12, "kalimba", 0.3), i * 0.06, 0.45 - i * 0.3, human=False)
    place(x, sweep_noise(0.35, 2000, 7000, 3.0, 0.08), 0.05, 0.0, human=False)
    return x


def sfx_streak_end():
    """Se acaba una racha larga: dos notas de kalimba que bajan, bajito (nada de castigo)
    A long streak ends: two kalimba notes falling, quietly (no punishment)."""
    return lp(mix(bar(midi(76), 0.5, 0.18, "kalimba", 0.2), np.pad(bar(midi(71), 0.6, 0.15, "kalimba", 0.2), (int(SR * 0.1), 0))), 3000)


def sfx_dream_clear():
    """Fin del sueño: un barrido de aire que sube y un acorde de campanas que se abre
    End of the dream: a rising air sweep and a bell chord opening up."""
    x = np.zeros((int(SR * 3.0), 2))
    place(x, sweep_noise(1.0, 400, 5000, 2.5, 0.18), 0.0, 0.0, human=False)
    for i, n in enumerate((74, 78, 81, 86, 90)):
        place(x, glock(midi(n), 2.0, 0.14), 0.55 + i * 0.05, -0.5 + i * 0.25, human=False)
    place(x, saw_pad([midi(n) for n in (62, 69, 74, 78)], 2.2, 0.07, 0.3, 1.5, 1600), 0.5, 0.0, human=False)
    return x


SFX.update({"dream_pop": (sfx_dream_pop, 0.3, 0.05), "heavy_whomp": (sfx_heavy_whomp, 0.38, 0.1),
            "vortex": (sfx_vortex, 0.3, 0.1), "level_up": (sfx_level_up, 0.38, 0.3), "streak": (sfx_streak, 0.34, 0.25),
            "streak_end": (sfx_streak_end, 0.26, 0.1), "dream_clear": (sfx_dream_clear, 0.38, 0.4)})

OVERRIDES = set(MUSIC) | set(SFX)


def sfx_monster_growl():
    """El monstruo de debajo de la cama gruñe desde el agujero: grave, ahogado y corto, nada agresivo
    / The monster under the bed growls from the hole: low, muffled and short, nothing harsh."""
    d = 0.75
    t = t_axis(d)
    v = vowel(d, 95, 70, 0.5) * (1.0 + 0.45 * np.sin(2 * np.pi * 13.0 * t))
    return lp(v + lp(noise(d), 220) * np.sin(np.pi * t / d) * 0.12, 700)


def sfx_monster_snap():
    """Zarpazo que sale del agujero: un soplo rápido y un chasquido blando / A swipe out of the hole: a quick whoosh and a soft snap."""
    return mix(A.sweep_noise(0.18, 500, 2400, 3.0, 0.14), np.pad(thump(120, 0.12, 0.35, 18), (int(SR * 0.12), 0)),
               np.pad(bar(midi(50), 0.2, 0.12, "wood", 0.5), (int(SR * 0.13), 0)))


def sfx_monster_gulp():
    """«Ñam»: un trago que baja y un bloop / "Yum": a gulp going down and a bloop."""
    d = 0.32
    t = t_axis(d)
    bloop = np.sin(2 * np.pi * np.cumsum(420 - 300 * t / d) / SR) * np.exp(-t * 9) * 0.35
    return lp(mix(vowel(0.22, 180, 120, 0.3), bloop), 1800)


def sfx_monster_burp():
    """El monstruo se harta: un eructo cómico y un arpegio de premio / The monster is full: a comic burp and a reward arpeggio."""
    d = 0.6
    t = t_axis(d)
    burp = vowel(d, 130, 85, 0.5) * (1.0 + 0.6 * np.sin(2 * np.pi * 31.0 * t))
    x = np.zeros((int(SR * 1.3), 2))
    for i, n in enumerate([72, 76, 79, 84]):
        place(x, bar(midi(n), 0.4, 0.16, "kalimba", 0.3), 0.55 + i * 0.07, -0.2 + i * 0.13, human=False)
    return mix(x, lp(burp, 1200))


def sfx_page_pickup():
    """Una hoja del diario: papel que se despliega y un brillo de celesta / A diary page: paper unfolding and a celesta glint."""
    t = t_axis(0.35)
    rustle = bp(noise(0.35), 1800, 5200) * np.exp(-t * 7) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)) * 0.16
    x = np.zeros((int(SR * 1.2), 2))
    for i, n in enumerate([79, 84, 88]):
        place(x, glock(midi(n), 0.6, 0.12), 0.12 + i * 0.09, 0.0, human=False)
    return mix(x, rustle)


def sfx_mastery():
    """Objetivo de maestría cumplido: tres notas de campanilla ascendentes / Mastery goal done: three rising chime notes."""
    x = np.zeros((int(SR * 1.2), 2))
    for i, n in enumerate([76, 81, 88]):
        place(x, glock(midi(n), 0.7, 0.14), i * 0.1, -0.2 + i * 0.2, human=False)
    return x


SFX.update({"monster_growl": (sfx_monster_growl, 0.25, 0.1), "monster_snap": (sfx_monster_snap, 0.2, 0.05),
            "monster_gulp": (sfx_monster_gulp, 0.2, 0.05), "monster_burp": (sfx_monster_burp, 0.3, 0.1),
            "page_pickup": (sfx_page_pickup, 0.25, 0.05), "mastery": (sfx_mastery, 0.25, 0.1)})
