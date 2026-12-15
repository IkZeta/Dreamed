"""Voz robótica para la música de Evil Ad: palabras sueltas («Kroker», «Buy», «Money»...) dichas por
eSpeak NG, un sintetizador de voz clásico por fórmulas (no es IA), y procesadas para sonar a robot:
pasadas por un vocoder sobre un acorde afinado con la canción (el efecto clásico de voz de robot)
y un eco corto. eSpeak NG solo se usa como herramienta para generar el audio; no va con el juego.
Robotic voice for Evil Ad's music: single words ("Kroker", "Buy", "Money"...) spoken by eSpeak
NG, a classic rule-based speech synthesiser (not AI), and processed to sound robotic: run
through a vocoder over a chord tuned to the song (the classic robot-voice effect) and a short echo. eSpeak NG
is only used as a tool to generate the audio; it doesn't ship with the game.

Necesita / Needs:  pip install espeakng-loader pedalboard
"""
import ctypes

import numpy as np
import pedalboard as pb

import make_audio

SR = make_audio.SR
_lib = None
_rate = 22050
_chunks: list = []


def _init():
    global _lib, _rate
    if _lib is not None:
        return
    import espeakng_loader
    _lib = ctypes.cdll.LoadLibrary(espeakng_loader.get_library_path())
    _lib.espeak_Initialize.restype = ctypes.c_int
    # AUDIO_OUTPUT_SYNCHRONOUS = 0x02: el audio vuelve por el callback / audio comes back through the callback
    _rate = _lib.espeak_Initialize(2, 0, espeakng_loader.get_data_path().encode(), 0)
    CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)

    def cb(wav, n, _events):
        if n > 0:
            _chunks.append(np.ctypeslib.as_array(wav, shape=(n,)).copy())
        return 0

    _init.cb = CB(cb)  # que no se lo lleve el recolector / keep it from being garbage-collected
    _lib.espeak_SetSynthCallback(_init.cb)


def speak(text: str, pitch: int = 30, rate: int = 140, voice: str = "en") -> np.ndarray:
    """Dice un texto y devuelve audio mono a SR / Says a text, returns mono audio at SR"""
    _init()
    _lib.espeak_SetVoiceByName(voice.encode())
    _lib.espeak_SetParameter(1, rate, 0)    # velocidad / rate
    _lib.espeak_SetParameter(3, pitch, 0)   # tono / pitch
    _lib.espeak_SetParameter(4, 0, 0)       # rango 0: monótona, de robot / range 0: monotone, robotic
    _chunks.clear()
    b = text.encode() + b"\0"
    _lib.espeak_Synth(b, len(b), 0, 1, 0, 0, None, None)
    _lib.espeak_Synchronize()
    x = np.concatenate(_chunks).astype(np.float32) / 32768.0 if _chunks else np.zeros(1, np.float32)
    # A la frecuencia del juego / To the game's sample rate
    n = int(len(x) * SR / _rate)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def _bands(lo: float = 120.0, hi: float = 7500.0, n: int = 22) -> list:
    edges = np.geomspace(lo, hi, n + 1)
    return list(zip(edges[:-1], edges[1:]))


def vocoder(mod: np.ndarray, carrier: np.ndarray, noise_mix: float = 0.35) -> np.ndarray:
    """Vocoder de canales: la voz (moduladora) da forma, banda a banda, a un acorde sintetizado
    (portadora). Es el efecto clásico de voz de robot que canta afinada.
    Channel vocoder: the voice (modulator) shapes, band by band, a synthesised chord (carrier). It's
    the classic robot voice that sings in tune."""
    from scipy.signal import butter, sosfilt
    n = min(len(mod), len(carrier))
    mod, carrier = mod[:n], carrier[:n]
    noise = np.random.default_rng(3).standard_normal(n).astype(np.float32) * 0.3
    env_sos = butter(2, 60.0, "low", fs=SR, output="sos")
    out = np.zeros(n, np.float32)
    for lo, hi in _bands():
        sos = butter(2, [lo, hi], "band", fs=SR, output="sos")
        env = sosfilt(env_sos, np.abs(sosfilt(sos, mod)))
        c = sosfilt(sos, carrier)
        if lo > 3500:
            # Las consonantes (s, ch, k) viven arriba: ahí entra ruido para que se entiendan
            # Consonants (s, ch, k) live up high: noise goes in there so they're understood
            c = c * (1.0 - noise_mix) + sosfilt(sos, noise) * noise_mix * 3.0
        out += (c * env).astype(np.float32)
    return out


def _carrier(keys: list, dur: float) -> np.ndarray:
    """Acorde de dientes de sierra un pelín desafinados, para que suene ancho y vivo
    A chord of slightly detuned sawtooths, so it sounds wide and alive"""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros(len(t))
    for k in keys:
        f = make_audio.midi(k)
        for det in (-0.004, 0.004):
            ph = (f * (1 + det) * t) % 1.0
            out += (2.0 * ph - 1.0)
    return (out / (len(keys) * 2)).astype(np.float32)


def robot(text: str, keys: list, rate: int = 130, voice: str = "es", amp: float = 1.0) -> np.ndarray:
    """La palabra cantada por un robot: vocoder sobre un acorde afinado con la canción
    The word sung by a robot: vocoder over a chord tuned to the song"""
    x = speak(text, 40, rate, voice)
    x = x / (float(np.max(np.abs(x))) or 1.0)
    y = vocoder(x, _carrier(keys, len(x) / SR + 0.05))
    y = y / (float(np.max(np.abs(y))) or 1.0)
    st = np.stack([y, y])
    st = pb.Pedalboard([
        pb.HighpassFilter(140),
        pb.PeakFilter(cutoff_frequency_hz=2500, gain_db=2.0, q=0.8),   # que se entienda / intelligibility
        pb.LowpassFilter(9000),
        pb.Chorus(rate_hz=0.6, depth=0.12, mix=0.3),
        pb.Compressor(threshold_db=-14, ratio=3.0, attack_ms=3, release_ms=80),
        pb.Delay(delay_seconds=0.13, feedback=0.2, mix=0.15),
        pb.Limiter(threshold_db=-2.0),
    ])(st.copy(), SR).T
    st /= float(np.max(np.abs(st))) or 1.0
    k = int(SR * 0.015)
    st[-k:] *= np.linspace(1, 0, k)[:, None]
    return (st * amp).astype(np.float32)
