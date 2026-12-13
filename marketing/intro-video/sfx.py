"""Sound effects matched to the on-screen motion in scenes.html (whooshes, landings, clicks, pops,
typing, the pen, chimes). Times are scene start + the scene-local time used in scenes.html DRAW[].
Usage: python3 sfx.py out/sfx.wav"""
import sys

import numpy as np

from synth import SR, adsr, boom, bp, bus, hp, lp, put, rng, tvec, write

DUR = 60.0
S = [0, 6.5, 13.5, 18.5, 25.5, 33.0, 42.0, 49.0, 55.0]  # scene starts
B = bus(DUR)


def whoosh(dur=0.5, up=True):
    t = tvec(dur)
    x = t / t[-1]
    n = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    for i, idx in enumerate(np.array_split(np.arange(len(t)), 24)):
        p = i / 23 if up else 1 - i / 23
        out[idx] = bp(n[idx], 300 + 2500 * p, 900 + 6000 * p)
    env = np.sin(np.pi * x) ** 1.5
    return np.stack([out * env * (1 - 0.6 * x), out * env * (0.4 + 0.6 * x)])


def thud():
    t = tvec(0.35)
    return np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 25)) / SR) * np.exp(-t * 14) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 40) * 0.4


def pop(f=900):
    t = tvec(0.09)
    return np.sin(2 * np.pi * np.cumsum(f * (0.45 + 0.55 * np.exp(-t * 60))) / SR) * np.exp(-t * 45)


def click():
    t = tvec(0.03)
    return hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 500) + np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 300) * 0.5


def tick(f=1500):
    t = tvec(0.04)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 120)


def key():
    t = tvec(0.025)
    return bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 350) * (0.6 + 0.4 * rng.random())


def chime():
    t = tvec(1.2)
    s = np.zeros(len(t))
    for f, d in ((1046.5, 0.0), (1568.0, 0.08), (2093.0, 0.16)):
        tt = np.maximum(t - d, 0)
        s += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 4.5) * (t >= d)
    return s * 0.5


def shimmer(dur=0.9):
    t = tvec(dur)
    s = sum(np.sin(2 * np.pi * np.cumsum(np.full(len(t), f) * (1 + 0.6 * t / dur)) / SR + p) for f, p in ((2200, 0), (2800, 1), (3500, 2)))
    return s * np.sin(np.pi * t / dur) * 0.25


def sweep(dur, f0=400, f1=1300):
    t = tvec(dur)
    return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / dur) / SR) * adsr(len(t), 0.05, 0.1, 0.8, 0.1) * 0.35


def pen(dur):
    t = tvec(dur)
    n = bp(rng.standard_normal(len(t)), 2000, 7000)
    return n * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6 * t))) * adsr(len(t), 0.03, 0.1, 1, 0.08) * 0.5


def impact():
    t = tvec(1.0)
    return boom(1.0, 42) + hp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 12) * 0.5


# transitions: a whoosh rising into each cut, an impact on it
for c in S[1:]:
    put(B, whoosh(0.45), c - 0.42, 0.5)
    put(B, impact(), c, 0.35)

# 1 · complaint
a = S[0]
for i in range(5):
    put(B, whoosh(0.3), a + 0.1 + i * 0.16, 0.12)
put(B, whoosh(0.4, up=False), a + 2.4, 0.35)
put(B, thud(), a + 3.05, 0.8)
put(B, pop(700), a + 3.55, 0.5)
for k in range(6):  # clock ticks while the timer runs
    put(B, tick(1700 if k % 2 else 1300), a + 3.6 + k * 0.5, 0.25)

# 2 · spreadsheets
a = S[1]
for i in range(14):
    put(B, pop(500 + 600 * rng.random()), a + 0.15 + 1.3 * rng.random(), 0.18, pan=rng.uniform(-0.8, 0.8))
