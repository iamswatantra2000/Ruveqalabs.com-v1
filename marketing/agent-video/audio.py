"""Score and sound effects for the 30 s Quality agent film (120 bpm: beat 0.5 s, bar 2 s).
The emotional arc follows scenes.html (film seconds = timeline seconds × 1.25):
  0-4    tension: low drone, heartbeat, a clock ticking, a riser, one beat of silence
  4-8    meet the agent: the groove arrives, warm pads in A minor
  8-10   the question: the groove pulls back, a snare build
  10-17  the answer: full groove, bass, hook, gentle pump
  17-19  the numbers: two big hits
  19-21  the trap question: breakdown, held breath
  21-25  no blame: the key lifts to C major, brighter, relief
  25-30  end card: three hits, then a held C major chord that fades
Usage: python3 audio.py out/music.wav out/sfx.wav"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "intro-video"))
from synth import (SR, adsr, boom, bp, bus, clap, crash, hat, hp, hz, kick, lp, pad, pluck, put, reverb, riser, rng,  # noqa: E402
                   saw, snare, supersaw, tvec, write)

DUR, BEAT, BAR = 30.0, 0.5, 2.0
S16 = BEAT / 4
N = int(DUR * SR)
M, D = bus(DUR), bus(DUR)
K, C, HC, HO, SN = kick(0.85), clap(), hat(), hat(True), snare()
pump_times = []

MINOR = [([57, 60, 64], 45), ([53, 57, 60], 41), ([48, 52, 55], 48), ([55, 59, 62], 43)]  # Am F C G
MAJOR = [([48, 52, 55], 48), ([55, 59, 62], 43), ([53, 57, 60], 41), ([48, 52, 55], 48)]  # C G F C
HOOK = [(0, 76), (3, 79), (6, 81), (8, 79), (10, 76), (12, 74), (14, 72)]


def bass(m, dur, cut=600):
    n = int(dur * SR)
    r = np.tanh(1.6 * (saw(hz(m), n) + saw(hz(m) * 1.006, n, 0.4)))
    return lp(r, cut) * adsr(n, 0.004, 0.08, 0.7, 0.04)


def heartbeat(t0, g=0.9):
    put(D, lp(K, 900), t0, g)
    put(D, lp(K, 700), t0 + 0.22, g * 0.6)


def groove(t0, bars, prog, *, full=True, bright=1.0, hook=True, hats16=True):
    for b in range(bars):
        tb = t0 + b * BAR
        chord, root = prog[b % 4]
        for m in chord:
            put(M, pad(m + (12 if bright > 1.1 else 0), BAR + 0.6), tb, 0.07, pan=(m % 3 - 1) * 0.5)
        for q in range(4):
            if full or q % 2 == 0:
                put(D, K, tb + q * BEAT, 0.9)
                pump_times.append(tb + q * BEAT)
            if q in (1, 3):
                put(D, C, tb + q * BEAT, 0.3)
            put(D, HO, tb + q * BEAT + BEAT / 2, 0.05 * bright, pan=0.25)
            put(M, bass(root - 12, BEAT * 0.45), tb + q * BEAT + BEAT / 2, 0.22)
        if hats16:
            for k in range(16):
                put(D, HC, tb + k * S16, 0.05 if k % 4 == 2 else 0.025, pan=-0.3 + 0.6 * (k % 2))
        notes = chord + [chord[0] + 12]
        for k in range(8):  # 8th arp, softer than the intro film
            put(M, lp(pluck(notes[k % 4] + 12, 0.35, 7), 2500 * bright), tb + k * BEAT / 2, 0.045, pan=0.4 * np.sin(k * 1.7))
        if hook:
            shift = 0 if prog is MINOR else -4
            for st, m in HOOK:
                s = supersaw(m + shift, S16 * 2 + 0.12, spread=0.15, cut=(1200, 5000 * bright), fenv=0.15) * adsr(int((S16 * 2 + 0.12) * SR), 0.01, 0.1, 0.6, 0.08)
                put(M, s, tb + st * S16, 0.05)


# 0-4 · tension
n = int(4.0 * SR)
drone = lp(np.tanh(1.5 * (saw(hz(33), n) + saw(hz(33) * 1.004, n, 0.3))), 160) * adsr(n, 1.2, 0.2, 1.0, 0.3)
put(M, drone, 0, 0.35)
for k in range(4):
    heartbeat(k * 1.0, 0.5 + 0.1 * k)
for k in range(16):
    put(D, HC, k * 0.25, 0.035 if k % 2 else 0.06, pan=0.4)
put(M, riser(2.2, 1800), 1.75, 0.16)
for m in (57, 60, 64):
    put(M, pad(m, 3.6), 0.3, 0.04)
# 4-8 · meet: half-time groove, then full
put(D, boom(2.4, 38), 4.0, 0.55)
put(D, crash(3.0), 4.0, 0.16)
groove(4.0, 1, MINOR, full=False, hook=False, hats16=False)
groove(6.0, 1, MINOR, full=True, hook=False)
# 8-10 · the question: pull back to the heartbeat, snare build, riser
heartbeat(8.0, 0.8)
heartbeat(9.0, 0.8)
for m in (57, 60, 64):
    put(M, lp(pad(m, 2.2), 900), 8.0, 0.07)
t = 8.5
while t < 9.95:
    frac = (t - 8.5) / 1.45
    put(D, SN, t, 0.06 + 0.22 * frac, pan=0.1)
    t += S16 * 2 if frac < 0.5 else S16
put(M, riser(1.6, 2000), 8.4, 0.15)
# 10-17 · the answer
put(D, boom(2.2, 38), 10.0, 0.5)
put(D, crash(2.5), 10.0, 0.14)
groove(10.0, 4, MINOR)  # 10-18
# 17, 18 · the numbers
for h in (17.0, 18.0):
    put(D, boom(1.6, 36), h, 0.6)
    put(D, crash(1.6), h, 0.12)
groove(18.0, 1, MINOR, hook=False)  # 18-20 (fades into the break)
# 19-21 · trap question: breakdown
for m in (52, 57, 60):
    put(M, lp(pad(m, 2.4), 1100), 19.0, 0.09)
put(M, bass(33, 2.0, 220), 19.0, 0.25)
heartbeat(19.0, 0.7)
heartbeat(20.0, 0.7)
put(M, riser(1.4, 2400), 19.6, 0.14)
# 21-25 · relief: C major, brighter
put(D, boom(2.2, 40), 21.0, 0.5)
put(D, crash(3.0), 21.0, 0.16)
groove(21.0, 2, MAJOR, bright=1.2)  # 21-25
# 25-30 · end: three hits, then a held C major chord
for i, h in enumerate((25.0, 25.75, 26.5)):
    put(D, K, h, 1.0)
    put(D, boom(1.6 if i < 2 else 3.5, 34), h, 0.55)
    for m in (60, 64, 67):
        dur = 0.35 if i < 2 else 3.4
        s = supersaw(m, dur, spread=0.25, cut=(1500, 6500), fenv=0.25) * adsr(int(dur * SR), 0.005, 0.25 if i < 2 else 1.0, 0.5, 0.1 if i < 2 else 1.8)
        put(M, s, h, 0.07)
put(D, crash(3.5), 26.5, 0.2)
for m in (48, 60, 64, 67, 72):
    put(M, pad(m, 3.6), 26.5, 0.08)

pump = np.ones(N)
for st in pump_times:
    s = int(st * SR)
    k = np.arange(min(int(BEAT * SR), N - s)) / SR
    pump[s : s + len(k)] = np.minimum(pump[s : s + len(k)], 1 - 0.45 * np.exp(-k * 10))
M *= pump
mix = M + 0.85 * D + reverb(M + 0.12 * D, amount=0.28)
g0, g1 = int(3.82 * SR), int(4.0 * SR)  # a held breath before the drop
mix[:, g0 - 400 : g0] *= np.linspace(1, 0, 400)
mix[:, g0:g1] = 0
env = np.ones(N)
env[: int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR))
env[int(28.0 * SR) :] = np.linspace(1, 0, N - int(28.0 * SR))
mix *= env
mix /= np.max(np.abs(mix))
write(sys.argv[1], np.tanh(mix * 1.5) / np.tanh(1.5))

# ---- sound effects (film seconds) ----
B = bus(DUR)


def whoosh(dur=0.5):
    t = tvec(dur)
    x = t / t[-1]
    nz = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    for i, idx in enumerate(np.array_split(np.arange(len(t)), 24)):
        p = i / 23
        out[idx] = bp(nz[idx], 300 + 2500 * p, 900 + 6000 * p)
    env = np.sin(np.pi * x) ** 1.5
    return np.stack([out * env * (1 - 0.6 * x), out * env * (0.4 + 0.6 * x)])


def thud():
    t = tvec(0.35)
    return np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 25)) / SR) * np.exp(-t * 14) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 40) * 0.4


def popf(f=900):
    t = tvec(0.09)
    return np.sin(2 * np.pi * np.cumsum(f * (0.45 + 0.55 * np.exp(-t * 60))) / SR) * np.exp(-t * 45)


def keyf():
    t = tvec(0.025)
    return bp(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 350) * (0.6 + 0.4 * rng.random())


def sparkle(f):
    t = tvec(0.25)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 18)


for c in (8.0, 10.0, 17.0, 19.0, 21.0, 25.0):  # scene changes
    put(B, whoosh(0.45), c - 0.35, 0.5)
for h in (4.0, 5.0, 8.0, 8.5, 9.0, 17.0, 18.0, 19.0, 21.0, 24.0, 25.0, 25.75, 26.5):  # slams
    put(B, thud(), h, 0.45)
for i in range(26):  # the swarm gathering
    put(B, sparkle(1800 + rng.random() * 2600), 0.4 + i * 0.13 + rng.random() * 0.05, 0.05, pan=rng.random() - 0.5)
for p in (6.5, 10.5, 14.0, 14.25, 14.5, 15.0, 15.5, 23.375, 23.625):  # chips and bubbles
    put(B, popf(800 + rng.random() * 500), p, 0.22)
for a, b in ((11.125, 13.625), (21.375, 22.25), (22.375, 23.25)):  # typing
    t = a
    while t < b:
        put(B, keyf(), t, 0.12, pan=rng.random() * 0.4 - 0.2)
        t += 0.045 + rng.random() * 0.05
for a, b in ((17.0, 17.6), (18.0, 18.5)):  # counters
    t = a
    while t < b:
        put(B, sparkle(2600), t, 0.05)
        t += 0.04
sw = whoosh(0.3)  # the strike-through
put(B, lp(sw, 3000), 20.2, 0.5)
put(B, boom(0.8, 50), 24.0, 0.3)  # the stamp
write(sys.argv[2], B, peak=0.8)
print("wrote", sys.argv[1], sys.argv[2])
