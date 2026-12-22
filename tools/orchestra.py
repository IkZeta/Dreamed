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
    """Final solitario (scripts/endings/lonely_ending.gd): una sola melodía, de principio a fin. Ocho
    compases en re menor que suben y se rinden, y que se repiten a lo largo de una vida con cada vez
    más orquesta: guitarra, sobre un colchón de cuerda · violonchelo con arpa · violines y un pulso de timbal · trompas y coro · todo, en
    la nieve. En la niebla se va quedando sola y calla cuando él cae. Tras el silencio, al abrirse el
    plano sobre su velatorio, vuelve entera por última vez, en lo más alto, y se apaga en un piano.
    Compases de 3,35 s: el 0 empieza en 1,2 y el 40 cae en 135,2, cuando la cámara se aleja.
    Lonely ending: a single melody, from beginning to end. Eight bars in D minor that climb and give
    up, repeated across a lifetime with more and more orchestra: guitar, over a bed of strings · cello with harp · violins and a
    timpani pulse · horns and choir · everything, in the snow. In the fog it is left alone, and falls
    silent when he falls. After the silence, as the shot opens on his wake, it returns whole one last
    time, at its highest, and dies away on a piano. 3.35 s bars: bar 0 starts at 1.2 and bar 40 lands
    on 135.2, when the camera pulls away."""
    BAR, B0 = 3.35, 1.2
    bt = BAR / 4
    at = lambda bar, beat=0.0: B0 + bar * BAR + beat * bt
    # Bajo y acorde de cada compás / Bass and chord of each bar
    H = [(38, 57, 62, 65), (34, 58, 62, 65), (41, 57, 60, 65), (36, 55, 60, 64), (31, 58, 62, 67), (38, 57, 62, 65), (34, 58, 62, 67), (33, 57, 61, 64)]
    M = [[(0, 69, 1), (1, 74, 1), (2, 77, 1.5), (3.5, 76, .5)], [(0, 74, 3), (3, 72, 1)],
         [(0, 72, 1), (1, 77, 1), (2, 81, 1.5), (3.5, 79, .5)], [(0, 76, 3), (3, 74, 1)],
         [(0, 74, 1), (1, 79, 1), (2, 82, 1.5), (3.5, 81, .5)], [(0, 81, 2), (2, 77, 1), (3, 74, 1)],
         [(0, 79, 1.5), (1.5, 77, .5), (2, 76, 1), (3, 74, 1)], [(0, 73, 2), (2, 76, 1), (3, 69, 1)]]
    end = 170.0

    def build():
        T = []

        def tr(prog, pan, gain, lp=12000, human=0.012, drums=False, hp=40.0):
            T.append(Track(prog, pan=pan, gain_db=gain, lp=lp, human=human, drums=drums, hp=hp))
            return T[-1]
        pno = tr(0, -0.05, -1.5, 8500, 0.014)
        vln, vln2 = tr(48, -0.35, -1.0, 8500, 0.0), tr(48, -0.15, -5.0, 9000, 0.0)
        sv = tr(40, -0.2, -10.0, 7000, 0.01)
        vc, vcs = tr(42, 0.28, -11.5, 5200, 0.01), tr(48, 0.35, -6.0, 3600, 0.0)
        pad = tr(STRINGS_SLOW, 0.1, -7.0, 5200, 0.0)
        cb = tr(43, 0.15, -8.0, 2400, 0.0)
        cho = tr(CHOIR, 0.0, -6.0, 6000, 0.0)
        hrn, tbn = tr(60, -0.4, -8.0, 3600, 0.0), tr(57, 0.4, -14.0, 3200, 0.0)
        harp = tr(HARP, 0.4, -7.0, 10000)
        tmp = tr(47, 0.05, -7.0, 5000, 0.004, False, 30.0)
        kit = tr(48, 0.0, -9.0, 6500, 0.004, True, 30.0)

        def mel(track, bar, i, vel, octave=0, legato=1.05):
            for b, k, d in M[i]:
                track.note(at(bar, b), d * bt * legato, k + octave, vel)

        def chord(track, bar, i, vel, octave=0, voices=(1, 2, 3), beats=4.0):
            for v in voices:
                track.note(at(bar), beats * bt * 1.04, H[i][v] + octave, vel)

        def arp(bar, i, vel, octave=0, eighths=True):
            """La mano izquierda del piano / The piano's left hand"""
            r, a, b, c = H[i]
            r += 12 if r < 36 else 0
            pat = [r, r + 7 if (r + 7) % 12 in {n % 12 for n in H[i]} else a - 12, a, b, c, b, a, b] if eighths else [r, a, b, a]
            for q, n in enumerate(pat):
                pno.note(at(bar, q * (0.5 if eighths else 1)), bt * (1.6 if q else 3.6), n + octave, vel + (6 if q == 0 else 0))

        # 1 · Una guitarra: el niño / A guitar: the boy
        lead = tr(NYLON, 0.0, 0.0, 8000, 0.016)
        for i in range(8):
            mel(lead, i, i, 74 + i, 0, 1.6)
            chord(pad, i, i, 38 + i * 2, 0, (1, 2, 3) if i > 1 else (1, 2)), vcs.note(at(i), BAR * 1.04, H[i][0] + (12 if H[i][0] < 36 else 0), 34 + i * 2)
            for b, v in ((0, 1), (1.5, 2), (2.5, 3)) if i > 1 else ((0, 1), (2, 3)):
                harp.note(at(i, b), bt * 2.4, H[i][v], 42 + i)
        # 2 · El violonchelo la recoge, con el arpa / The cello picks it up, with the harp
        for i in range(8):
            b = 8 + i
            mel(vc, b, i, 82, -12), chord(pad, b, i, 48 + i), cb.note(at(b), BAR, H[i][0], 48 + i)
            for q, v in enumerate((0, 1, 2, 3, 4, 3, 2, 1)):
                n = H[i][1] + 12 if v == 4 else H[i][v] + (12 if v == 0 and H[i][0] < 40 else 0)
                harp.note(at(b, q / 2), bt * 1.6, n, 54 + (8 if q == 0 else 0))
            if i > 3:
                mel(lead, b, i, 60, 0, 1.6), chord(vln, b, i, 34 + i * 2, 12, (1, 3))
        # 3 · Violines, y un pulso / Violins, and a pulse
        for i in range(8):
            b = 16 + i
            mel(vln, b, i, 84), mel(sv, b, i, 74), arp(b, i, 54), chord(pad, b, i, 54), cb.note(at(b), BAR, H[i][0], 62)
            vcs.note(at(b), BAR * 0.52, H[i][1] - 12 + 12 * (H[i][1] < 57), 62), vcs.note(at(b, 2), BAR * 0.52, H[i][2], 62)
            harp.note(at(b, 0.5), 1.2, H[i][2] + 12, 46), harp.note(at(b, 1.5), 1.2, H[i][3] + 12, 46), harp.note(at(b, 2.5), 1.2, H[i][1] + 24, 46)
            if i > 3:
                chord(hrn, b, i, 50 + i * 2, 0, (1, 2)), tmp.note(at(b), 1.6, H[i][0] + (12 if H[i][0] < 36 else 0), 48 + i * 2)
        # 4 · Trompas y coro / Horns and choir
        for i in range(8):
            b = 24 + i
            mel(vln, b, i, 90), mel(vln2, b, i, 72, 12), mel(hrn, b, i, 70, -12), arp(b, i, 58)
            chord(pad, b, i, 60), chord(cho, b, i, 50 + i * 3), cb.note(at(b), BAR, H[i][0], 72)
            for q in range(4):
                vcs.note(at(b, q), bt * 1.02, H[i][(1, 2, 3, 2)[q]] - 12, 70)
            r = H[i][0] + (12 if H[i][0] < 36 else 0)
            tmp.note(at(b), 1.6, r, 62), tmp.note(at(b, 2.5), 0.6, r, 46), tmp.note(at(b, 3), 1.0, r, 52)
        for q in range(12):
            tmp.note(at(31, 2 + q / 6), 0.3, 45, 34 + q * 4)
        # 5 · Todo, en la nieve; y en la niebla se queda sola / Everything, in the snow; and in the fog it's left alone
        for i in range(4):
            b, v = 32 + i, (0, 0, -2, -14)[i]
            mel(vln, b, i, 100 + v), mel(vln2, b, i, 88 + v, 12), mel(sv, b, i, 84 + v, 12), mel(vc, b, i, 82 + v, -12)
            arp(b, i, 64 + v), pno.note(at(b), BAR, H[i][0], 78 + v), chord(pad, b, i, 68 + v), chord(cho, b, i, 74 + v), chord(hrn, b, i, 66 + v)
            cb.note(at(b), BAR, H[i][0], 84 + v), tmp.note(at(b), 1.8, H[i][0] + (12 if H[i][0] < 36 else 0), 74 + v), tmp.note(at(b, 2.5), 0.8, 45 if i % 2 else 50, 52 + v)
        kit.note(at(32), 3.0, 49, 58)
        for i in range(4, 8):
            b, v = 32 + i, (i - 4) * 4
            if i < 7:
                mel(pno, b, i, 58 - v), arp(b, i, 38 - v, 0, i < 6)
                chord(pad, b, i, 40 - v, 0, (1, 2)), cb.note(at(b), BAR, H[i][0], 46 - v)
                mel(vc, b, i, 58 - v, -12)
        pno.note(at(39), 1.0, 73, 44), pno.note(at(39), 1.0, 57, 32)     # ... y cae a mitad de compás / ... and he falls mid-bar
        # La caída: nada; un golpe sordo, y el timbal que crece / The fall: nothing; a dull thud, and the timpani swelling
        kit.note(133.85, 2.0, 36, 104), cb.note(133.85, 1.4, 26, 70)
        for q in range(10):
            tmp.note(134.25 + q * 0.095, 0.2, 45, 26 + q * 7)
        # 6 · El clímax: el velatorio / The climax: the wake
        for k, i in enumerate((0, 1, 2, 3, 4, 7)):
            b, v = 40 + k, (0, 0, 3, 3, 6, 0)[k]
            mel(vln, b, i, 112 + v, 0), mel(vln2, b, i, 108 + v, 12), mel(sv, b, i, 100 + v, 12), mel(vc, b, i, 96 + v, -12), mel(hrn, b, i, 92 + v, -12)
            mel(cho, b, i, 74 + v, 0), chord(cho, b, i, 84 + v), chord(pad, b, i, 84 + v), chord(tbn, b, i, 74 + v, -12), tbn.note(at(b), BAR, H[i][0] + 12 * (H[i][0] < 36), 80 + v)
            pno.note(at(b), BAR, H[i][0], 100), pno.note(at(b), BAR, H[i][0] + 12, 92), arp(b, i, 74 + v)
            cb.note(at(b), BAR, H[i][0], 98 + v)
            for q in range(8):
                vcs.note(at(b, q / 2), bt * 0.52, H[i][(1, 2, 3, 2)[q % 4]] - 12, 84 if q % 2 == 0 else 70)
            r = H[i][0] + (12 if H[i][0] < 36 else 0)
            for q, w in ((0, 104), (1.5, 66), (2, 88), (3.5, 70)):
                tmp.note(at(b, q), 1.2, r, w)
            kit.note(at(b), 1.0, 36, 88)
        for b in (40, 42, 44):
            kit.note(at(b), 3.2, 49, 84 if b != 42 else 66)
        # Se rinde: vuelve el piano, solo / It gives up: the piano returns, alone
        for n in (50, 57, 62, 65):
            pad.note(at(46), 7.0, n, 40)
        cho.note(at(46), 5.0, 57, 40), cho.note(at(46), 5.0, 62, 36), cb.note(at(46), 6.0, 38, 50)
        pno.note(at(46), 4.0, 38, 52), pno.note(at(46), 4.0, 74, 56)
        t = at(46, 2)
        for n, d, v in ((69, 1.0, 48), (74, 1.1, 46), (77, 1.7, 44), (76, 1.3, 36), (74, 4.0, 30)):
            pno.note(t, d * 1.8, n, v)
            t += d
        pno.note(t - 4.0, 5.0, 50, 28), pno.note(t - 4.0, 5.0, 57, 24)
        return T

    return build, end, dict(room=0.85, wet=0.36)