put(B, whoosh(0.5), a + 1.8, 0.25)
put(B, pop(800), a + 2.75, 0.45)
for k in range(1, 6):  # day counter flips
    put(B, tick(1100), a + 3.0 + 0.6 * k, 0.4)
    put(B, click(), a + 3.0 + 0.6 * k, 0.3)

# 3 · reveal
a = S[2]
put(B, sweep(0.6, 300, 1500), a, 0.25)
put(B, impact(), a + 0.72, 0.5)
put(B, shimmer(1.4), a + 0.75, 0.6)
put(B, whoosh(0.5), a + 2.0, 0.2)

# 4 · connect
a = S[3]
put(B, whoosh(0.5), a + 0.2, 0.35)
put(B, thud(), a + 0.6, 0.7)
put(B, pop(900), a + 0.95, 0.4)
put(B, click(), a + 1.6, 0.8)
put(B, whoosh(1.0), a + 1.6, 0.3)
put(B, thud(), a + 2.65, 0.6)
put(B, sweep(1.2, 500, 1400), a + 2.8, 0.4)
put(B, chime(), a + 4.0, 0.55)
for i in range(4):
    put(B, pop(1000 + 120 * i), a + 4.35 + i * 0.25, 0.35, pan=0.5)

# 5 · trace
a = S[4]
put(B, whoosh(0.5), a + 0.1, 0.35)
put(B, thud(), a + 0.5, 0.7)
put(B, pop(600), a + 0.35, 0.4)
for i in range(3):
    put(B, pop(800 + 100 * i), a + 0.95 + i * 0.15, 0.35)
for i in range(36):  # leaves popping along the tree
    put(B, pop(1100 + 300 * rng.random()), a + 1.65 + (i // 12) * 0.25 + (i % 12) * 0.05, 0.08, pan=0.3)
put(B, whoosh(0.5), a + 1.0, 0.25)
t = a + 1.6  # counter rolling: ticks slowing down as it eases out
while t < a + 4.4:
    put(B, tick(2000), t, 0.12)
    t += 0.03 + 0.12 * ((t - a - 1.6) / 2.8) ** 2
for i in range(3):
    put(B, pop(900 + 150 * i), a + 4.25 + i * 0.3, 0.4)

# 6 · draft
a = S[5]
put(B, whoosh(0.5), a + 0.1, 0.35)
put(B, thud(), a + 0.5, 0.7)
put(B, click(), a + 1.6, 0.8)
put(B, shimmer(1.0), a + 1.75, 0.5)
for i in range(5):  # typing, then the citation pops
    st = a + 2.0 + i * 1.3
    t = st
    while t < st + 1.0:
        put(B, key(), t, 0.22, pan=rng.uniform(-0.3, 0.3))
        t += 0.035 + 0.03 * rng.random()
    put(B, pop(1200), st + 1.05, 0.4, pan=0.5)

# 7 · decide
a = S[6]
put(B, whoosh(0.5), a + 0.1, 0.35)
put(B, thud(), a + 0.5, 0.7)
for i, tt in enumerate((1.4, 2.0, 2.6)):
    put(B, click(), a + tt, 0.7)
    put(B, pop(900 + 150 * i), a + tt + 0.02, 0.4)
put(B, pen(1.2), a + 3.0, 0.5)
put(B, click(), a + 4.75, 0.8)
put(B, chime(), a + 4.9, 0.7)

# 8 · trust carousel
a = S[7]
for i in range(5):
    put(B, pop(800 + 80 * i), a + 0.45 + i * 0.18, 0.35, pan=-0.4 + 0.2 * i)
put(B, whoosh(3.6), a + 2.0, 0.2)

# 9 · close
a = S[8]
put(B, shimmer(1.2), a, 0.5)
for i in range(4):
    put(B, whoosh(0.25), a + 0.4 + i * 0.16, 0.1)
put(B, pop(900), a + 1.7, 0.4)
put(B, click(), a + 3.05, 0.8)
put(B, chime(), a + 3.1, 0.5)

write(sys.argv[1], B, peak=0.8)
print("wrote", sys.argv[1])
