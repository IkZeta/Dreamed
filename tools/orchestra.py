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

    def note(self, t: float, dur: float, key: int, vel: int) -> None:
        self.notes.append((t, dur, key, vel))


def render(track: Track, length: float, sf2: str) -> np.ndarray:
    """Toca una pista con el banco y devuelve audio estéreo / Plays one track with the bank, returns stereo audio."""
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
        pb.LowShelfFilter(cutoff_frequency_hz=120, gain_db=1.5),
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
        doubled.append(t2)
    x = mixdown(doubled, length * 2 + 4.0, sf2, **kw)
    n = int(length * SR)
    return x[n: 2 * n].copy()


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
    """Jefe del acto 1 (los muebles despiertan): mismas notas que la versión sintetizada. Pulso de
    timbal y bombo de orquesta, cuerdas en staccato, trompas que avisan, marimba inquieta y la
    melodía en arpa; urgente pero sin estridencias.
    Act 1 boss (the furniture wakes): same notes as the synthesised version. A timpani and concert
    bass drum pulse, staccato strings, warning horns, an uneasy marimba and the melody on harp;
    urgent but never shrill."""
    beat = 60.0 / 100
    bar_len = beat * 4
    roots = [38, 38, 34, 36, 38, 41, 34, 33]
    melody = [62, 61, 58, 57, 62, 65, 64, 61, 62, 65, 69, 68, 65, 62, 61, 57]
    bars = 16

    def build():
        pad = Track(STRINGS_SLOW, pan=0.0, gain_db=-9.0, lp=5000, human=0.0)
        stacc = Track(45, pan=-0.25, gain_db=-5.0, lp=7000, human=0.006)    # pizzicato
        timp = Track(47, pan=0.0, gain_db=-8.0, human=0.004)                # timbales / timpani
        kit = Track(48, pan=0.1, gain_db=-12.0, drums=True, human=0.004)    # kit orquestal / orchestra kit
        horns = Track(60, pan=-0.15, gain_db=-9.0, lp=4500, human=0.0)      # trompas / french horns
        marimba = Track(MARIMBA, pan=0.0, gain_db=-8.0, lp=9000)
        lead = Track(HARP, pan=0.2, gain_db=-3.0)
        chip = Track(SQUARE_LEAD, pan=0.0, gain_db=-18.0, lp=5000)
        for i in range(bars):
            r = roots[i % 8]
            s = i * bar_len
            for n in (r + 12, r + 15, r + 19):
                pad.note(s, bar_len + 0.2, n, 58)
            for b in range(4):
                timp.note(s + b * beat, beat * 0.9, r if r >= 40 else r + 12, 76 if b == 0 else 58)
                stacc.note(s + b * beat, beat * 0.5, r + 12, 70)
            for b in (1, 3):
                kit.note(s + b * beat, 0.2, 38, 46)          # caja de concierto / concert snare
            for k in range(8):
                kit.note(s + k * beat / 2 + beat / 4, 0.1, 42, 22)
            for b in (0.5, 1.5, 2.75, 3.5):
                marimba.note(s + b * beat, beat * 0.8, r + 24 + (3 if (i + int(b)) % 2 else 0), 72)
            if i % 4 == 0:
                for n in (r + 12, r + 15, r + 18):
                    horns.note(s, beat * 1.6, n, 70)
        for k, n in enumerate(melody):
            lead.note(k * bar_len + beat * 0.5, bar_len * 0.9, n, 84)
            chip.note(k * bar_len + beat * 0.5, beat * 2.5, n, 62)
        return [pad, stacc, timp, kit, horns, marimba, lead, chip]

    return build, bar_len * bars, dict(room=0.6, wet=0.22)


THEMES = {"music_dream1": dream_theme, "music_boss": boss_theme}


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
        x = loop(build, length, a.sf2, **kw)
        make_audio.save(name, x, peak=0.6, room=0.0)


if __name__ == "__main__":
    main()