def friend_ending(bar: float, beats: int, H: list, M: list, plan: list, end: float, extra=None) -> tuple:
    """Los finales de cada amigo (scripts/endings/*_stage.gd): una sola melodía de ocho compases, sacada
    de su tema, que se repite con otra ropa en cada época de la vida y llega a lo más alto cuando la
    cámara se aleja. "plan" dice qué toca cada tramo: (primer compás, último, vueltas, capas); cada capa
    es (qué hace, instrumento, fuerza, octava).
    Each friend's ending: a single eight-bar melody, taken from their theme, repeated in different
    clothes in each stage of life and reaching its peak when the camera pulls away. "plan" says what
    each stretch plays: (first bar, last bar, bar order, layers); each layer is (what it does,
    instrument, strength, octave)."""
    bt = bar / beats
    at = lambda b, q=0.0: b * bar + q * bt
    BANK = {   # programa, posición, ganancia, agudos / program, pan, gain, highs
        "gtr": (NYLON, -0.1, -1.0, 8000), "steel": (25, 0.15, -3.0, 7500), "pno": (0, -0.05, -2.5, 8500), "box": (MUSIC_BOX, 0.1, -4.0, 9500), "cel": (CELESTA, 0.3, -7.0, 10000),
        "vln": (48, -0.35, -1.0, 8500), "vln2": (48, -0.15, -5.0, 9000), "sv": (40, -0.2, -9.0, 7000), "vc": (42, 0.28, -10.5, 5200), "vcs": (48, 0.35, -6.0, 3600),
        "pad": (STRINGS_SLOW, 0.1, -7.0, 5200), "cb": (43, 0.15, -8.0, 2400), "cho": (CHOIR, 0.0, -6.0, 6000), "hrn": (60, -0.4, -8.0, 3600), "tpt": (56, 0.2, -11.0, 5000), "tbn": (57, 0.4, -13.0, 3200),
        "harp": (HARP, 0.4, -7.0, 10000), "piz": (45, 0.3, -7.0, 8000), "mar": (MARIMBA, -0.3, -6.0, 8000), "flu": (FLUTE, 0.25, -8.0, 8000), "cla": (71, -0.2, -7.0, 6500), "ob": (68, 0.2, -10.0, 6500),
        "acc": (21, 0.1, -9.0, 6000), "syn": (SQUARE_LEAD, -0.15, -19.0, 4200), "ep": (4, 0.2, -5.0, 7000), "bass": (ACOUSTIC_BASS, 0.0, -5.0, 3000), "sub": (38, 0.0, -9.0, 1400), "tmp": (47, 0.05, -7.0, 5000), "wood": (115, 0.45, -19.0, 9000)}

    def build():
        T = {}

        def tr(n):
            if n not in T:
                if n == "kit":
                    T[n] = Track(48, pan=0.0, gain_db=-9.0, lp=6500, human=0.004, drums=True, hp=30.0)
                elif n == "pop":
                    T[n] = Track(BRUSH_KIT if beats == 4 else 0, pan=0.05, gain_db=-9.0, lp=8500, human=0.004, drums=True, hp=30.0)
                else:
                    p, pan, g, lp = BANK[n]
                    T[n] = Track(p, pan=pan, gain_db=g, lp=lp, human=0.0 if n in ("vln", "vln2", "pad", "cho", "vcs", "cb", "hrn", "tbn") else 0.01, hp=30.0 if n in ("sub", "tmp", "cb") else 40.0)
            return T[n]
        root = lambda i, lo=36: H[i][0] + (12 if H[i][0] < lo else 0)

        def play(what, n, b, i, v, o):
            t = tr(n)
            if what == "mel":
                for q, k, d in M[i]:
                    t.note(at(b, q), d * bt * (1.5 if n in ("box", "cel", "gtr", "steel", "pno", "mar", "piz", "ep") else 1.05), k + o, v)
            elif what == "chord":
                for z in (1, 2, 3):
                    t.note(at(b), bar * 1.04, H[i][z] + o, v)
            elif what == "bass":
                t.note(at(b), bar, H[i][0] + o, v)
            elif what == "arp":
                r, x, y, z = H[i]
                pat = [root(i), x, y, z, x + 12, z, y, x][:beats * 2] if beats == 4 else [root(i), y, z, x + 12, z, y]
                for q, k in enumerate(pat):
                    t.note(at(b, q * 0.5), bt * 1.6, k + o, v + (7 if q == 0 else 0))
            elif what == "waltz":
                t.note(at(b), bt * 1.1, root(i) + o, v + 8)
                for q in (1, 2):
                    for z in (1, 2, 3):
                        t.note(at(b, q), bt * 0.5, H[i][z] + o, v - 8)
            elif what == "bossa":
                t.note(at(b), bt * 1.6, root(i) + o, v + 4), t.note(at(b, 2), bt * 1.6, root(i) + 7 + o, v)
                for q in (0, 1, 1.5, 2.5, 3.5):
                    for z in (1, 2, 3):
                        t.note(at(b, q), bt * 0.45, H[i][z] + o, v - 10)
            elif what == "tres":          # tres, tres, dos
                for q, z in ((0, 0), (1.5, 1), (3, 2)):
                    t.note(at(b, q), bt * 1.3, (root(i, 40) if z == 0 else H[i][z]) + o, v + (6 if z == 0 else 0))
            elif what == "clock":         # semicorcheas de reloj / clockwork semiquavers
                for q in range(16):
                    t.note(at(b, q * 0.25), bt * 0.2, [H[i][1], H[i][3], H[i][2], H[i][3]][q % 4] + o + (12 if q % 8 == 4 else 0), v if q % 4 == 0 else v - 16)
            elif what == "tick":
                for q in range(beats * 2):
                    t.note(at(b, q * 0.5), 0.05, 77 if q % 2 == 0 else 72, v if q % 2 == 0 else v - 12)
            elif what == "run":           # corcheas que empujan / driving quavers
                for q in range(beats * 2):
                    t.note(at(b, q * 0.5), bt * 0.52, H[i][(1, 2, 3, 2)[q % 4]] + o, v if q % 2 == 0 else v - 12)
            elif what == "march":
                for q, w in ((0, 0), (1.5, -26), (2, -10), (3, -20), (3.5, -26)) if beats == 4 else ((0, 0), (2, -20)):
                    t.note(at(b, q), bt * 0.9, root(i, 36) + o, v + w)
            elif what == "dembow":
                for q in range(4):
                    t.note(at(b, q), 0.2, 36, v)
                for q in (0.75, 1.5, 2.75, 3.5):
                    t.note(at(b, q), 0.15, 38 if n == "pop" else 40, v - 18)
                for q in range(8):
                    t.note(at(b, q * 0.5), 0.1, 42, v - 38)
            elif what == "samba":
                for q in (0, 1.5, 2, 3.5):
                    t.note(at(b, q), 0.2, 36, v - (0 if q in (0, 2) else 12))
                for q in range(16):
                    t.note(at(b, q * 0.25), 0.08, 70, v - (26 if q % 4 in (0, 3) else 38))
                for q in (1, 2.5, 3):
                    t.note(at(b, q), 0.1, 37, v - 20)
            elif what == "boom":
                t.note(at(b), 1.2, 36, v), t.note(at(b), 3.0, 49, v - 6) if (b - o) % 4 == 0 else None
        for b0, b1, order, layers in plan:
            for k, b in enumerate(range(b0, b1)):
                for lay in layers:
                    what, n, v = lay[:3]
                    o = lay[3] if len(lay) > 3 else 0
                    grow = lay[4] if len(lay) > 4 else 0
                    play(what, n, b, order[k % len(order)], v + int(grow * k / max(1, b1 - b0 - 1)), o)
        if extra:
            extra(tr, at, bt)
        return list(T.values())

    return build, end, dict(room=0.85, wet=0.34)


