"""Música con instrumentos sampleados: las notas se escriben aquí, en código, y suenan con el
banco de sonidos libre GeneralUser GS (TinySoundFont) y una mezcla con un toque de consola de
16 bits (Pedalboard).
Sampled-instrument music: the notes are written here, in code, and played with the free
GeneralUser GS sound bank (TinySoundFont) and a mix with a 16-bit console touch (Pedalboard).

Uso / Usage:  python3 tools/orchestra.py [--sf2 RUTA] [--out CARPETA] [tema ...]
Necesita / Needs:  pip install tinysoundfont pedalboard   (+ ffmpeg)
El banco (.sf2, ~32 MB) no va en el repositorio: se descarga de
https://github.com/mrbumpy409/GeneralUser-GS y se pasa con --sf2 (o en tools/GeneralUser-GS.sf2).
The bank (.sf2, ~32 MB) is not in the repo: download it from the link above and pass --sf2
(or put it at tools/GeneralUser-GS.sf2).

Cada tema es una lista de pistas (instrumento + notas). Cada pista se toca por separado, se
coloca en el estéreo y pasa por su propio ecualizador; luego todo va a una reverb de sala
común, un compresor suave y se iguala a -15.5 LUFS como el resto de la música.
Each theme is a list of tracks (instrument + notes). Each track is played on its own, placed in
the stereo field and given its own EQ; then everything goes to a shared room reverb, a gentle
compressor and is levelled to -15.5 LUFS like the rest of the music.
"""
import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pedalboard as pb
import tinysoundfont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_audio  # noqa: E402  (save, loudness, SR)

SR = make_audio.SR
RNG = np.random.default_rng(7)

# Programas GM (0-127) / GM programs (0-127)
CELESTA, GLOCK, MUSIC_BOX, VIBES, MARIMBA = 8, 9, 10, 11, 12
NYLON, HARP, STRINGS_SLOW, CHOIR, FLUTE = 24, 46, 49, 52, 73
WARM_PAD, HALO_PAD = 89, 94
SQUARE_LEAD = 80
ACOUSTIC_BASS = 32
BRUSH_KIT = 40  # banco 128 / bank 128


@dataclass
class Track:
    program: int
    notes: list = field(default_factory=list)   # (inicio s, duración s, nota, fuerza 0-127) / (start s, dur s, key, vel)
    bends: list = field(default_factory=list)   # (tiempo s, -1..1 en semitonos de rango) / (time s, -1..1 of the bend range)
    pan: float = 0.0
    gain_db: float = 0.0
    drums: bool = False
    hp: float = 40.0
    lp: float = 16000.0
    human: float = 0.012  # desfase máximo de tiempo, en s / max timing jitter, in s
    # Audio ya sintetizado (p. ej. el theremín del Ovni): (inicio s, audio mono) / Already-synthesised audio (e.g. the UFO theremin): (start s, mono audio)
    raw: list = field(default_factory=list)

    def note(self, t: float, dur: float, key: int, vel: int) -> None:
        self.notes.append((t, dur, key, vel))


