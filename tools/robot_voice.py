"""Voz robótica para la música de Evil Ad: palabras sueltas («Kroker», «Buy», «Money»...) dichas por
eSpeak NG, un sintetizador de voz clásico por fórmulas (no es IA), y procesadas para sonar a robot:
monótona, afinada con la canción, doblada una octava abajo, con modulación en anillo, 8 bits y un
eco corto. eSpeak NG solo se usa como herramienta para generar el audio; no va con el juego.
Robotic voice for Evil Ad's music: single words ("Kroker", "Buy", "Money"...) spoken by eSpeak
NG, a classic rule-based speech synthesiser (not AI), and processed to sound robotic: monotone,
tuned to the song, doubled an octave below, ring-modulated, 8-bit and with a short echo. eSpeak NG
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


def robot(text: str, pitch: int = 30, rate: int = 130, amp: float = 1.0) -> np.ndarray:
    """La palabra con el tratamiento de robot malvado / The word with the evil-robot treatment"""
    x = speak(text, pitch, rate)
    t = np.arange(len(x)) / SR
    # Modulación en anillo a medias: el «zumbido» metálico / Half ring modulation: the metallic buzz
    x = x * (0.55 + 0.45 * np.sin(2 * np.pi * 70.0 * t))
    board = pb.Pedalboard([
        pb.HighpassFilter(120),
        pb.Bitcrush(bit_depth=8),
        pb.Resample(target_sample_rate=16000, quality=pb.Resample.Quality.ZeroOrderHold),
        pb.Chorus(rate_hz=0.8, depth=0.15, mix=0.35),
    ])
    hi = board(np.stack([x, x]).copy(), SR)
    low = pb.Pedalboard([pb.PitchShift(semitones=-12), pb.LowpassFilter(2500)])(np.stack([x, x]).copy(), SR)
    y = hi * 0.8 + low * 0.7
    y = pb.Pedalboard([pb.Delay(delay_seconds=0.11, feedback=0.25, mix=0.2), pb.Limiter(threshold_db=-3.0)])(y, SR)
    y = y.T
    y /= float(np.max(np.abs(y))) or 1.0
    k = int(SR * 0.01)
    y[-k:] *= np.linspace(1, 0, k)[:, None]
    return (y * amp).astype(np.float32)