R8 = list(range(8))
PEAK = [0, 1, 2, 3, 4, 7]      # el clímax abrevia: sube, y se rinde / the climax cuts to the chase: it climbs, and gives up


def full(v: int = 0, low: str = "vc") -> list:
    """Toda la orquesta, para el clímax / The whole orchestra, for the climax"""
    return [("mel", "vln", 110 + v), ("mel", "vln2", 104 + v, 12), ("mel", "sv", 98 + v, 12), ("mel", low, 94 + v, -12), ("mel", "hrn", 90 + v, -12), ("mel", "cho", 72 + v), ("chord", "cho", 82 + v), ("chord", "pad", 82 + v), ("chord", "tbn", 72 + v, -12),
            ("arp", "pno", 74 + v), ("bass", "pno", 96 + v), ("bass", "cb", 96 + v), ("run", "vcs", 82 + v, -12), ("march", "tmp", 100 + v), ("boom", "kit", 84 + v)]


def coda(notes: list, t0: float, inst: str, chord: tuple, vel: int = 54):
    """La melodía, sola, se va quedando sin fuerzas / The melody, alone, runs out of strength"""
    def go(tr, at, bt):
        for n in chord[1:]:
            tr("pad").note(t0, 6.5, n, 40)
        tr("cb").note(t0, 5.5, chord[0], 48)
        t = t0
        for k, (n, d) in enumerate(notes):
            tr(inst).note(t, d * 1.7, n, vel - k * 4)
            t += d
    return go