def render(track: Track, length: float, sf2: str) -> np.ndarray:
    """Toca una pista con el banco y devuelve audio estéreo / Plays one track with the bank, returns stereo audio."""
    if track.raw:
        total = int(length * SR)
        out = np.zeros((total, 2), np.float32)
        for t, a in track.raw:
            i = int(t * SR)
            if i < total:
                n = min(len(a), total - i)
                out[i:i + n] += np.stack([a[:n], a[:n]], axis=1)
        board = pb.Pedalboard([pb.HighpassFilter(track.hp), pb.LowpassFilter(track.lp), pb.Gain(track.gain_db)])
        out = board(out.T.copy(), SR).T
        l, r = np.cos((track.pan + 1) * np.pi / 4), np.sin((track.pan + 1) * np.pi / 4)
        return out * np.array([l * 1.41, r * 1.41], np.float32)
    synth = tinysoundfont.Synth(samplerate=SR, gain=-6.0)
    sfid = synth.sfload(sf2)
    synth.program_select(0, sfid, 128 if track.drums else 0, track.program, is_drums=track.drums)
    synth.control_change(0, 91, 0)  # sin reverb interna: la ponemos nosotros / no built-in reverb: we add our own
    synth.control_change(0, 93, 0)
    ev = []
    for t, dur, key, vel in track.notes:
        j = float(RNG.uniform(-track.human, track.human)) if track.human else 0.0
        v = int(np.clip(vel + RNG.integers(-6, 7), 1, 127))
        ev.append((max(0.0, t + j), 1, key, v))
        ev.append((max(0.0, t + j + dur), 0, key, 0))
    for t, b in track.bends:
        ev.append((t, 2, int(8192 + np.clip(b, -1, 1) * 8191), 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    total = int(length * SR)
    out = np.zeros((total, 2), np.float32)
    pos = 0
    for t, kind, a, b in ev:
        at = min(total, int(t * SR))
        if at > pos:
            out[pos:at] = np.frombuffer(synth.generate(at - pos), np.float32).reshape(-1, 2)
            pos = at
        if kind == 1:
            synth.noteon(0, a, b)
        elif kind == 0:
            synth.noteoff(0, a)
        else:
            synth.pitchbend(0, a)
    if pos < total:
        out[pos:] = np.frombuffer(synth.generate(total - pos), np.float32).reshape(-1, 2)
    # Ecualizador de la pista y posición estéreo / Track EQ and stereo position
    board = pb.Pedalboard([pb.HighpassFilter(track.hp), pb.LowpassFilter(track.lp), pb.Gain(track.gain_db)])
    out = board(out.T.copy(), SR).T
    l, r = np.cos((track.pan + 1) * np.pi / 4), np.sin((track.pan + 1) * np.pi / 4)
    mono = out.mean(axis=1)
    side = (out[:, 0] - out[:, 1]) * 0.5
    return np.stack([mono * l * 1.41 + side, mono * r * 1.41 - side], axis=1)


def retro(x: np.ndarray) -> np.ndarray:
    """Un toque de consola de 16 bits: muestreo a 26 kHz con filtro suave, 12 bits y un eco corto
    con realimentación (como el de la SNES) en vez de una sala grande. Sutil a propósito.
    A 16-bit console touch: 26 kHz sampling with a soft filter, 12 bits and a short feedback echo
    (like the SNES one) instead of a big room. Subtle on purpose."""
    board = pb.Pedalboard([
        pb.LowpassFilter(10500),
        pb.Resample(target_sample_rate=26000, quality=pb.Resample.Quality.Linear),
        pb.Bitcrush(bit_depth=12),
        pb.Delay(delay_seconds=0.19, feedback=0.32, mix=0.14),
    ])
    return board(x.T.astype(np.float32).copy(), SR).T


def mixdown(tracks: list, length: float, sf2: str, room: float = 0.75, wet: float = 0.3) -> np.ndarray:
    """Suma las pistas, toque retro, reverb común corta, compresión suave y agudos redondeados.
    Sums the tracks, retro touch, short shared reverb, gentle compression and rounded highs."""
    x = retro(sum(render(t, length, sf2) for t in tracks))
    bus = pb.Pedalboard([
        pb.Reverb(room_size=room * 0.6, damping=0.6, wet_level=wet * 0.6, dry_level=0.85, width=0.9),
        pb.Compressor(threshold_db=-18, ratio=2.0, attack_ms=25, release_ms=250),
        pb.HighShelfFilter(cutoff_frequency_hz=7000, gain_db=-3.0),
        pb.LowShelfFilter(cutoff_frequency_hz=110, gain_db=-1.0),
        pb.HighpassFilter(40),
    ])
    return bus(x.T.astype(np.float32).copy(), SR).T


def loop(build, length: float, sf2: str, **kw) -> np.ndarray:
    """Toca dos vueltas y se queda con la segunda: así lo que suena al final de una vuelta sigue
    sonando al empezar la siguiente y el bucle empalma sin corte.
    Plays two passes and keeps the second: what rings at the end of one pass keeps ringing at the
    start of the next, so the loop joins without a cut."""
    tracks = build()
    doubled = []
    for t in tracks:
        t2 = Track(t.program, [], [], t.pan, t.gain_db, t.drums, t.hp, t.lp, t.human)
        for off in (0.0, length):
            t2.notes += [(s + off, d, k, v) for s, d, k, v in t.notes]
            t2.bends += [(s + off, b) for s, b in t.bends]
            t2.raw += [(s + off, a) for s, a in t.raw]
        doubled.append(t2)
    x = mixdown(doubled, length * 2 + 4.0, sf2, **kw)
    return seamless(x, int(length * SR))


def seamless(x: np.ndarray, n: int, fade: float = 0.06) -> np.ndarray:
    """Se queda con la segunda vuelta [n, 2n) y funde sus últimos milisegundos con lo que sonaba
    justo antes de n (el final de la primera vuelta), que enlaza exactamente con el principio:
    así el empalme del bucle no hace clic aunque haya notas largas sonando.
    Keeps the second pass [n, 2n) and crossfades its last milliseconds into what was playing just
    before n (the end of the first pass), which leads exactly into the start: the loop join
    doesn't click even with long notes ringing."""
    y = x[n: 2 * n].copy()
    k = int(SR * fade)
    w = np.linspace(0.0, 1.0, k)[:, None]
    y[-k:] = y[-k:] * (1.0 - w) + x[n - k: n] * w
    return level_seam(y)


def level_seam(y: np.ndarray, span: float = 4.0, window: float = 2.0) -> np.ndarray:
    """Si el principio suena bastante más fuerte (o más flojo) que el final, se acercan los dos con
    rampas suaves de 4 s a cada lado del empalme: al volver a empezar no hay un escalón de volumen.
    If the start sounds noticeably louder (or quieter) than the end, both are brought closer with
    soft 4 s ramps on each side of the seam: no volume step when it starts over."""
    w = int(SR * window)
    if len(y) < SR * (span * 2 + 2):
        return y

    def rms(a: np.ndarray) -> float:
        return float(np.sqrt(np.mean(a.astype(np.float64) ** 2))) + 1e-9

    db = 20 * np.log10(rms(y[:w]) / rms(y[-w:]))
    if abs(db) < 1.5:
        return y
    half = 10 ** (-db / 2 / 20)   # el principio baja (o sube) la mitad, el final sube (o baja) la otra / half each side
    m = int(SR * span)
    y = y.copy()
    y[:m] *= np.linspace(half, 1.0, m)[:, None]
    y[-m:] *= np.linspace(1.0, 1.0 / half, m)[:, None]
    return y


# --- Temas / Themes --------------------------------------------------------------------

def dream_theme() -> tuple:
    """Acto 1, el cuarto: los mismos acordes y melodías que la versión sintetizada, ahora con
    arpa, marimba, celesta, cuerdas lentas, un coro lejano y escobillas. En el tercer acorde de
    cada vuelta las cuerdas se desafinan un pelín: el sueño se tuerce.
    Act 1, the bedroom: the same chords and melodies as the synthesised version, now with harp,
    marimba, celesta, slow strings, a distant choir and brushes. On the third chord of each round
    the strings drift slightly out of tune: the dream bends."""
    beat = 60.0 / 58
    bar_len = beat * 4
    chords = [[50, 57, 62, 64], [47, 54, 59, 62], [46, 53, 58, 62], [45, 52, 57, 61]]
    mel_a = [(0, 0, 69, 3), (0, 3, 67, 1), (1, 0, 66, 4), (2, 0, 65, 2), (2, 2, 62, 2), (3, 0, 64, 4),
             (4, 0, 69, 2), (4, 2, 71, 2), (5, 0, 67, 4), (6, 0, 65, 3), (6, 3, 62, 1), (7, 0, 61, 4)]
    mel_b = [(0, 0, 74, 2), (0, 2, 73, 2), (1, 0, 71, 2), (1, 2, 69, 2), (2, 0, 70, 2), (2, 2, 69, 2), (3, 0, 67, 4),
             (4, 0, 69, 1), (4, 1, 71, 1), (4, 2, 74, 2), (5, 0, 73, 4), (6, 0, 70, 2), (6, 2, 67, 2), (7, 0, 69, 4)]
    bars = 16

    def build():
        strings = Track(STRINGS_SLOW, pan=-0.1, gain_db=-7.0, lp=6000, human=0.0)
        choir = Track(CHOIR, pan=0.25, gain_db=-14.0, lp=5000, human=0.0)
        harp_lo = Track(HARP, pan=-0.3, gain_db=-2.0)
        marimba = Track(MARIMBA, pan=0.0, gain_db=-9.0, lp=9000)
        lead = Track(CELESTA, pan=0.15, gain_db=-4.0)
        lead_harp = Track(HARP, pan=-0.2, gain_db=-8.0)
        glock = Track(GLOCK, pan=0.3, gain_db=-14.0, lp=10000)
        brush = Track(BRUSH_KIT, pan=0.1, gain_db=-12.0, drums=True, human=0.008)
        chip = Track(SQUARE_LEAD, pan=0.0, gain_db=-19.0, lp=5000)  # dobla la melodía, muy bajito / doubles the melody, very softly
        for i in range(bars):
            ch = chords[i % 4]
            s = i * bar_len
            for n in ch[1:]:
                strings.note(s, bar_len + 0.25, n, 62)
            if i % 2 == 0:
                choir.note(s, bar_len * 2, ch[2] + 12, 50)
            # El acorde que se tuerce / The chord that bends
            if i % 4 == 2:
                strings.bends += [(s + beat * k * 0.25, 0.09 * np.sin(k * 0.7)) for k in range(16)]
                strings.bends.append((s + bar_len, 0.0))
            harp_lo.note(s, bar_len, ch[0] - 12, 82)
            harp_lo.note(s + beat * 2, beat * 2, ch[0], 60)
            for b, idx in ((0.5, 1), (1.5, 2), (2.5, 3), (3.5, 2)):
                marimba.note(s + b * beat, beat * 0.9, ch[idx] + 12, 70 if i < 8 else 58)
            if i >= 8:
                brush.note(s, 0.2, 36, 38)                  # bombo muy suave / very soft kick
                for b in range(4):
                    brush.note(s + b * beat, 0.2, 38, 30 + (12 if b % 2 else 0))  # escobilla / brush tap
                brush.note(s + beat * 3.5, 0.2, 42, 22)
        for bi, b, n, d in mel_a:
            lead.note(bi * bar_len + b * beat, d * beat, n, 78)
            lead_harp.note(bi * bar_len + b * beat, d * beat, n - 12, 54)
            chip.note(bi * bar_len + b * beat, d * beat * 0.8, n, 64)
        for bi, b, n, d in mel_b:
            t = (bi + 8) * bar_len + b * beat
            glock.note(t, d * beat, n, 62)
            lead.note(t, d * beat, n, 70)
            lead_harp.note(t, d * beat, n - 12, 58)
            chip.note(t, d * beat * 0.8, n, 60)
        return [strings, choir, harp_lo, marimba, lead, lead_harp, glock, brush, chip]

    return build, bar_len * bars, dict(room=0.8, wet=0.32)


def boss_theme() -> tuple:
    """Jefe del acto 1 (los muebles despiertan): mismas notas que la versión sintetizada, en una
    forma de 32 compases con dos subidas, para que no canse ni se note el empalme:
    1-6: pulso (timbal, pizzicato, trompas que avisan, marimba inquieta y la melodía en arpa).
    7-8: subida (redobles que crecen y un platillo que se hincha).
    9-14: pico épico (platillos, coro, trompetas y trombones con la melodía, trémolo).
    15-16: respiro (cuerdas, arpa y un timbal suave).
    17-22: segunda vuelta del pulso, con la melodía una octava arriba en marimba y trompas.
    23-24: segunda subida, más larga.
    25-30: pico final, más grande (coro arriba, trompetas una octava arriba).
    31-32: redoble de timbal y caja que desemboca en el golpe de platillo del compás 1: el bucle
    vuelve a empezar como una sección nueva, no como un corte.
    Act 1 boss (the furniture wakes): same notes as the synthesised version, in a 32-bar form with
    two climbs so it doesn't tire and the seam doesn't show: pulse, build-up, epic peak, a breath,
    the pulse again with the melody an octave up, a longer build-up, a bigger final peak and a
    timpani-and-snare roll that lands on the cymbal crash of bar 1, so the loop restarts like a new
    section, not a cut."""
    beat = 60.0 / 100
    bar_len = beat * 4
    roots = [38, 38, 34, 36, 38, 41, 34, 33]
    melody = [62, 61, 58, 57, 62, 65, 64, 61, 62, 65, 69, 68, 65, 62, 61, 57]
    bars = 32
    BUILD = (6, 7, 22, 23)
    PEAK = tuple(range(8, 14)) + tuple(range(24, 30))
    BREATH = (14, 15)
    FILL = (30, 31)
    CRASH = (0, 8, 11, 24, 27)

    def build():
        pad = Track(STRINGS_SLOW, pan=0.0, gain_db=-9.0, lp=5000, human=0.0)
        stacc = Track(45, pan=-0.25, gain_db=-5.0, lp=7000, human=0.006)    # pizzicato
        trem = Track(44, pan=-0.3, gain_db=-4.0, lp=7000, human=0.0)        # cuerdas en trémolo / tremolo strings
        timp = Track(47, pan=0.0, gain_db=-8.0, human=0.004)                # timbales / timpani
        kit = Track(48, pan=0.1, gain_db=-10.0, drums=True, human=0.004)    # kit orquestal / orchestra kit
        horns = Track(60, pan=-0.15, gain_db=-9.0, lp=4500, human=0.0)      # trompas / french horns
        trumpets = Track(56, pan=0.25, gain_db=-6.0, lp=5500, human=0.004)
        trombones = Track(57, pan=-0.2, gain_db=-6.0, lp=4000, human=0.004)
        choir = Track(CHOIR, pan=0.1, gain_db=-5.0, lp=6000, human=0.0)
        marimba = Track(MARIMBA, pan=0.0, gain_db=-8.0, lp=9000)
        lead = Track(HARP, pan=0.2, gain_db=-3.0)
        lead2 = Track(MARIMBA, pan=-0.1, gain_db=-5.0, lp=9000)            # melodía de la 2.ª vuelta / 2nd lap melody
        chip = Track(SQUARE_LEAD, pan=0.0, gain_db=-18.0, lp=5000)
        for i in range(bars):
            r = roots[i % 8]
            low = r if r >= 40 else r + 12
            s = i * bar_len
            peak = i in PEAK
            breath = i in BREATH
            final = i >= 24
            for n in (r + 12, r + 15, r + 19):
                pad.note(s, bar_len + 0.2, n, 78 if peak else (56 if breath else 50))
            # Pulso / Pulse
            if not breath:
                for b in range(4):
                    timp.note(s + b * beat, beat * 0.9, low, (86 if peak else 76) if b == 0 else 58)
                    stacc.note(s + b * beat, beat * 0.5, r + 12, 84 if peak else 62)
                for b in (1, 3):
                    kit.note(s + b * beat, 0.2, 38, 56 if peak else 44)          # caja de concierto / concert snare
                for k in range(8):
                    kit.note(s + k * beat / 2 + beat / 4, 0.1, 42, 22)
                for b in (0.5, 1.5, 2.75, 3.5):
                    marimba.note(s + b * beat, beat * 0.8, r + 24 + (3 if (i + int(b)) % 2 else 0), 64)
            else:
                timp.note(s, beat * 2, low, 50)
            if i % 4 == 0 and not peak and not breath:
                for n in (r + 12, r + 15, r + 18):
                    horns.note(s, beat * 1.6, n, 70)
            # Golpes de platillo y bombo de concierto / Cymbal crashes and concert bass drum
            if i in CRASH:
                kit.note(s, 1.5, 49, 104 if i else 96)
                kit.note(s, 0.4, 35, 110)
                timp.note(s, beat * 2, low, 112)
            # Subidas: redobles que crecen / Build-ups: growing rolls
            if i in BUILD or i in FILL:
                first = BUILD[0] if i < 16 else (BUILD[2] if i < 30 else FILL[0])
                k0 = (i - first) * 16
                for k in range(16):
                    v = int(22 + (k0 + k) * 0.8)
                    timp.note(s + k * beat / 4, beat / 4, low, v)
                    if i in (BUILD[1], BUILD[3], FILL[1]):
                        kit.note(s + k * beat / 4, 0.08, 38, min(72, v))
                if i in (BUILD[1], BUILD[3], FILL[1]):
                    for k in range(8):
                        kit.note(s + beat * 2 + k * beat / 4, 0.1, 51, 20 + k * 6)   # platillo en redoble / cymbal roll
                    for n in (r + 12, r + 16, r + 19):
                        horns.note(s + beat * 2, beat * 2, n, 60)
            # Picos / Peaks
            if peak:
                kit.note(s + beat * 2, 0.4, 35, 80)
                for n in (r + 12, r + 15, r + 19, r + 24):
                    trem.note(s, bar_len, n, 72)
                choir.note(s, bar_len + 0.1, r + 24, 82)
                choir.note(s, bar_len + 0.1, r + 27 + (12 if final else 0), 74)
                for n in (r, r + 7):
                    trombones.note(s, beat * 1.5, n, 88)
                    trombones.note(s + beat * 2, beat * 1.5, n, 80)
        for k in range(bars):
            n = melody[k % 16]
            t = k * bar_len + beat * 0.5
            peak = k in PEAK
            if k in BREATH:
                lead.note(t, bar_len * 0.9, n, 60)
                continue
            if 16 <= k < 24:
                lead2.note(t, bar_len * 0.8, n + 12, 82)
                horns.note(t, beat * 3.0, n - 12, 64)
            else:
                lead.note(t, bar_len * 0.9, n, 90 if peak else 76)
            chip.note(t, beat * 2.5, n, 62)
            if peak:
                trumpets.note(t, beat * 3.0, n + (12 if k >= 24 else 0), 96)
                trumpets.note(t, beat * 3.0, n - 12, 84)
                horns.note(t, beat * 3.0, n - 12, 82)
        return [pad, stacc, trem, timp, kit, horns, trumpets, trombones, choir, marimba, lead, lead2, chip]

    return build, bar_len * bars, dict(room=0.6, wet=0.22)


# --- Forma épica de jefe / Epic boss form ---------------------------------------------------
# 32 compases sobre una armonía de 8: pulso (1-8, con subida en 7-8), pico (9-16), respiro
# (17-18), pulso con la melodía una octava arriba en otro instrumento (19-24, subida en 23-24),
# pico final más grande (25-30) y redoble (31-32) que cae en el platillo del compás 1.
# 32 bars over an 8-bar harmony: pulse (1-8, build-up in 7-8), peak (9-16), a breath (17-18),
# the pulse with the melody an octave up on another instrument (19-24, build-up in 23-24), a
# bigger final peak (25-30) and a roll (31-32) landing on bar 1's cymbal crash.
EPIC_BARS = 32
E_BUILD = (6, 7, 22, 23)
E_PEAK = tuple(range(8, 16)) + tuple(range(24, 30))
E_BREATH = (16, 17)
E_FILL = (30, 31)
E_CRASH = (0, 8, 12, 24, 27)


def epic_layers(i: int, s: float, beat: float, root: int, chord: list, t: dict) -> None:
    """Lo común a los jefes: timbales, redobles, platillos, coro, metales y trémolo según la parte
    del compás i. / What all bosses share: timpani, rolls, cymbals, choir, brass and tremolo by
    the section bar i is in."""
    bar_len = beat * 4
    low = root if root >= 40 else root + 12
    peak = i in E_PEAK
    final = i >= 24
    if i in E_CRASH:
        t["kit"].note(s, 1.5, 49, 104 if i else 96)
        t["kit"].note(s, 0.4, 35, 110)
        t["timp"].note(s, beat * 2, low, 112)
    if i in E_BUILD or i in E_FILL:
        first = 6 if i < 16 else (22 if i < 30 else 30)
        k0 = (i - first) * 16
        for k in range(16):
            v = int(22 + (k0 + k) * 0.8)
            t["timp"].note(s + k * beat / 4, beat / 4, low, v)
            if i in (7, 23, 31):
                t["kit"].note(s + k * beat / 4, 0.08, 38, min(72, v))
        if i in (7, 23, 31):
            for k in range(8):
                t["kit"].note(s + beat * 2 + k * beat / 4, 0.1, 51, 20 + k * 6)
            for n in chord[:3]:
                t["horns"].note(s + beat * 2, beat * 2, n, 60)
    elif i not in E_BREATH:
        t["timp"].note(s, beat * 0.9, low, 84 if peak else 70)
        t["timp"].note(s + beat * 2, beat * 0.9, low, 60)
    if peak:
        t["kit"].note(s + beat * 2, 0.4, 35, 80)
        for n in chord:
            t["trem"].note(s, bar_len, n, 72)
        t["choir"].note(s, bar_len + 0.1, chord[0] + 12, 82)
        t["choir"].note(s, bar_len + 0.1, chord[1] + 12 + (12 if final else 0), 74)
        for n in (root, root + 7):
            t["trombones"].note(s, beat * 1.5, n, 88)
            t["trombones"].note(s + beat * 2, beat * 1.5, n, 80)


def epic_tracks() -> dict:
    return {
        "timp": Track(47, pan=0.0, gain_db=-8.0, human=0.004),
        "kit": Track(48, pan=0.1, gain_db=-10.0, drums=True, human=0.004),
        "trem": Track(44, pan=-0.3, gain_db=-4.0, lp=7000, human=0.0),
        "choir": Track(CHOIR, pan=0.1, gain_db=-5.0, lp=6000, human=0.0),
        "horns": Track(60, pan=-0.15, gain_db=-9.0, lp=4500, human=0.0),
        "trumpets": Track(56, pan=0.25, gain_db=-6.0, lp=5500, human=0.004),
        "trombones": Track(57, pan=-0.2, gain_db=-6.0, lp=4000, human=0.004),
    }


def epic_melody(melody: list, beat: float, lead: Track, lead2: Track, t: dict, raw_fn=None) -> None:
    """La melodía de 8 compases a lo largo de la forma: suave en el respiro, una octava arriba en
    otro instrumento en la segunda vuelta y doblada por trompetas en los picos.
    The 8-bar melody across the form: soft in the breath, an octave up on another instrument in
    the second lap and doubled by trumpets in the peaks."""
    bar_len = beat * 4
    for rep in range(4):
        for bi, b, n, d in melody:
            i = rep * 8 + bi
            t0 = i * bar_len + b * beat
            dur = d * beat
            if i in E_BREATH:
                lead.note(t0, dur, n, 56)
                continue
            if 18 <= i < 24:
                lead2.note(t0, dur, n + 12, 84)
            elif raw_fn is not None:
                raw_fn(lead, t0, n, dur, i)
            else:
                lead.note(t0, dur, n, 92 if i in E_PEAK else 78)
            if i in E_PEAK:
                t["trumpets"].note(t0, dur, n + (12 if i >= 24 and n < 72 else 0), 96)
                t["trumpets"].note(t0, dur, n - 12, 84)
                t["horns"].note(t0, dur, n - 12, 80)


def _with_durations(melody: list, bars: int, beats: float = 4.0) -> list:
    """Melodía (compás, tiempo, nota) -> con duración hasta la nota siguiente (máx. 2 tiempos)
    Melody (bar, beat, key) -> with a duration up to the next note (max 2 beats)"""
    out = []
    for k, (bi, b, n) in enumerate(melody):
        t = bi * beats + b
        nt = (melody[k + 1][0] * beats + melody[k + 1][1]) if k + 1 < len(melody) else bars * beats
        out.append((bi, b, n, min(2.0, max(0.5, nt - t))))
    return out


# --- Sonidos de cocina, sintetizados y tocados a ritmo / Kitchen sounds, synthesised and played in time
_KRNG = np.random.default_rng(11)


def _sizzle(dur: float, amp: float) -> np.ndarray:
    """La carne apretada con la espátula contra la plancha: «tsssh» con crepitar
    Meat pressed with the spatula on the griddle: a "tsssh" with crackles"""
    A = make_audio
    n = int(dur * SR)
    hiss = A.bp(A.noise(dur), 2500, 9000) * A.env_ar(n, 0.02, dur * 0.7)
    cr = np.zeros(n)
    for _ in range(int(dur * 70)):
        i = int(_KRNG.integers(0, n - 200))
        cr[i: i + 120] += _KRNG.uniform(0.3, 1.0) * np.exp(-np.arange(120) / 18.0) * _KRNG.choice([-1, 1])
    cr = A.hp(cr, 1500) * A.env_ar(n, 0.01, dur * 0.8)
    return ((hiss * 0.5 + cr * 0.6) * amp).astype(np.float32)


def _sharpen(amp: float, speed: float = 1.0, tone: float = 1.0) -> np.ndarray:
    """Una pasada de cuchillo por la chaira: barrido metálico con un «shing» que resuena
    One stroke of a knife on the honing steel: a metallic sweep with a ringing "shing" """
    A = make_audio
    dur = 0.32 / speed
    n = int(dur * SR)
    t = A.t_axis(dur)
    sweep = np.zeros(n)
    noise = A.noise(dur)
    for k, (lo, hi) in enumerate(((3000 * tone, 4200 * tone), (4200 * tone, 6000 * tone), (6000 * tone, 8500 * tone))):
        seg = slice(int(n * k / 3), int(n * (k + 1) / 3))
        sweep[seg] = A.bp(noise, lo, hi)[seg]
    sweep *= A.env_ar(n, 0.03, 0.12)
    ring = (np.sin(2 * np.pi * 5200 * tone * t) + 0.6 * np.sin(2 * np.pi * 7900 * tone * t)) * np.exp(-t * 9) * 0.25
    ring = np.concatenate([np.zeros(int(n * 0.6)), ring[: n - int(n * 0.6)]])
    return ((sweep * 0.7 + ring) * amp).astype(np.float32)


# Timbres de metal: cacerola (redonda), cucharón (corto y agudo) y tapa (larga, con batido)
# Metal timbres: pot (round), ladle (short and high) and lid (long, beating)
METALS = {
    "pot": ((1.0, 1.0, 7), (2.31, 0.6, 9), (3.67, 0.35, 12), (5.13, 0.2, 16)),
    "ladle": ((1.0, 1.0, 14), (2.76, 0.5, 18), (5.4, 0.3, 24)),
    "lid": ((1.0, 1.0, 4), (1.013, 0.8, 4), (2.42, 0.45, 6), (4.1, 0.25, 9), (6.3, 0.12, 12)),
}


def _lid_rattle(amp: float) -> np.ndarray:
    """La tapa temblando sobre la olla que hierve / The lid rattling on the boiling pot"""
    A = make_audio
    dur = 0.9
    out = np.zeros(int(dur * SR))
    t = 0.0
    while t < dur - 0.1:
        hit = _clink(int(_KRNG.integers(86, 92)), float(_KRNG.uniform(0.25, 0.6)), "lid")[: int(0.12 * SR)]
        i = int(t * SR)
        out[i: i + len(hit)] += hit[: len(out) - i]
        t += float(_KRNG.uniform(0.045, 0.09))
    return (out * A.env_ar(len(out), 0.05, 0.4) * amp).astype(np.float32)


def _clink(key: int, amp: float, kind: str = "pot") -> np.ndarray:
    """Cacerola, cucharón o tapa afinados con el acorde / A pot, ladle or lid tuned to the chord"""
    A = make_audio
    dur = 0.6
    t = A.t_axis(dur)
    f = A.midi(key)
    out = np.zeros(len(t))
    for r, g, d in METALS[kind]:
        out += np.sin(2 * np.pi * f * r * t) * g * np.exp(-t * d)
    return (out * A.env_ar(len(t), 0.001, 0.05) * amp / 2.2).astype(np.float32)


def chef_boss_theme() -> tuple:
    """El Chef (jefe del acto 2): la cocina con prisa de siempre (ostinato de marimba, tabla de
    cortar, bajo pulsado, melodía juguetona de kalimba) en la forma épica de jefe.
    The Chef (act 2 boss): the usual kitchen in a hurry (marimba ostinato, chopping board, plucked
    bass, playful kalimba tune) in the epic boss form."""
    beat = 60.0 / 112
    bar_len = beat * 4
    roots = [38, 38, 41, 36, 38, 38, 34, 33]
    melody = _with_durations([(0, 0, 74), (0, 1.5, 72), (0, 2, 69), (1, 0, 70), (1, 2, 69), (1, 3, 65),
              (2, 0, 72), (2, 1.5, 70), (2, 2, 69), (3, 0, 67), (3, 2, 64), (4, 0, 74), (4, 1.5, 77),
              (4, 2, 76), (5, 0, 74), (5, 2, 72), (6, 0, 70), (6, 1.5, 69), (6, 2, 67), (7, 0, 69)], 8)

    def build():
        t = epic_tracks()
        pad = Track(STRINGS_SLOW, pan=0.0, gain_db=-10.0, lp=5000, human=0.0)
        bass = Track(ACOUSTIC_BASS, pan=-0.1, gain_db=-3.0, human=0.006)
        mar = Track(MARIMBA, pan=-0.2, gain_db=-7.0, lp=9000)
        kit = Track(0, pan=0.5, gain_db=-14.0, drums=True, human=0.0)        # tabla de cortar / chopping board
        lead = Track(108, pan=0.1, gain_db=-2.0)                             # kalimba
        lead2 = Track(13, pan=-0.1, gain_db=-5.0)                            # xilófono / xylophone
        chip = Track(SQUARE_LEAD, pan=0.0, gain_db=-19.0, lp=5000)
        # Cocina / Kitchen
        grill = Track(0, pan=0.35, gain_db=-23.0, hp=900.0, lp=12000, human=0.0)
        knives = Track(0, pan=-0.45, gain_db=-20.0, hp=1500.0, lp=12000, human=0.0)
        pots = Track(0, pan=0.25, gain_db=-21.0, lp=11000, human=0.0)
        for i in range(EPIC_BARS):
            r = roots[i % 8]
            s = i * bar_len
            chord = [r + 12, r + 15, r + 19, r + 24]
            breath = i in E_BREATH
            peak = i in E_PEAK
            # Plancha: cada cuatro compases (cada dos en los picos), a veces un toque corto y a
            # veces una presión larga / Griddle: every four bars (every two in the peaks), sometimes
            # a short touch and sometimes a long press
            if not breath and (i % 4 == 0 or (peak and i % 2 == 0)):
                long_press = (i // 4) % 2 == 0
                grill.raw.append((s + (0.0 if long_press else beat * 0.5),
                                  _sizzle(beat * float(_KRNG.uniform(2.2, 3.0) if long_press else _KRNG.uniform(0.6, 1.0)),
                                          float(_KRNG.uniform(0.6, 0.9)))))
            # Afilado: solo al cerrar cada frase de 8 compases, una o dos pasadas distintas
            # Sharpening: only closing each 8-bar phrase, one or two different strokes
            if i % 8 == 7 and not breath:
                strokes = (3.0,) if (i // 8) % 2 == 0 else (2.5, 3.0)
                for at in strokes:
                    knives.raw.append((s + at * beat, _sharpen(float(_KRNG.uniform(0.7, 0.9)),
                                                               float(_KRNG.uniform(0.8, 1.25)), float(_KRNG.uniform(0.85, 1.15)))))
            # Metales: uno de vez en cuando (alguno más en los picos), cacerola, cucharón o tapa
            # Metals: one now and then (a few more in the peaks), pot, ladle or lid
            if not breath:
                chance = 0.55 if peak else 0.3
                for b in (1.5, 3.5):
                    if _KRNG.random() < chance:
                        kind = str(_KRNG.choice(["pot", "ladle", "lid"]))
                        pots.raw.append((s + b * beat, _clink(chord[int(_KRNG.integers(0, 4))] + (24 if kind != "ladle" else 36),
                                                              float(_KRNG.uniform(0.5, 0.9)), kind)))
            # La tapa que tiembla, una vez por vuelta / The rattling lid, once per lap
            if i == 13:
                pots.raw.append((s + beat * 2, _lid_rattle(0.8)))
            for n in chord[:3]:
                pad.note(s, bar_len + 0.3, n, 76 if i in E_PEAK else 52)
            for b in range(4):
                if not breath or b == 0:
                    bass.note(s + b * beat, beat * 0.9, r - 12 + 12, 86 if b == 0 else 70)
            if not breath:
                for k in range(8):
                    mar.note(s + k * beat / 2, beat * 0.45, r + 24 + [0, 7, 3, 7, 0, 7, 5, 7][k], 66)
                    kit.note(s + k * beat / 2 + beat / 4, 0.05, 76 if k % 2 == 0 else 77, 60)
            epic_layers(i, s, beat, r, chord, t)
        epic_melody(melody, beat, lead, lead2, t)
        for bi, b, n, d in melody:
            for rep in range(4):
                chip.note((rep * 8 + bi) * bar_len + b * beat, d * beat * 0.8, n, 56)
        return [pad, bass, mar, kit, lead, lead2, chip, grill, knives, pots, *t.values()]

    return build, bar_len * EPIC_BARS, dict(room=0.55, wet=0.2)


def ufo_boss_theme() -> tuple:
    """El Ovni (jefe del acto 3): ciencia ficción de los 50 (arpegios burbujeantes, pulso de
    bombo, acordes misteriosos, pitidos de radar y el theremín, que sigue sintetizado porque no hay
    theremín de verdad en el banco) en la forma épica, con coro etéreo en los picos.
    The UFO (act 3 boss): 1950s sci-fi (bubbly arpeggios, kick pulse, mysterious chords, radar
    blips and the theremin, still synthesised as the bank has no real one) in the epic form, with
    an ethereal choir in the peaks."""
    beat = 60.0 / 112
    bar_len = beat * 4
    roots = [40, 40, 36, 38, 40, 43, 36, 35]
    melody = [(0, 0, 76, 2), (0, 2, 79, 2), (1, 0, 78, 3), (1, 3, 75, 1), (2, 0, 72, 2), (2, 2, 76, 2), (3, 0, 74, 4),
              (4, 0, 76, 1), (4, 1, 83, 3), (5, 0, 82, 2), (5, 2, 79, 2), (6, 0, 77, 2), (6, 2, 72, 2), (7, 0, 71, 4)]
    state = {"prev": 76}

    def theremin(n0: int, n1: int, dur: float, amp: float) -> np.ndarray:
        t = make_audio.t_axis(dur)
        k = np.clip(t / 0.18, 0, 1)
        f = make_audio.midi(n0) * (2 ** ((n1 - n0) / 12 * k)) * (1 + 0.012 * np.sin(2 * np.pi * 6.0 * t))
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * make_audio.env_ar(len(t), 0.06, 0.25) * amp).astype(np.float32)

    def build():
        t = epic_tracks()
        t["choir"].program = 53   # voces «uuuh» / "ooh" voices
        pad = Track(STRINGS_SLOW, pan=0.0, gain_db=-9.0, lp=5000, human=0.0)
        arp = Track(VIBES, pan=-0.2, gain_db=-8.0, lp=9000, human=0.0)
        sparkle = Track(CELESTA, pan=0.4, gain_db=-14.0, human=0.0)
        kit = Track(48, pan=0.0, gain_db=-9.0, drums=True, human=0.004)
        lead = Track(0, pan=0.1, gain_db=-23.0, human=0.0)                  # theremín (sintetizado) / theremin (synthesised)
        lead2 = Track(STRINGS_SLOW, pan=-0.1, gain_db=-4.0, lp=7000, human=0.0)
        radar = Track(0, pan=0.6, gain_db=-6.0, human=0.0)
        for i in range(EPIC_BARS):
            r = roots[i % 8]
            s = i * bar_len
            chord = [r + 12, r + 15, r + 19, r + 22]
            breath = i in E_BREATH
            for n in chord:
                pad.note(s, bar_len + 0.3, n, 74 if i in E_PEAK else 52)
            if not breath:
                for b in range(4):
                    kit.note(s + b * beat, 0.3, 35, 70)
                for b in (1, 3):
                    kit.note(s + b * beat, 0.2, 38, 46)
                for k in range(16):
                    arp.note(s + k * beat / 4, beat * 0.3, r + 24 + [0, 7, 12, 15, 19, 15, 12, 7][k % 8], 60)
                if i % 2 == 1:
                    sparkle.note(s + beat * 3, beat, r + 36, 60)
            tt = make_audio.t_axis(0.06)
            radar.raw.append((s + 2.5 * beat, (np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 40) * 0.25).astype(np.float32)))
            epic_layers(i, s, beat, r, chord, t)

        def play_theremin(trk: Track, t0: float, n: int, dur: float, i: int) -> None:
            up = 12 if 8 <= i < 16 or i >= 24 else 0
            trk.raw.append((t0, theremin(state["prev"], n + up, dur, 0.5 if i in E_PEAK else 0.42)))
            state["prev"] = n + up

        epic_melody(melody, beat, lead, lead2, t, play_theremin)
        return [pad, arp, sparkle, kit, lead, lead2, radar, *t.values()]

    return build, bar_len * EPIC_BARS, dict(room=0.7, wet=0.28)


def evil_ad_boss_theme() -> tuple:
    """Evil Ad (jefe final): el jingle de anuncio retorcido (bombo a negras, palmas, bajo que salta,
    marimba en semicorcheas y la melodía que «vende», ahora desafinándose como un anuncio que se
    rompe) sobre una base amenazante: pedal de órgano, contrabajos con un ostinato de semitono,
    taikos y coro grave. En los picos, órgano a pleno, coro, campanas tubulares que tocan a muerto,
    la melodía en metales graves con trompetas encima, gong y golpes de toda la orquesta.
    Evil Ad (final boss): the twisted advert jingle (four-on-the-floor kick, claps, bouncing bass,
    sixteenth-note marimba and the "salesy" tune, now going out of tune like a breaking advert) over
    a menacing base: organ pedal, double basses with a semitone ostinato, taikos and a low choir. In
    the peaks: full organ, choir, tolling tubular bells, the melody on low brass with trumpets on
    top, gong and full-orchestra hits."""
    beat = 60.0 / 138
    bar_len = beat * 4
    chords = [[40, 52, 55, 59], [36, 52, 55, 60], [43, 55, 59, 62], [42, 54, 57, 61],
              [40, 52, 55, 59], [36, 52, 55, 60], [38, 54, 57, 62], [35, 51, 54, 59]]
    melody = _with_durations([(0, 0, 76), (0, 0.5, 79), (0, 1, 83), (0, 2, 81), (0, 3, 79), (1, 0, 76), (1, 1.5, 72), (1, 2, 76),
              (2, 0, 79), (2, 0.5, 81), (2, 1, 83), (2, 2, 86), (3, 0, 85), (3, 2, 81), (4, 0, 76), (4, 0.5, 79),
              (4, 1, 83), (4, 2, 88), (5, 0, 84), (5, 2, 81), (6, 0, 78), (6, 1, 81), (6, 2, 86), (7, 0, 83), (7, 2, 75)], 8)

    def build():
        t = epic_tracks()
        t["choir"].gain_db = -3.0
        organ = Track(19, pan=0.0, gain_db=-11.0, lp=6000, human=0.0)       # órgano de iglesia / pipe organ
        basses = Track(43, pan=-0.15, gain_db=-3.0, human=0.004)            # contrabajos / double basses
        celli = Track(42, pan=0.15, gain_db=-5.0, human=0.004)
        tuba = Track(58, pan=-0.1, gain_db=-5.0, lp=3000, human=0.004)
        taiko = Track(116, pan=0.0, gain_db=-4.0, human=0.004)
        bells = Track(14, pan=0.3, gain_db=-8.0, human=0.0)                 # campanas tubulares / tubular bells
        rev = Track(119, pan=0.0, gain_db=-10.0, human=0.0)                 # platillo al revés / reverse cymbal
        choir_low = Track(CHOIR, pan=-0.1, gain_db=-8.0, lp=4000, human=0.0)
        bass = Track(38, pan=0.0, gain_db=-7.0, human=0.004)                # el bajo del jingle / the jingle's bass
        mar = Track(MARIMBA, pan=-0.3, gain_db=-11.0, lp=9000, human=0.0)
        kit = Track(0, pan=0.0, gain_db=-9.0, drums=True, human=0.003)
        lead = Track(108, pan=0.1, gain_db=-3.0)                             # kalimba que se desafina / kalimba going out of tune
        lead2 = Track(81, pan=-0.1, gain_db=-13.0, lp=5000)                  # sinte afilado / sharp synth
        chip = Track(SQUARE_LEAD, pan=0.0, gain_db=-19.0, lp=5000)
        for i in range(EPIC_BARS):
            ch = chords[i % 8]
            r = ch[0]
            s = i * bar_len
            breath = i in E_BREATH
            peak = i in E_PEAK
            final = i >= 24
            # Base amenazante / Menacing base
            organ.note(s, bar_len + 0.2, r - 12 if r - 12 >= 24 else r, 70 if not peak else 92)   # pedal
            if peak:
                for n in ch[1:]:
                    organ.note(s, bar_len + 0.2, n, 84)
                    organ.note(s, bar_len + 0.2, n + 12, 72)
            for k in range(8):
                # Ostinato de semitono: la nota, la nota, medio tono arriba, la nota
                # Semitone ostinato: the note, the note, a half step up, the note
                n = r - 12 + [0, 0, 1, 0, 0, 0, 1, 0][k] + 12
                if not breath or k % 4 == 0:
                    basses.note(s + k * beat / 2, beat * 0.45, n, 92 if k % 4 == 0 else 74)
                    if peak or i >= 18:
                        celli.note(s + k * beat / 2, beat * 0.45, n + 12, 70)
            choir_low.note(s, bar_len + 0.1, ch[1], 64 if not peak else 80)
            choir_low.note(s, bar_len + 0.1, ch[1] + 3 if (ch[1] + 3) % 12 != ch[2] % 12 else ch[2], 56)
            # Taikos: golpe en el 1 y el 3; en los picos, también en contratiempo
            # Taikos: hit on 1 and 3; in the peaks, offbeats too
            if not breath:
                taiko.note(s, 0.5, 40, 104 if peak else 86)
                taiko.note(s + beat * 2, 0.5, 40, 90 if peak else 72)
                if peak:
                    taiko.note(s + beat * 1.5, 0.3, 45, 70)
                    taiko.note(s + beat * 3.5, 0.3, 45, 74)
            else:
                taiko.note(s, 0.6, 38, 80)
            # El jingle (más bajo que antes, por debajo de la amenaza) / The jingle (lower than before, under the menace)
            if not breath:
                for b in range(4):
                    kit.note(s + b * beat, 0.2, 36, 86)
                    bass.note(s + b * beat + beat * 0.5, beat * 0.45, r + (12 if b % 2 else 0), 78)
                for b in (1, 3):
                    kit.note(s + b * beat, 0.2, 39, 64)
                for k in range(16):
                    mar.note(s + k * beat / 4, beat * 0.22, ch[1 + (k * 2) % 3] + 12, 54)
            # Campanas que tocan a muerto en los picos / Bells tolling in the peaks
            if peak and i % 2 == 0:
                bells.note(s, bar_len * 2, r + 24, 90)
                if final:
                    bells.note(s + beat * 2, bar_len, r + 31, 74)
            if peak:
                tuba.note(s, beat * 1.6, r - 12 if r - 12 >= 28 else r, 96)
                tuba.note(s + beat * 2, beat * 1.6, r - 12 if r - 12 >= 28 else r, 88)
            # Platillo al revés antes de cada pico / Reverse cymbal before each peak
            if i in (7, 23, 31):
                rev.note(s + beat * 2, beat * 2, 60, 100)
            if i in (8, 24):
                kit.note(s, 3.0, 52, 110)        # gong / tam-tam (platillo chino) / chinese cymbal as gong
            # Coro grande y metales: lo común de los jefes / Big choir and brass: what all bosses share
            epic_layers(i, s, beat, r, [n + 12 for n in ch[1:]] + [ch[1] + 24], t)
        # La melodía: la kalimba se desafina un poco a cada nota (un anuncio que se rompe), en los
        # picos la llevan los metales graves con trompetas encima
        # The melody: the kalimba goes slightly out of tune on each note (a breaking advert), in the
        # peaks the low brass carries it with trumpets on top
        epic_melody(melody, beat, lead, lead2, t)
        for rep in range(4):
            for bi, b, n, d in melody:
                i = rep * 8 + bi
                t0 = i * bar_len + b * beat
                lead.bends.append((t0, 0.0))
                lead.bends.append((t0 + d * beat * 0.5, -0.12 if (bi + int(b)) % 2 else 0.1))
                if i in E_PEAK:
                    t["trombones"].note(t0, d * beat, n - 24, 92)
                    tuba.note(t0, d * beat, n - 36 if n - 36 >= 28 else n - 24, 80)
                if i not in E_BREATH:
                    chip.note(t0, d * beat * 0.8, n, 50)
        return [organ, basses, celli, tuba, taiko, bells, rev, choir_low, bass, mar, kit, lead, lead2, chip, *t.values()]

    return build, bar_len * EPIC_BARS, dict(room=0.75, wet=0.26)


def ending_alone_theme() -> tuple:
    """Final solitario (scripts/endings/lonely_ending.gd): el leitmotiv del primer sueño contado a lo
    largo de una vida, compuesto sobre los tiempos de la escena (compases de 3,5 s desde el 8,5).
      0 cuarto: caja de música y reloj · 3 ducha: arpa y celesta como agua · 6 colegio: clarinete y
      pizzicatos, con una burla de flauta · 9 pista: ostinato y oboe · 13 cama: coro, tictac y arpa
      que se aceleran mientras pasan los años · 16 ciudad: el tema entero, violines y piano · 20 oficina:
      máquina de marimba, piano y caja china · 23 su cumpleaños, solo, en una caja de música que se
      corta al apagar la vela · 26 otoño: violonchelo, en mayor · 29 invierno: toda la cuerda y coro ·
      32 cementerio: campana y piano · caída: silencio · la caja de música se queda sin cuerda.
    Lonely ending: the first dream's leitmotif told across a lifetime, composed on the scene's timings
    (3.5 s bars from 8.5): bedroom (music box and clock), shower (harp and celesta like water), school
    (clarinet and pizzicato, with a taunting flute), track (ostinato and oboe), bed (choir, ticking and a
    quickening harp as the years go by), city (the full theme, violins and piano), office (a machine of
    marimba, piano and woodblock), his birthday, alone, on a music box cut short when the candle goes
    out, autumn (cello, in major), winter (full strings and choir), cemetery (bell and piano), the fall
    (silence), and the music box winding down."""
    BAR, B0 = 3.5, 8.5
    bt = BAR / 4
    at = lambda bar, beat=0.0: B0 + bar * BAR + beat * bt
    DM, BB, GM, A_, F_, C_, A7, EB = [38, 57, 62, 65], [34, 58, 62, 65], [31, 58, 62, 67], [33, 57, 61, 64], [29, 57, 60, 65], [36, 55, 60, 64], [33, 55, 61, 64], [39, 58, 63, 67]
    harmony = ([DM, BB, GM] + [DM, F_, A_] + [DM, BB, A7] + [DM, F_, GM, A7] + [BB, EB, A7] + [DM, BB, GM, A7] + [DM, EB, A7]
               + [F_, C_, DM] + [F_, C_, BB] + [DM, GM, A7] + [DM, BB, A_, DM])
    phrase_a = [(0, 0, 69, 1.5), (0, 1.5, 67, 0.5), (0, 2, 65, 1), (0, 3, 67, 1), (1, 0, 65, 2.5), (1, 2.5, 64, 0.5), (1, 3, 62, 1), (2, 0, 67, 1.5), (2, 1.5, 65, 0.5), (2, 2, 62, 2), (3, 0, 61, 1), (3, 1, 64, 3)]
    phrase_b = [(0, 0, 74, 1.5), (0, 1.5, 72, 0.5), (0, 2, 69, 1), (0, 3, 70, 1), (1, 0, 69, 1.5), (1, 1.5, 67, 0.5), (1, 2, 65, 1), (1, 3, 67, 1), (2, 0, 70, 1), (2, 1, 69, 1), (2, 2, 67, 2), (3, 0, 69, 1.5), (3, 1.5, 67, 0.5), (3, 2, 61, 2)]
    end = 152.0

    def build():
        T = {}

        def tr(name, prog, pan, gain, lp=12000, human=0.012, drums=False, hp=40.0):
            T[name] = Track(prog, pan=pan, gain_db=gain, lp=lp, human=human, drums=drums, hp=hp)
            return T[name]
        box = tr("box", MUSIC_BOX, 0.1, -2.0, 9500)
        pno = tr("pno", 0, -0.1, -2.5, 8500, 0.016)
        cel = tr("cel", CELESTA, 0.35, -7.0, 10000)
        harp = tr("harp", HARP, -0.35, -4.0, 10000)
        glk = tr("glk", GLOCK, 0.4, -15.0, 10000)
        mar = tr("mar", MARIMBA, 0.25, -7.0, 8000, 0.004)
        piz = tr("piz", 45, -0.25, -6.0, 8000, 0.006)
        vln = tr("vln", 48, -0.3, -7.0, 8500, 0.0)
        pad = tr("pad", STRINGS_SLOW, 0.1, -9.0, 5200, 0.0)
        vla = tr("vla", 41, 0.2, -11.0, 5200, 0.0)
        vc = tr("vc", 42, 0.28, -5.0, 5200, 0.01)
        sv = tr("sv", 40, -0.2, -9.5, 7000, 0.012)
        cb = tr("cb", 43, 0.15, -8.0, 2400, 0.0)
        cho = tr("cho", CHOIR, 0.0, -11.0, 5200, 0.0)
        ob = tr("ob", 68, 0.15, -10.0, 6500, 0.012)
        cla = tr("cla", 71, -0.2, -7.0, 6500, 0.012)
        flu = tr("flu", FLUTE, 0.45, -11.0, 8000, 0.01)
        hrn = tr("hrn", 60, -0.4, -12.0, 3200, 0.0)
        bell = tr("bell", 14, 0.0, -9.0, 6000)
        tick = tr("tick", 115, 0.5, -17.0, 9000, 0.0)
        kit = tr("kit", 48, 0.0, -8.0, 7000, 0.004, True, 30.0)

        def mel(track, phrase, bar, vel, octave=0, n=99, start=0):
            for bi, b, k, d in phrase:
                if start <= bi < start + n:
                    track.note(at(bar + bi - start, b), d * bt * 1.04, k + octave, vel)

        def low(bar, vel, tr_=None):
            (tr_ or cb).note(at(bar), BAR * 1.02, harmony[bar][0], vel)

        def chord(track, bar, vel, octave=0, voices=(1, 2, 3), ln=1.06):
            for v in voices:
                track.note(at(bar), BAR * ln, harmony[bar][v] + octave, vel)

        # --- Despertar: reloj, un acorde de aire y las primeras notas sueltas / Waking: a clock, a breath of a chord and the first loose notes
        for k in range(9):
            tick.note(0.6 + k * bt, 0.1, 76 if k % 2 else 72, 40 - k)
        for n in (50, 57, 62):
            pad.note(0.2, 8.6, n, 40)
        for t, n in ((2.6, 81), (4.3, 77), (5.9, 79), (7.2, 74)):
            box.note(t, 2.0, n, 50)
        # --- 0-2 Cuarto / Bedroom
        mel(box, phrase_a, 0, 72, 12, 3)
        for b in range(3):
            pno.note(at(b), BAR, harmony[b][0] + 12, 48)
            for q, v in ((1, 1), (2, 2), (3, 3)):
                pno.note(at(b, q), bt * 1.6, harmony[b][v], 38)
            if b:
                chord(pad, b, 40)
        # --- 3-5 Ducha: gotas / Shower: drops
        for b in range(3, 6):
            h = harmony[b]
            tones = [h[1], h[2], h[3], h[1] + 12, h[2] + 12, h[3] + 12, h[1] + 24, h[3] + 12]
            for q in range(16):
                harp.note(at(b, q / 4), bt * 0.9, tones[(q * 3) % 8 if q % 5 == 4 else (q if q < 8 else 15 - q) % 8], 50 + (10 if q % 4 == 0 else 0))
            for q, v in ((0.75, 3), (2.25, 2), (3.5, 1)):
                cel.note(at(b, q), 1.2, h[v] + 24, 44)
            low(b, 46)
            chord(pad, b, 46)
        flu.note(at(3), BAR * 1.0, 81, 48), flu.note(at(4), BAR * 0.75, 77, 50), flu.note(at(4, 3), bt, 79, 48), flu.note(at(5), BAR * 0.9, 76, 50)
        # --- 6-8 Colegio / School
        mel(cla, phrase_b, 6, 70, 0, 3)
        for b in range(6, 9):
            h = harmony[b]
            for q in range(8):
                piz.note(at(b, q / 2), 0.3, (h[0] + 12) if q in (0, 4) else h[1 + q % 3], 62 if q % 4 == 0 else 46)
            for q in (0.5, 1.5, 2.5, 3.5):
                mar.note(at(b, q), 0.3, h[2] + 12, 42)
            chord(pad, b, 36)
        # La burla de siempre, en tercera menor / The age-old taunt, on a minor third
        for t0 in (at(7, 0.5), at(8, 0.0)):
            for q, n in ((0, 79), (0.5, 76), (0.75, 81), (1.25, 79), (1.75, 76)):
                flu.note(t0 + q * bt, bt * 0.3, n, 50)
                glk.note(t0 + q * bt, bt * 0.3, n, 40)
        pno.note(35.95, 1.6, 26, 58)       # la bola de papel / the paper ball
        # --- 9-12 Pista / Track
        mel(ob, phrase_a, 9, 74, 0, 4)
        for b in range(9, 13):
            h = harmony[b]
            v = 50 + (b - 9) * 5
            for q in range(16):
                piz.note(at(b, q / 4), 0.2, [h[0] + 12, h[1], h[2], h[1], h[3], h[1], h[2], h[1]][q % 8], v if q % 4 == 0 else v - 16)
            for q in range(4):
                kit.note(at(b, q), 0.3, 36, 40 + (b - 9) * 5)
                kit.note(at(b, q + 0.28), 0.3, 36, 24 + (b - 9) * 4)      # como un corazón / like a heart
            chord(vln, b, 40 + (b - 9) * 7)
            low(b, 54 + (b - 9) * 4)
            hrn.note(at(b), BAR, h[1], 46 + (b - 9) * 6)
        # --- 13-15 Cama: los años / Bed: the years
        for b in range(13, 16):
            chord(cho, b, 44 + (b - 13) * 12), chord(pad, b, 38 + (b - 13) * 12)
        mel(box, phrase_a, 13, 50, 12, 1)
        t, gap = at(13, 3.4), 0.5
        while t < 62.6:
            tick.note(t, 0.05, 76 if int(t * 10) % 2 else 72, int(34 + (t - 57) * 7))
            t += gap
            gap = max(0.075, gap * 0.94)
        for k, t0 in enumerate((58.6, 59.6, 60.4, 61.0, 61.5)):
            run = [50, 53, 57, 60, 62, 65, 69, 72, 74, 77, 81, 84]
            for q, n in enumerate(run if k % 2 == 0 else run[::-1]):
                harp.note(t0 + q * (0.075 - k * 0.006), 1.0, n + (1 if k == 3 else 0), 46 + k * 6)
        for q in range(16):
            kit.note(61.6 + q * 0.17, 0.2, 47, 20 + q * 3)     # redoble de timbal / timpani roll
        # --- 16-19 Ciudad: el tema entero / City: the full theme
        mel(vln, phrase_b, 16, 92, 0), mel(vln, phrase_b, 16, 70, 12), mel(sv, phrase_b, 16, 84, 12)
        for b in range(16, 20):
            h = harmony[b]
            pno.note(at(b), BAR, h[0], 82), pno.note(at(b), BAR, h[0] + 12, 72)
            for q in range(8):
                pno.note(at(b, q / 2), bt * 0.8, [h[1], h[2], h[3], h[1] + 12, h[3], h[2] + 12, h[3], h[2]][q], 58 if q % 2 == 0 else 48)
            chord(pad, b, 66), chord(cho, b, 46, 0), low(b, 78)
            hrn.note(at(b), BAR, h[2], 60)
            kit.note(at(b), 0.5, 36, 58), kit.note(at(b, 2.5), 0.4, 36, 40)
            harp.note(at(b, 0), 1.0, h[1] + 12, 56), harp.note(at(b, 0.25), 1.0, h[2] + 12, 52), harp.note(at(b, 0.5), 1.0, h[3] + 12, 50)
        for bi, b, n, d in ((0, 1, 57, 1), (0, 2, 62, 2), (1, 0, 58, 1), (1, 1, 62, 1), (1, 2, 65, 1), (1, 3, 62, 1), (2, 0, 58, 2), (2, 2, 55, 1), (2, 3, 58, 1), (3, 0, 57, 2), (3, 2, 55, 2)):
            vc.note(at(16 + bi, b), d * bt * 1.03, n, 78)
        kit.note(at(16), 2.5, 49, 44)
        # --- 20-22 Oficina: la máquina / Office: the machine
        for b in range(20, 23):
            h = harmony[b]
            for q in range(16):
                mar.note(at(b, q / 4), 0.16, [h[1], h[3], h[2], h[3], h[1] + 12, h[3], h[2], h[3]][q % 8], 62 if q % 4 == 0 else 46)
                if q % 2 == 0 or q in (7, 13):
                    tick.note(at(b, q / 4), 0.05, 77 if q % 8 == 0 else 71, 50 if q % 4 == 0 else 36)
            for q in (0, 1.5, 2, 3.5):
                pno.note(at(b, q), 0.18, h[0] + (0 if q in (0, 2) else 12), 66)
                piz.note(at(b, q), 0.2, h[1], 54)
            chord(vln, b, 34 + (b - 20) * 6, 12, (1, 3))
            cla.note(at(b, 0.5), bt * 1.5, h[3], 52), cla.note(at(b, 2.5), bt * 1.5, h[3] - 1, 52)
            low(b, 58)
        glk.note(at(20), 1.0, 86, 50), glk.note(at(22), 1.0, 85, 50)
        # --- 23-25 Su cumpleaños / His birthday
        t = 90.6
        song = [(60, .62), (60, .3), (62, .95), (60, .95), (65, .95), (64, 1.5), (60, .62), (60, .3)]
        for n, d in song:
            box.note(t, d * 1.6, n + 12, 46)
            t += d
        # ... y ahí se apaga la vela / ... and there the candle goes out
        for t0, ch in ((90.6, F_), (93.4, C_), (95.9, GM)):
            pno.note(t0, 2.8, ch[0] + 12, 40)
            for k, v in enumerate((1, 2, 3)):
                pno.note(t0 + 0.05 * k, 2.6, ch[v], 32)
        for n in (38, 50, 53, 57):
            pad.note(97.2, 3.6, n, 34)
        pno.note(97.3, 4.0, 26, 50), pno.note(98.6, 2.0, 69, 34), pno.note(99.0, 2.0, 65, 30)
        # --- 26-28 Otoño, en mayor / Autumn, in major
        for bi, b, n, d in ((0, 0, 60, 1.5), (0, 1.5, 62, .5), (0, 2, 65, 2), (1, 0, 64, 1.5), (1, 1.5, 62, .5), (1, 2, 60, 1), (1, 3, 55, 1), (2, 0, 62, 1.5), (2, 1.5, 65, .5), (2, 2, 70, 1), (2, 3, 69, 1)):
            vc.note(at(26 + bi, b), d * bt * 1.05, n, 86)
            if bi:
                ob.note(at(26 + bi, b), d * bt, n + 12, 50)
        for b in range(26, 29):
            h = harmony[b]
            pno.note(at(b), BAR, h[0] + 12, 60)
            for q in range(1, 8):
                pno.note(at(b, q / 2), bt, [h[1], h[2], h[3], h[1] + 12, h[3], h[2], h[1] + 12][q - 1], 44)
            chord(pad, b, 52), low(b, 56)
            harp.note(at(b, 3), 1.4, h[3] + 12, 48), harp.note(at(b, 3.25), 1.4, h[1] + 24, 46), harp.note(at(b, 3.5), 1.4, h[2] + 24, 44)
            chord(vla, b, 40, 0, (2,))
        # --- 29-31 Invierno: todo / Winter: everything
        mel(vln, phrase_b, 29, 100, 0, 3), mel(vln, phrase_b, 29, 88, 12, 3), mel(sv, phrase_b, 29, 92, 12, 3), mel(vc, phrase_b, 29, 78, -12, 3)
        for b in range(29, 32):
            h = harmony[b]
            v = (0, 4, -12)[b - 29]
            chord(cho, b, 70 + v), chord(cho, b, 54 + v, 12, (1, 3)), chord(pad, b, 74 + v), low(b, 84 + v)
            pno.note(at(b), BAR, h[0], 88 + v), pno.note(at(b), BAR, h[0] + 12, 78 + v)
            for q in range(8):
                pno.note(at(b, q / 2), bt * 0.8, [h[1], h[2], h[3], h[1] + 12, h[2] + 12, h[1] + 12, h[3], h[2]][q], 62 + v)
            for q in range(8):
                cel.note(at(b, q / 2 + 0.25), 0.8, [h[3], h[1] + 12, h[2] + 12, h[3] + 12][q % 4] + 12, 42)
            hrn.note(at(b), BAR, h[1], 74 + v), hrn.note(at(b, 2), BAR / 2, h[2], 70 + v)
            kit.note(at(b), 1.0, 36, 72 + v), kit.note(at(b, 2.5), 0.5, 36, 48 + v)
        kit.note(at(29), 3.0, 49, 62)
        # --- 32-35 Cementerio / Cemetery
        for b in range(32, 35):
            h = harmony[b]
            bell.note(at(b), 6.0, 50, 74), cb.note(at(b), BAR * 1.02, h[0], 58)
            chord(cho, b, 42 - (b - 32) * 4, -12, (1, 2)), chord(pad, b, 38, -12, (1, 2))
            pno.note(at(b), BAR, h[0], 56)
        mel(pno, phrase_a, 32, 58, 0, 3)
        vc.note(at(33, 2), bt * 2, 57, 50), vc.note(at(34), BAR * 0.86, 56, 46)
        bell.note(at(35), 1.4, 50, 80)
        # --- La caída: nada; un golpe sordo / The fall: nothing; a dull thud
        kit.note(133.9, 2.0, 36, 110), kit.note(133.9, 2.0, 41, 70), cb.note(133.9, 4.5, 26, 88), pno.note(133.9, 5.0, 21, 74)
        # --- Lluvia y una caja de música sin cuerda / Rain and a music box running down
        t, gap = 137.4, 0.8
        for k, n in enumerate((81, 79, 77, 79, 77, 74, 73)):
            box.note(t, 3.5, n, 62 - k * 5)
            t += gap
            gap *= 1.17
        for n, v in ((38, 34), (50, 32), (57, 30), (62, 26)):
            pad.note(145.2, 4.6, n, v)
        return list(T.values())

    return build, end, dict(room=0.85, wet=0.34)


# Los que suenan una vez, sin bucle / The ones that play once, with no loop
ONCE = {"music_ending_alone"}

THEMES = {"music_ending_alone": ending_alone_theme, "music_dream1": dream_theme, "music_boss": boss_theme, "music_chef": chef_boss_theme,
          "music_ufo": ufo_boss_theme, "music_evil_ad": evil_ad_boss_theme}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sf2", default=str(Path(__file__).resolve().parent / "GeneralUser-GS.sf2"))
    ap.add_argument("--out", default=None)
    ap.add_argument("themes", nargs="*")
    a = ap.parse_args()
    if a.out:
        make_audio.OUT = Path(a.out)
    for name in a.themes or THEMES:
        build, length, kw = THEMES[name]()
        x = mixdown(build(), length, a.sf2, **kw) if name in ONCE else loop(build, length, a.sf2, **kw)
        make_audio.save(name, x, peak=0.6, room=0.0)


if __name__ == "__main__":
    main()
