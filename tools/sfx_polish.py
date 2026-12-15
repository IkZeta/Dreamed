"""Acabado de estudio para los efectos de sonido, con Pedalboard: limpia graves que no se oyen,
redondea los agudos que pican, comprime un poco para que peguen sin subir el volumen y añade una
sala pequeña común, para que todos suenen en el mismo sitio.
Studio finish for the sound effects, with Pedalboard: cleans inaudible lows, rounds off harsh
highs, compresses a little so they hit without getting louder and adds a small shared room, so
they all sound like they're in the same place.

Uso / Usage:  python3 tools/sfx_polish.py [--out CARPETA] [nombre ...]
Sin --out reescribe los .wav de assets/audio/ / Without --out it rewrites assets/audio/*.wav
"""
import argparse
from pathlib import Path

import numpy as np
import pedalboard as pb
from scipy.io import wavfile

AUDIO = Path(__file__).resolve().parent.parent / "assets" / "audio"

# Los más frecuentes (los primeros que se pulieron) / The most frequent ones (the first polished)
ACT1 = ["hit", "hit_b", "hit_c", "swing", "swing_b", "pillow", "kick", "zap", "pickup", "chime",
        "hurt", "foox_die", "spawn", "puff", "land", "ricochet", "reality"]
# Bucles: se pulen como si ya sonaran en bucle, sin cola ni recorte / Loops: polished as if already looping, no tail or trim
LOOPS = {"fire", "vacuum"}
# Sintonías: se tocan con instrumentos de verdad en resample_themes.jingle (ya llevan su acabado)
# Jingles: played on real instruments in resample_themes.jingle (they already carry their finish)
JINGLES = ["level_up", "dream_clear", "win", "lose", "act_clear", "streak", "mastery", "deal_won",
           "deal_lost", "page_pickup", "sheep_count", "astral"]


def all_effects() -> list:
    """Todos los efectos: ni música, ni ambientes, ni leitmotivs, ni sintonías (los bucles sí)
    Every effect: no music, ambiences, leitmotifs or jingles (loops yes)"""
    return sorted(p.stem for p in AUDIO.glob("*.wav")
                  if not p.stem.startswith(("amb_", "giver_", "music")) and p.stem not in JINGLES)


def chain(sr: int) -> pb.Pedalboard:
    return pb.Pedalboard([
        pb.HighpassFilter(55),
        # Quita el "pinchazo" de 3-4 kHz, que es lo que cansa al oír cien golpes por oleada
        # Takes off the 3-4 kHz "sting", which is what tires the ear over a hundred hits per wave
        pb.PeakFilter(cutoff_frequency_hz=3400, gain_db=-3.0, q=1.1),
        pb.HighShelfFilter(cutoff_frequency_hz=9000, gain_db=-2.5),
        pb.LowShelfFilter(cutoff_frequency_hz=180, gain_db=1.5),
        pb.Compressor(threshold_db=-20, ratio=2.5, attack_ms=4, release_ms=90),
        # Toque retro, como la música: 26 kHz y 12 bits / Retro touch, like the music: 26 kHz and 12 bits
        pb.Resample(target_sample_rate=26000, quality=pb.Resample.Quality.Linear),
        pb.Bitcrush(bit_depth=12),
        pb.Reverb(room_size=0.22, damping=0.7, wet_level=0.07, dry_level=1.0, width=0.8),
        pb.Limiter(threshold_db=-1.5, release_ms=60),
    ])


def polish(src: Path, dst: Path) -> None:
    sr, x = wavfile.read(src)
    f = x.astype(np.float32) / 32768.0
    if f.ndim == 1:
        f = f[:, None]
    peak_in = float(np.max(np.abs(f))) or 1.0
    if src.stem in LOOPS:
        # Tres vueltas seguidas y nos quedamos con la del medio: la sala y los filtros ya vienen
        # «sonando» de la vuelta anterior y el empalme sigue limpio
        # Three laps in a row, keep the middle one: the room and filters are already "ringing"
        # from the previous lap and the seam stays clean
        n = len(f)
        y = chain(sr)(np.concatenate([f, f, f]).T.copy(), sr).T[n: 2 * n]
        rms = lambda a: float(np.sqrt(np.mean(a ** 2))) or 1e-9
        y = y * min(rms(f) / rms(y) * 1.1, peak_in / (float(np.max(np.abs(y))) or 1.0))
        wavfile.write(dst, sr, (np.clip(y, -1, 1) * 32767).astype(np.int16))
        return
    # Un poco de cola para la sala / A bit of tail for the room
    pad = np.zeros((int(sr * 0.25), f.shape[1]), np.float32)
    y = chain(sr)(np.concatenate([f, pad]).T.copy(), sr).T
    # Recorta el silencio final y deja el volumen percibido igual que el original (sin pasar su pico)
    # Trim the trailing silence and keep the perceived loudness the same as the original (without exceeding its peak)
    loud = np.where(np.max(np.abs(y), axis=1) > 1e-4)[0]
    y = y[: (loud[-1] + 1 if len(loud) else len(y))]
    fade = min(len(y) // 4, int(sr * 0.02))
    y[-fade:] *= np.linspace(1, 0, fade)[:, None]
    def rms(a: np.ndarray) -> float:
        return float(np.sqrt(np.mean(a ** 2))) or 1e-9
    y = y * min(rms(f) / rms(y) * 1.1, peak_in / (float(np.max(np.abs(y))) or 1.0))
    dst.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(dst, sr, (np.clip(y, -1, 1) * 32767).astype(np.int16))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ap.add_argument("names", nargs="*")
    a = ap.parse_args()
    out = Path(a.out) if a.out else AUDIO
    for n in a.names or all_effects():
        src = AUDIO / f"{n}.wav"
        if src.exists():
            polish(src, out / f"{n}.wav")
            print(n)


if __name__ == "__main__":
    main()