def ending_stolk_theme() -> tuple:
    """Guitarra acústica y contrabajo, con un paso de matón / Steel guitar and double bass, with a bully's swagger"""
    Em, C, G, D, Am, B7 = (40, 55, 59, 64), (36, 55, 60, 64), (43, 55, 59, 62), (38, 54, 57, 62), (33, 57, 60, 64), (35, 54, 57, 63)
    M = [[(0, 64, 1), (1, 64, .5), (1.5, 67, 1), (2.5, 69, 1.5)], [(0, 71, 2.5), (2.5, 69, .5), (3, 67, 1)], [(0, 67, 1), (1, 67, .5), (1.5, 71, 1), (2.5, 74, 1.5)], [(0, 69, 3), (3, 66, 1)],
         [(0, 72, 1.5), (1.5, 71, .5), (2, 69, 1), (3, 67, 1)], [(0, 71, 2.5), (2.5, 67, .5), (3, 64, 1)], [(0, 67, 1), (1, 66, 1), (2, 64, 1), (3, 62, 1)], [(0, 63, 3), (3, 66, 1)]]
    b = 2.6375
    def extra(tr, at, bt):
        coda([(64, .8), (64, .5), (67, .9), (69, 1.3), (67, 1.1), (64, 3.0)], 84.4 + b * 6, "steel", Em)(tr, at, bt)
        for q in range(12):
            tr("tmp").note(82.9 + q * 0.12, 0.2, 40, 30 + q * 6)
        tr("kit").note(55.8, 0.6, 36, 70), tr("kit").note(58.4, 0.6, 36, 70)
    plan = [(1, 5, R8, [("mel", "steel", 66), ("tres", "gtr", 46), ("chord", "pad", 34)]),
            (5, 9, [4, 5, 6, 7], [("mel", "steel", 74), ("tres", "gtr", 54), ("bass", "bass", 66), ("chord", "pad", 40), ("tick", "wood", 40)]),
            (9, 16, R8, [("mel", "steel", 80), ("mel", "cla", 50), ("tres", "gtr", 60), ("bass", "bass", 78), ("march", "tmp", 50), ("chord", "pad", 46), ("tick", "wood", 52)]),
            (16, 20, R8, [("mel", "vcs", 92, -12), ("mel", "steel", 72), ("tres", "gtr", 64), ("bass", "cb", 82), ("march", "tmp", 78, 0, 14), ("run", "vln", 62, 0, 14), ("chord", "hrn", 58, 0, 14)]),
            (20, 23, [4, 5, 7], [("bass", "cb", 62), ("chord", "pad", 44), ("mel", "steel", 48)]),
            (23, 27, R8, [("mel", "vc", 78, -12), ("arp", "gtr", 48), ("chord", "pad", 48), ("bass", "cb", 60)]),
            (27, 31, [4, 5, 6, 7], [("mel", "vln", 74, 0, 12), ("mel", "vc", 74, -12), ("arp", "gtr", 54), ("chord", "pad", 54, 0, 10), ("chord", "cho", 44, 0, 18), ("bass", "cb", 66)]),
            (31, 32, [7], [("mel", "steel", 46), ("chord", "pad", 34)]),
            (32, 38, PEAK, full())]
    return friend_ending(b, 4, [Em, C, G, D, Am, Em, C, B7], M, plan, 116.0, extra)


