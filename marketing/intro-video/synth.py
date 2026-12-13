"""Small synth toolkit shared by compose_music.py and sfx.py (numpy + scipy only)."""
import wave

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
rng = np.random.default_rng(23)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, f, order=2):
    return sosfilt(butter(order, min(f, SR / 2 - 100), "low", fs=SR, output="sos"), x, axis=-1)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x, axis=-1)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, min(hi, SR / 2 - 100)], "band", fs=SR, output="sos"), x, axis=-1)


def bus(seconds):
    return np.zeros((2, int(seconds * SR)))


def put(b, sig, start, gain=1.0, pan=0.0):
    """Add mono (n,) or stereo (2, n) sig into bus b at start seconds."""
    s = int(round(start * SR))
    N = b.shape[1]
    if s >= N or s < 0:
        return
    if sig.ndim == 1:
        sig = np.stack([sig * np.sqrt(1 - pan), sig * np.sqrt(1 + pan)])
    n = min(sig.shape[1], N - s)
    b[:, s : s + n] += sig[:, :n] * gain


def tvec(dur):
    return np.arange(int(dur * SR)) / SR


def adsr(n, a, d, s, r):
    t = np.arange(n) / SR
    tot = n / SR
    e = np.where(t < a, t / max(a, 1e-4), np.where(t < a + d, 1 - (1 - s) * (t - a) / max(d, 1e-4), s))
    return e * np.clip((tot - t) / max(r, 1e-4), 0, 1)


def saw(f, n, ph0=0.0):
    """Band-limited (polyBLEP) saw; f may be a scalar or a per-sample array."""
    dt = np.broadcast_to(np.asarray(f, float) / SR, (n,))
    ph = (ph0 + np.cumsum(dt)) % 1.0
    y = 2 * ph - 1
    a = ph < dt
    x = ph[a] / dt[a]
    y[a] -= x + x - x * x - 1
    b = ph > 1 - dt
    x = (ph[b] - 1) / dt[b]
    y[b] -= x * x + x + x + 1
    return y


def supersaw(m, dur, voices=7, spread=0.22, cut=(900, 7000), fenv=0.12, bright=1.0):
    """Detuned saws split L/R with a filter envelope (dark/bright crossfade)."""
    n = int(dur * SR)
    L, R = np.zeros(n), np.zeros(n)
    for v in range(voices):
        det = (v - (voices - 1) / 2) / ((voices - 1) / 2) * spread
        w = saw(hz(m + det), n, rng.random())
        (L if v % 2 else R)[:] += w
        if v == voices // 2:
            L += w * 0.5
            R += w * 0.5
    st = np.stack([L, R]) / voices
    k = np.exp(-np.arange(n) / SR / fenv)
    return lp(st, cut[0]) * (1 - k) + lp(st, cut[1] * bright) * k


def pluck(m, dur=0.3, decay=9.0):
    t = tvec(dur)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t + 1.5 * np.exp(-t * 14) * np.sin(2 * np.pi * 2 * f * t))
    return s * np.exp(-t * decay) * np.minimum(1, t / 0.002)


def pad(m, dur):
    t = tvec(dur)
    out = np.zeros(len(t))
    for det in (-0.08, 0.0, 0.08):
        for h in range(1, 9):
            out += np.sin(2 * np.pi * hz(m + det) * h * t + h * 1.3) / h
    return lp(out, 1600) * adsr(len(t), 0.5, 0.3, 0.8, 0.6)


def kick(punch=1.0):
    t = tvec(0.45)
    body = np.sin(2 * np.pi * np.cumsum(46 + 160 * np.exp(-t * 30)) / SR) * np.exp(-t * 6.0)
    click = hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 400) * 0.7
    return np.tanh(2.6 * punch * (body + click)) * 0.9


def clap():
    t = tvec(0.4)
    noise = hp(lp(rng.standard_normal(len(t)), 7500), 1000)
    e = np.exp(-t * 15) + sum(((t >= k * 0.009) * np.exp(-np.maximum(t - k * 0.009, 0) * 260)) for k in range(3)) * 0.5
    return noise * e + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28) * 0.6


def snare():
    t = tvec(0.2)
    return hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 30) + np.sin(2 * np.pi * 210 * t) * np.exp(-t * 35) * 0.5


def hat(open_=False):
    t = tvec(0.3 if open_ else 0.06)
    return hp(rng.standard_normal(len(t)), 8000, 4) * np.exp(-t * (11 if open_ else 75))


def crash(dur=3.0):
    t = tvec(dur)
    s = np.stack([hp(rng.standard_normal(len(t)), 4500), hp(rng.standard_normal(len(t)), 4500)])
    return lp(s, 13000) * np.exp(-t * 1.6)


def boom(dur=2.5, f0=36):
    t = tvec(dur)
    return np.sin(2 * np.pi * np.cumsum(f0 + 70 * np.exp(-t * 5)) / SR) * np.exp(-t * 1.9)


def riser(dur, top=1600):
    t = tvec(dur)
    x = t / t[-1]
    noise = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    for i, idx in enumerate(np.array_split(np.arange(len(t)), 40)):
        out[idx] = hp(lp(noise[idx], 500 + i * 300), 200)
    tone = np.sin(2 * np.pi * np.cumsum(220 + top * x**2) / SR) * 0.25
    return (out * 0.8 + tone) * x**2


def reverb(b, seconds=2.0, decay=2.6, amount=0.25):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = lp(np.stack([rng.standard_normal(n), rng.standard_normal(n)]) * np.exp(-t * decay), 6000)
    ir[:, : int(0.012 * SR)] = 0
    wet = np.stack([fftconvolve(b[0], ir[0])[: b.shape[1]], fftconvolve(b[1], ir[1])[: b.shape[1]]])
    wet = hp(wet, 250)
    return wet * amount * np.max(np.abs(b)) / (np.max(np.abs(wet)) + 1e-9)


def write(path, b, peak=0.92):
    b = b / (np.max(np.abs(b)) + 1e-9) * peak
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((b.T * 32767).astype(np.int16).tobytes())
