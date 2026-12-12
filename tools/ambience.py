"""Fondos de ambiente en bucle para cada escenario, muy bajos, debajo de la música.
Looping ambience beds for each setting, very quiet, under the music.

Cada uno se dibuja dos veces seguidas y se queda la segunda vuelta con un fundido cruzado con la
primera, para que el bucle empalme sin clic.
Each one is drawn twice in a row and keeps the second pass crossfaded with the first, so the loop
joins without a click.
"""
import numpy as np
from make_audio import SR, noise, lp, hp, bp, stereo, reverb, bar, midi, thump

LEN = 16.0   # segundos de cada bucle / seconds per loop


def _seamless(x: np.ndarray, fade: float = 1.5) -> np.ndarray:
    """Cola sobre cabeza: el final se funde con el principio / Tail over head: the end fades into the start."""
    k = int(fade * SR)
    n = len(x) - k
    out = x[:n].copy()
    ramp = np.linspace(0, 1, k)
    if out.ndim == 2:
        ramp = ramp[:, None]
    out[:k] = out[:k] * ramp + x[n:] * (1 - ramp)
    return out


def _canvas(extra: float = 1.5) -> np.ndarray:
    return np.zeros((int((LEN + extra) * SR), 2))


def _put(buf: np.ndarray, sig: np.ndarray, at: float, pan: float = 0.0, gain: float = 1.0) -> None:
    s = stereo(sig, pan) if sig.ndim == 1 else sig
    i = int(at * SR)
    j = min(len(buf), i + len(s))
    buf[i:j] += s[: j - i] * gain


def _lfo(n: int, rate: float, depth: float, phase: float = 0.0) -> np.ndarray:
    t = np.arange(n) / SR
    return 1.0 - depth + depth * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t + phase))


def _tick(freq: float, amp: float) -> np.ndarray:
    n = int(0.03 * SR)
    x = bp(noise(0.03), freq * 0.7, freq * 1.4)[:n] * np.exp(-np.linspace(0, 9, n))
    return x * amp


def amb_bedroom() -> np.ndarray:
    """Dormitorio de noche: grillos tras la ventana, un despertador que hace tic-tac y el aire quieto.
    Bedroom at night: crickets past the window, an alarm clock ticking and still air."""
    rng = np.random.default_rng(11)
    buf = _canvas()
    n = len(buf)
    air = lp(noise(n / SR), 300)[:n] * 0.05
    buf += stereo(air)
    # Grillos: trinos cortos a 4,3-4,8 kHz en dos sitios / Crickets: short trills at 4.3-4.8 kHz from two spots
    for side, f0 in ((-0.6, 4400.0), (0.55, 4750.0)):
        at = rng.uniform(0, 1)
        while at < LEN + 1.0:
            chirp_n = int(0.16 * SR)
            t = np.arange(chirp_n) / SR
            pulses = (np.sin(2 * np.pi * 34 * t) > 0.2).astype(float)
            tone = np.sin(2 * np.pi * f0 * t) * pulses * np.hanning(chirp_n)
            _put(buf, tone, at, side, 0.035)
            at += rng.uniform(0.7, 1.4)
    # Tic-tac del despertador / Alarm clock tick-tock
    for i in range(int(LEN + 1)):
        _put(buf, _tick(3200 if i % 2 == 0 else 2600, 0.12), i + 0.25, 0.25)
    return _seamless(reverb(buf, 0.18, 0.5, tail=False))


def amb_living() -> np.ndarray:
    """Salón: el péndulo de un reloj de pared, la casa que cruje y un hilo de viento en la chimenea.
    Living room: a wall clock's pendulum, the house creaking and a thread of wind in the chimney."""
    rng = np.random.default_rng(23)
    buf = _canvas()
    n = len(buf)
    wind = bp(noise(n / SR), 180, 520)[:n] * _lfo(n, 0.07, 0.7) * 0.06
    buf += stereo(wind, -0.2)
    # Péndulo: tac grave y hueco cada segundo / Pendulum: a low hollow tock every second
    for i in range(int(LEN + 1)):
        tock = _tick(900 if i % 2 == 0 else 760, 0.14) + bar(midi(52 if i % 2 == 0 else 50), 0.25, 0.02, "wood", 0.6)[: int(0.03 * SR)]
        _put(buf, tock, i + 0.1, -0.35)
    # Crujidos de madera de vez en cuando / Wood creaks now and then
    for at in rng.uniform(1.0, LEN - 1.0, 3):
        k = int(0.35 * SR)
        t = np.arange(k) / SR
        f = 140 + 60 * np.sin(2 * np.pi * 3 * t)
        creak = np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * 37 * t) > 0) * np.hanning(k)
        _put(buf, bp(creak, 200, 1400), at, rng.uniform(-0.7, 0.7), 0.05)
    return _seamless(reverb(buf, 0.25, 0.8, tail=False))