def ending_ad_theme() -> tuple:
    """El sonsonete de un anuncio, en vals de caja de música, que se va torciendo / An advert's jingle, as a music-box waltz, slowly going wrong"""
    C, Am, F, Dm, G, E7 = (36, 60, 64, 67), (33, 57, 60, 64), (41, 57, 60, 65), (38, 57, 62, 65), (43, 55, 59, 62), (40, 56, 59, 62)
    M = [[(0, 79, 1), (1, 76, 1), (2, 79, 1)], [(0, 84, 2), (2, 83, 1)], [(0, 81, 1), (1, 76, 1), (2, 81, 1)], [(0, 81, 2), (2, 77, 1)], [(0, 77, 1), (1, 81, 1), (2, 86, 1)], [(0, 83, 2), (2, 79, 1)], [(0, 80, 1), (1, 83, 1), (2, 88, 1)], [(0, 84, 1), (1, 83, 1), (2, 81, 1)]]
    b = 2.05
    def extra(tr, at, bt):
        t, gap = 82 + b * 8, 0.62       # sin cuerda / running down
        for k, n in enumerate((79, 76, 79, 84, 83, 81, 76, 80, 81)):
            tr("box").note(t, 2.4, n, 60 - k * 4)
            t += gap
            gap *= 1.16
        for n in (45, 57, 60, 64):
            tr("pad").note(82 + b * 8, 7.0, n, 36)
        for t0 in (47.0, 62.4, 70.4):   # se le va la nota / it slips out of tune
            tr("box").note(t0, 1.6, 85, 40), tr("cel").note(t0 + 0.2, 1.6, 78, 34)
    plan = [(0, 8, R8, [("mel", "box", 58), ("chord", "pad", 32)]),
            (8, 14, R8, [("mel", "box", 72), ("mel", "flu", 46), ("waltz", "piz", 58), ("chord", "pad", 40), ("tick", "wood", 36)]),
            (14, 20, [6, 7, 0, 1, 2, 3], [("mel", "cel", 66), ("mel", "ep", 54, -12), ("waltz", "piz", 58), ("bass", "bass", 62), ("chord", "pad", 44)]),
            (20, 27, [4, 5, 6, 7, 2, 3, 4], [("mel", "cla", 66, -12), ("mel", "box", 40), ("waltz", "acc", 46), ("bass", "bass", 66), ("chord", "pad", 48)]),
            (27, 34, [2, 7, 4, 6, 2, 3, 6], [("mel", "vc", 78, -24), ("waltz", "pno", 44, -12), ("chord", "pad", 50, -12), ("bass", "cb", 66)]),
            (34, 39, [2, 3, 4, 6, 7], [("mel", "vln", 74, -12, 14), ("mel", "box", 46), ("waltz", "pno", 50, 0), ("chord", "pad", 56, 0, 10), ("chord", "cho", 46, 0, 18), ("bass", "cb", 70)]),
            (39, 40, [6], [("mel", "box", 44), ("chord", "pad", 34)]),
            (40, 48, [0, 1, 2, 3, 4, 5, 6, 7], [(w, n, v, (o[0] if o else 0) - (12 if w == "mel" else 0)) for w, n, v, *o in full(-2)] + [("mel", "box", 70), ("waltz", "piz", 80)])]
    return friend_ending(b, 3, [C, C, Am, F, Dm, G, E7, Am], M, plan, 118.0, extra)


def ending_lilkey_theme() -> tuple:
    """Un dembow que se lo lleva todo por delante y acaba en balada / A dembow that sweeps everything along and ends up a ballad"""
    Am, F, C, G, Dm, E7 = (33, 57, 60, 64), (41, 57, 60, 65), (36, 55, 60, 64), (43, 55, 59, 62), (38, 57, 62, 65), (40, 56, 59, 62)
    M = [[(0, 76, 1), (1, 76, .5), (1.5, 74, 1), (2.5, 72, 1.5)], [(0, 72, 1), (1, 74, .5), (1.5, 76, 2.5)], [(0, 79, 1), (1, 79, .5), (1.5, 76, 1), (2.5, 74, 1.5)], [(0, 74, 3), (3, 71, 1)],
         [(0, 77, 1), (1, 77, .5), (1.5, 76, 1), (2.5, 74, 1.5)], [(0, 76, 2.5), (2.5, 74, .5), (3, 72, 1)], [(0, 72, 1), (1, 71, 1), (2, 69, 1), (3, 72, 1)], [(0, 71, 3), (3, 68, 1)]]
    b = 60.0 / 90 * 4
    beat = lambda v: [("dembow", "kit", v), ("tres", "sub", v - 14, -12)]
    plan = [(1, 5, R8, [("mel", "ep", 62), ("chord", "pad", 34)]),
            (5, 11, [4, 5, 6, 7, 0, 1], [("mel", "ep", 74), ("mel", "syn", 60), ("chord", "pad", 40)] + beat(80)),
            (11, 16, [2, 3, 4, 5, 6], [("mel", "syn", 76), ("mel", "gtr", 66), ("arp", "ep", 54), ("chord", "pad", 48)] + beat(88)),
            (16, 22, [0, 1, 2, 3, 4, 7], [("mel", "vln", 86), ("mel", "syn", 84), ("mel", "tpt", 74), ("run", "vcs", 72, -12), ("chord", "cho", 64), ("chord", "pad", 60), ("arp", "ep", 60)] + beat(100)),
            (22, 27, [0, 1, 4, 5, 7], [("mel", "syn", 82), ("mel", "syn", 60, 12), ("chord", "cho", 50, -12), ("arp", "ep", 64, 12)] + beat(98)),
            (27, 31, [4, 5, 6, 7], [("mel", "pno", 58), ("chord", "pad", 44), ("bass", "cb", 52)]),
            (31, 34, [4, 6, 7], [("mel", "pno", 62, 0, 6), ("arp", "pno", 40), ("mel", "vc", 66, -12), ("chord", "pad", 48, 0, 10), ("bass", "cb", 56)]),
            (34, 40, PEAK, [x for x in full(-3) if x[1] not in ("tmp", "kit")] + [("bass", "tmp", 84)])]
    return friend_ending(b, 4, [Am, F, C, G, Dm, Am, F, E7], M, plan, 124.0, coda([(76, .7), (76, .4), (74, .8), (72, 1.6), (71, 1.2), (69, 3.2)], b * 40, "pno", (33, 57, 60, 64)))