def amb_school() -> np.ndarray:
    """Pasillo del colegio vacío: zumbido de fluorescentes, murmullo de clases lejanas, alguna taquilla.
    Empty school corridor: fluorescent hum, murmur of far-off classes, the odd locker."""
    rng = np.random.default_rng(37)
    buf = _canvas()
    n = len(buf)
    t = np.arange(n) / SR
    hum = (np.sin(2 * np.pi * 100 * t) * 0.5 + np.sin(2 * np.pi * 200 * t) * 0.25 + np.sin(2 * np.pi * 300 * t) * 0.12)
    hum = hum * _lfo(n, 0.11, 0.35) * 0.018 + bp(noise(n / SR), 2400, 6000)[:n] * 0.004
    buf += stereo(hum, 0.1)
    # Murmullo: ruido con forma de voces, muy apagado / Murmur: voice-shaped noise, heavily muffled
    murmur = bp(noise(n / SR), 260, 900)[:n] * _lfo(n, 1.7, 0.6) * _lfo(n, 0.13, 0.7, 1.0) * 0.05
    buf += stereo(lp(murmur, 1100), -0.5)
    # Una taquilla que se cierra lejos y pasos que se alejan / A locker shutting far off and steps going away
    for at in rng.uniform(1.0, LEN - 2.0, 2):
        clank = bp(noise(0.4), 300, 2400)[: int(0.4 * SR)] * np.exp(-np.linspace(0, 7, int(0.4 * SR))) * 0.4
        _put(buf, lp(clank, 1800), at, rng.uniform(-0.8, 0.8), 0.12)
    at = rng.uniform(2.0, LEN - 4.0)
    for k in range(6):
        _put(buf, lp(_tick(700, 0.5), 1200), at + k * 0.42, 0.6 - k * 0.1, 0.12 * (1 - k / 7))
    return _seamless(reverb(buf, 0.45, 1.6, tail=False))


def amb_city() -> np.ndarray:
    """Ciudad de noche: rumor de tráfico, viento entre edificios y un claxon muy lejos.
    City at night: traffic rumble, wind between buildings and a horn far away."""
    rng = np.random.default_rng(53)
    buf = _canvas()
    n = len(buf)
    rumble = lp(noise(n / SR), 160)[:n] * _lfo(n, 0.05, 0.4) * 0.12
    buf += stereo(rumble)
    wind = bp(noise(n / SR), 500, 1600)[:n] * _lfo(n, 0.09, 0.85, 2.0) * 0.035
    buf += stereo(wind, 0.4)
    # Coches que pasan: un soplo que sube y baja de lado a lado / Passing cars: a swell crossing side to side
    for at in rng.uniform(0.5, LEN - 3.0, 4):
        k = int(2.6 * SR)
        car = lp(noise(2.6), 700)[:k] * np.hanning(k) * 0.16
        pan = np.linspace(-0.8, 0.8, k) * rng.choice([-1, 1])
        s = np.stack([car * (1 - pan) * 0.5, car * (1 + pan) * 0.5], axis=1)
        _put(buf, s, at)
    at = rng.uniform(3.0, LEN - 3.0)
    k = int(0.5 * SR)
    tt = np.arange(k) / SR
    horn = (np.sin(2 * np.pi * 330 * tt) + np.sin(2 * np.pi * 415 * tt)) * np.hanning(k)
    _put(buf, lp(horn, 900), at, -0.6, 0.02)
    return _seamless(reverb(buf, 0.35, 1.8, tail=False))


def amb_rain() -> np.ndarray:
    """Lluvia de peli negra sobre el asfalto, con canalones y un trueno lejano.
    Film-noir rain on asphalt, with gutters and a distant thunder roll."""
    rng = np.random.default_rng(71)
    buf = _canvas()
    n = len(buf)
    sheet = hp(bp(noise(n / SR), 900, 7000), 600)[:n] * _lfo(n, 0.06, 0.25) * 0.09
    buf += stereo(sheet)
    # Gotas sueltas y canalones / Loose drops and gutters
    for at in rng.uniform(0, LEN + 1.0, 140):
        _put(buf, _tick(rng.uniform(1800, 5200), rng.uniform(0.05, 0.16)), at, rng.uniform(-0.9, 0.9))
    gutter = bp(noise(n / SR), 300, 1100)[:n] * _lfo(n, 2.3, 0.5) * 0.03
    buf += stereo(gutter, -0.6)
    at = rng.uniform(4.0, LEN - 5.0)
    roll = lp(noise(4.0), 120)[: int(4.0 * SR)] * np.exp(-np.linspace(0, 3.5, int(4.0 * SR))) * 0.5
    _put(buf, roll + thump(45, 4.0, 0.15, 1.5)[: len(roll)], at, 0.3)
    return _seamless(reverb(buf, 0.3, 1.4, tail=False))


AMB = {
    "amb_bedroom": (amb_bedroom, 0.3),
    "amb_living": (amb_living, 0.3),
    "amb_school": (amb_school, 0.3),
    "amb_city": (amb_city, 0.35),
    "amb_rain": (amb_rain, 0.35),
}


def render(only: set, save) -> None:
    for name, (fn, peak) in AMB.items():
        if not only or name in only:
            save(name, fn(), peak, room=0)