def ending_svinho_theme() -> tuple:
    """Bossa de guitarra y flauta; un silbido del árbitro, y no vuelve el ritmo / A guitar and flute bossa; the referee's whistle, and the rhythm never returns"""
    F, Dm, Gm, C7, Am, Bb = (41, 57, 60, 64), (38, 57, 60, 65), (43, 58, 62, 65), (36, 58, 60, 64), (45, 55, 60, 64), (34, 58, 62, 65)
    M = [[(0, 72, 1), (1, 74, .5), (1.5, 76, 1), (2.5, 77, 1), (3.5, 76, .5)], [(0, 74, 2.5), (2.5, 72, .5), (3, 69, 1)], [(0, 70, 1), (1, 72, .5), (1.5, 74, 1), (2.5, 77, 1.5)], [(0, 76, 3), (3, 72, 1)],
         [(0, 76, 1), (1, 77, .5), (1.5, 79, 1), (2.5, 81, 1.5)], [(0, 77, 2.5), (2.5, 76, .5), (3, 74, 1)], [(0, 74, 1), (1, 72, 1), (2, 70, 1), (3, 69, 1)], [(0, 67, 3), (3, 70, 1)]]
    b = 90.5 / 36
    def extra(tr, at, bt):
        tr("cb").note(54.0, 4.0, 26, 90), tr("kit").note(54.0, 2.0, 36, 100)
        for n in (38, 57, 60, 65):
            tr("pad").note(55.6, 4.6, n, 34)
        coda([(72, .8), (74, .5), (76, .9), (77, 1.2), (76, 1.4), (74, 3.2)], 90.5 + b * 6, "gtr", (38, 57, 60, 65), 58)(tr, at, bt)
    plan = [(1, 5, R8, [("mel", "gtr", 66), ("chord", "pad", 32)]),
            (5, 11, [4, 5, 6, 7, 0, 1], [("mel", "flu", 72), ("bossa", "gtr", 64), ("bass", "bass", 66), ("samba", "pop", 74), ("chord", "pad", 38)]),
            (11, 17, [2, 3, 4, 5, 6, 7], [("mel", "flu", 78, 0, 6), ("mel", "gtr", 66), ("bossa", "steel", 60), ("bass", "bass", 74), ("samba", "pop", 84), ("run", "vcs", 50, -12), ("chord", "pad", 48)]),
            (17, 21, [0, 1, 2, 3], [("mel", "vln", 94, 0, 8), ("mel", "tpt", 80), ("mel", "flu", 74, 12), ("bossa", "gtr", 66), ("bass", "bass", 86), ("samba", "pop", 98), ("march", "tmp", 78), ("run", "vcs", 74, -12), ("chord", "hrn", 66), ("chord", "pad", 62)]),
            (21, 22, [4], []),
            (24, 28, [1, 2, 6, 7], [("mel", "gtr", 58), ("chord", "pad", 42), ("bass", "cb", 48)]),
            (28, 33, [0, 1, 4, 5, 6], [("mel", "vc", 78, -12), ("arp", "gtr", 48), ("chord", "pad", 48, 0, 10), ("bass", "cb", 58)]),
            (33, 36, [2, 6, 7], [("mel", "gtr", 60), ("mel", "vln", 56, 0, 10), ("chord", "pad", 50), ("bass", "cb", 56)]),
            (36, 42, [0, 1, 2, 3, 4, 7], full(-1))]
    return friend_ending(b, 4, [F, Dm, Gm, C7, Am, Dm, Bb, C7], M, plan, 124.0, extra)


def ending_superk_theme() -> tuple:
    """Una fanfarria de héroe, que en casa se toca bajito / A hero's fanfare, played softly once he's home"""
    Bb, F, Gm, Eb, Cm = (34, 58, 62, 65), (41, 57, 60, 65), (43, 58, 62, 67), (39, 58, 63, 67), (36, 55, 60, 63)
    M = [[(0, 65, .5), (.5, 70, 1), (1.5, 72, .5), (2, 74, 1), (3, 77, 1)], [(0, 77, 2), (2, 75, 1), (3, 74, 1)], [(0, 70, .5), (.5, 74, 1), (1.5, 75, .5), (2, 77, 1), (3, 82, 1)], [(0, 79, 3), (3, 77, 1)],
         [(0, 75, 1), (1, 74, .5), (1.5, 72, .5), (2, 75, 1), (3, 79, 1)], [(0, 77, 2), (2, 74, 1), (3, 70, 1)], [(0, 72, 1), (1, 74, 1), (2, 75, 1), (3, 74, 1)], [(0, 72, 3), (3, 69, 1)]]
    b = 2.675
    plan = [(1, 5, R8, [("mel", "cel", 60), ("arp", "harp", 44), ("chord", "pad", 32)]),
            (5, 10, [4, 5, 6, 7, 0], [("mel", "flu", 72), ("mel", "gtr", 58), ("run", "piz", 60), ("chord", "pad", 42), ("bass", "bass", 62), ("march", "tmp", 46)]),
            (10, 16, [2, 3, 4, 5, 6, 7], [("mel", "vc", 80, -12), ("mel", "hrn", 58, -12), ("arp", "harp", 54), ("chord", "pad", 50, 0, 8), ("chord", "cho", 40, 0, 12), ("bass", "cb", 62)]),
            (16, 21, [0, 1, 2, 3, 4], [("mel", "hrn", 96, 0), ("mel", "tpt", 84), ("run", "vln", 84), ("run", "vcs", 84, -12), ("chord", "tbn", 76, -12), ("march", "tmp", 98), ("bass", "cb", 88), ("chord", "pad", 58)]),
            (21, 26, [0, 1, 2, 3, 7], [("mel", "vln", 100, 0), ("mel", "tpt", 88), ("mel", "hrn", 84, -12), ("run", "vcs", 76, -12), ("chord", "cho", 70), ("chord", "tbn", 70, -12), ("march", "tmp", 90), ("bass", "cb", 86), ("arp", "harp", 66, 12)]),
            (26, 32, [2, 5, 4, 5, 6, 7], [("mel", "pno", 56), ("chord", "pad", 40), ("bass", "cb", 46), ("arp", "pno", 34)]),
            (32, 38, [5, 1, 2, 3, 4, 7], full(-1))]
    return friend_ending(b, 4, [Bb, F, Gm, Eb, Cm, Gm, Eb, F], M, plan, 122.0, coda([(65, .5), (70, .8), (72, .6), (74, 1.4), (72, 1.2), (70, 3.2)], b * 38, "cel", (31, 58, 62, 67), 58))


def ending_pinche_theme() -> tuple:
    """Un reloj de cocina: el mismo compás una y otra vez, con el cuchillo dando los pulsos / A kitchen clock: the same bar over and over, with the knife keeping the beat"""
    Dm, Gm, A7, F, C, Bb = (38, 57, 62, 65), (43, 58, 62, 67), (33, 57, 61, 64), (41, 57, 60, 65), (36, 55, 60, 64), (34, 58, 62, 65)
    M = [[(0, 69, .5), (.5, 70, .5), (1, 69, .5), (1.5, 67, .5), (2, 65, 1), (3, 64, 1)], [(0, 65, 2), (2, 69, 2)], [(0, 70, .5), (.5, 72, .5), (1, 70, .5), (1.5, 69, .5), (2, 67, 1), (3, 65, 1)], [(0, 64, 3), (3, 61, 1)],
         [(0, 72, .5), (.5, 74, .5), (1, 72, .5), (1.5, 70, .5), (2, 69, 1), (3, 67, 1)], [(0, 67, 2), (2, 72, 2)], [(0, 74, 1), (1, 72, .5), (1.5, 70, .5), (2, 69, 1), (3, 67, 1)], [(0, 69, 2), (2, 64, 1), (3, 61, 1)]]
    work = [("clock", "mar", 60), ("tick", "wood", 56), ("bass", "piz", 70)]
    ride = [("chord", "pad", 48), ("bass", "cb", 54)]
    plan = [(1, 6, R8, [("mel", "acc", 50), ("chord", "pad", 32)]),
            (6, 14, R8, [("mel", "acc", 72), ("mel", "cla", 54), ("run", "piz", 60), ("bass", "bass", 66), ("samba", "pop", 62), ("chord", "pad", 38)]),
            (14, 19, [0, 1, 2, 3, 7], [("mel", "cla", 68), ("run", "piz", 62), ("bass", "bass", 68), ("tick", "wood", 48), ("chord", "pad", 42)]),
            (19, 24, [0, 1, 2, 3, 0], [("mel", "acc", 62)] + work),
            (24, 27, [4, 6, 7], [("mel", "pno", 58)] + ride),
            (27, 30, [0, 2, 3], [("mel", "acc", 62), ("mel", "vc", 70, -12), ("chord", "pad", 44)] + work),
            (30, 33, [4, 6, 7], [("mel", "pno", 60), ("mel", "vln", 48)] + ride),
            (33, 36, [0, 2, 3], [("mel", "vln", 72), ("mel", "vc", 74, -12), ("chord", "pad", 52), ("march", "tmp", 58)] + work),
            (36, 39, [4, 6, 7], [("mel", "pno", 62), ("mel", "vln", 60), ("chord", "cho", 42)] + ride),
            (39, 43, [0, 1, 2, 3], [("mel", "vln", 78, 0, 14), ("mel", "vc", 78, -12), ("chord", "pad", 58, 0, 12), ("chord", "cho", 48, 0, 20), ("march", "tmp", 64, 0, 24)] + work),
            (43, 51, R8, full(-2) + [("clock", "mar", 92), ("clock", "piz", 84, 12), ("tick", "wood", 84)])]
    return friend_ending(2.0, 4, [Dm, Dm, Gm, A7, F, C, Bb, A7], M, plan, 126.0, coda([(69, .7), (70, .7), (69, .8), (67, 1.0), (65, 1.5), (64, 1.8), (62, 3.4)], 104.4, "acc", (38, 57, 62, 65), 58))


# Los que suenan una vez, sin bucle / The ones that play once, with no loop
ONCE = {"music_ending_" + n for n in ("alone", "stolk", "ad", "lilkey", "svinho", "superk", "pinche")}

THEMES = {"music_ending_alone": ending_alone_theme, "music_ending_stolk": ending_stolk_theme, "music_ending_ad": ending_ad_theme, "music_ending_lilkey": ending_lilkey_theme,
          "music_ending_svinho": ending_svinho_theme, "music_ending_superk": ending_superk_theme, "music_ending_pinche": ending_pinche_theme, "music_dream1": dream_theme, "music_boss": boss_theme, "music_chef": chef_boss_theme,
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
